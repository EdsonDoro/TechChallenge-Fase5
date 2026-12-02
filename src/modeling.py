"""Modelos supervisionados e avaliação temporal sem acessar o holdout final."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import categorical_feature_columns, feature_columns

TRAIN_PERIOD = (2022, 2023)
VALIDATION_PERIOD = (2023, 2024)
FINAL_TEST_PERIOD = (2024, 2025)
FORBIDDEN_MODEL_FEATURES = {
    "RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"
}
RESTRICTED_FEATURES = ["INDE_atual", "IAA", "IAN", "idade", "ano_ingresso"]


def temporal_partitions(df: pd.DataFrame):
    """Particiona os três períodos conhecidos; holdout é apenas separado."""
    required = {"ano_referencia", "ano_alvo"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")
    specs = [
        (2022, 2023, "treino"),
        (2023, 2024, "validacao"),
        (2024, 2025, "teste_final"),
    ]
    parts = [df[df.ano_referencia.eq(a) & df.ano_alvo.eq(b)].copy() for a, b, _ in specs]
    if any(p.empty for p in parts):
        raise ValueError("Partições temporais incompletas: necessárias 2022→2023, 2023→2024 e 2024→2025.")
    return tuple(parts)


def development_partitions(df: pd.DataFrame):
    """Retorna treino e validação, descartando sem inspecionar o holdout."""
    required = {"ano_referencia", "ano_alvo", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")
    train = df[df.ano_referencia.eq(2022) & df.ano_alvo.eq(2023)].copy()
    validation = df[df.ano_referencia.eq(2023) & df.ano_alvo.eq(2024)].copy()
    if train.empty or validation.empty:
        raise ValueError("São necessárias as transições 2022→2023 e 2023→2024.")
    return train, validation


def _metrics(y_true, y_pred):
    return {
        "n_avaliado": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(mean_squared_error(y_true, y_pred) ** 0.5),
    }


def _build_pipeline(numeric_features, categorical_features, estimator):
    transformers = []
    if numeric_features:
        transformers.append(("numericas", Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)),
            ("scaler", StandardScaler()),
        ]), numeric_features))
    if categorical_features:
        transformers.append(("categoricas", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical_features))
    if not transformers:
        raise ValueError("Nenhuma variável preditora elegível foi encontrada.")
    return Pipeline([
        ("preprocessamento", ColumnTransformer(transformers=transformers, remainder="drop")),
        ("modelo", estimator),
    ])


def _fit_compare(train, validation, features, label_prefix=""):
    numeric = [c for c in features if pd.api.types.is_numeric_dtype(train[c])]
    categorical = [c for c in features if c not in numeric]
    train = train.dropna(subset=["INDE_futuro"]).copy()
    validation = validation.dropna(subset=["INDE_futuro"]).copy()
    train["INDE_futuro"] = pd.to_numeric(train.INDE_futuro, errors="coerce")
    validation["INDE_futuro"] = pd.to_numeric(validation.INDE_futuro, errors="coerce")
    train = train.dropna(subset=["INDE_futuro"])
    validation = validation.dropna(subset=["INDE_futuro"])
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes após remover alvos ausentes.")
    y_train, y_valid = train.INDE_futuro, validation.INDE_futuro
    rows = []
    if "INDE_atual" in validation:
        baseline = pd.to_numeric(validation.INDE_atual, errors="coerce")
        mask = baseline.notna()
        if mask.any():
            rows.append({"modelo": "baseline_persistencia", **_metrics(y_valid[mask], baseline[mask])})
    for name, estimator in [
        ("ridge", Ridge(alpha=1.0)),
        ("random_forest", RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1)),
    ]:
        pipe = _build_pipeline(numeric, categorical, estimator)
        pipe.fit(train[features], y_train)
        rows.append({"modelo": name, **_metrics(y_valid, pipe.predict(validation[features]))})
    result = pd.DataFrame(rows)
    result["origem_treino"] = "2022_2023"
    result["origem_validacao"] = "2023_2024"
    return result


def train_and_evaluate(df: pd.DataFrame) -> pd.DataFrame:
    """Compara baseline, Ridge e RF em 2023→24 após treino em 2022→23."""
    train, validation = development_partitions(df)
    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [c for c in numeric + categorical if c not in FORBIDDEN_MODEL_FEATURES]
    if not features:
        raise ValueError("Nenhuma feature disponível no conjunto de treino.")
    return _fit_compare(train, validation, features)


def evaluate_feature_sets(df: pd.DataFrame, predictors=None) -> pd.DataFrame:
    """Experimento restrito: compara quatro métodos na mesma coorte temporal."""
    train, validation = development_partitions(df)
    restricted = list(predictors or RESTRICTED_FEATURES)
    forbidden = set(restricted) & FORBIDDEN_MODEL_FEATURES
    if forbidden:
        raise ValueError(f"Variáveis proibidas: {sorted(forbidden)}")
    missing = [c for c in restricted if c not in train.columns or c not in validation.columns]
    if missing:
        raise ValueError(f"Preditores restritos ausentes no treino: {missing}")
    complete = [c for c in feature_columns(train) + categorical_feature_columns(train)
                if c not in FORBIDDEN_MODEL_FEATURES and c in validation.columns]
    experiments = [
        ("baseline_persistencia", ["INDE_atual"], "baseline"),
        ("random_forest_completo", complete, "rf"),
        ("random_forest_restrito", restricted, "rf"),
        ("ridge_restrito", restricted, "ridge"),
    ]
    rows = []
    for label, features, kind in experiments:
        if kind == "baseline":
            y = pd.to_numeric(validation.INDE_futuro, errors="coerce")
            pred = pd.to_numeric(validation.INDE_atual, errors="coerce")
            mask = y.notna() & pred.notna()
            metrics = _metrics(y[mask], pred[mask])
        else:
            numeric = [c for c in features if c in feature_columns(train)]
            categorical = [c for c in features if c not in numeric]
            estimator = (RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1)
                         if kind == "rf" else Ridge(alpha=1.0))
            pipe = _build_pipeline(numeric, categorical, estimator)
            y_train = pd.to_numeric(train.INDE_futuro, errors="coerce")
            y_valid = pd.to_numeric(validation.INDE_futuro, errors="coerce")
            mask_train, mask_valid = y_train.notna(), y_valid.notna()
            pipe.fit(train.loc[mask_train, features], y_train[mask_train])
            metrics = _metrics(y_valid[mask_valid], pipe.predict(validation.loc[mask_valid, features]))
        rows.append({
            "experimento": label, "n_validacao": metrics["n_avaliado"],
            "n_treino": int(train.INDE_futuro.notna().sum()),
            "mae": metrics["mae"], "rmse": metrics["rmse"],
            "variaveis": ", ".join(features),
        })
    return pd.DataFrame(rows)
