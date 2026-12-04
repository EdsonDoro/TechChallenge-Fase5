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
    specs = [(2022, 2023), (2023, 2024), (2024, 2025)]
    parts = [df[df.ano_referencia.eq(a) & df.ano_alvo.eq(b)].copy() for a, b in specs]
    if any(p.empty for p in parts):
        raise ValueError("Partições temporais incompletas: necessárias 2022→2023, 2023→2024 e 2024→2025.")
    return tuple(parts)


def development_partitions(df: pd.DataFrame):
    """Retorna treino e validação, sem carregar ou inspecionar o holdout."""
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


def _numeric_targets(frame):
    result = frame.copy()
    result["INDE_futuro"] = pd.to_numeric(result["INDE_futuro"], errors="coerce")
    result["INDE_atual"] = pd.to_numeric(result["INDE_atual"], errors="coerce")
    return result


def _common_validation_cohort(validation):
    """Coorte comum: alvo futuro e INDE atual disponíveis para todos os métodos."""
    data = _numeric_targets(validation)
    return data.loc[data["INDE_futuro"].notna() & data["INDE_atual"].notna()].copy()


def _fit_compare(train, validation, features, label_prefix=""):
    numeric = [c for c in features if pd.api.types.is_numeric_dtype(train[c])]
    categorical = [c for c in features if c not in numeric]
    train = _numeric_targets(train).dropna(subset=["INDE_futuro"])
    validation = _common_validation_cohort(validation)
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes na coorte comum após remover alvos/INDE atual ausentes.")

    y_train = train.INDE_futuro
    y_valid = validation.INDE_futuro
    rows = [{"modelo": "baseline_persistencia", **_metrics(y_valid, validation.INDE_atual)}]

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
    """Compara baseline, Ridge e RF na mesma coorte de validação 2023→24."""
    train, validation = development_partitions(df)
    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [c for c in numeric + categorical if c not in FORBIDDEN_MODEL_FEATURES]
    if not features:
        raise ValueError("Nenhuma feature disponível no conjunto de treino.")
    return _fit_compare(train, validation, features)


def evaluate_feature_sets(df: pd.DataFrame, predictors=None) -> pd.DataFrame:
    """Compara baseline e modelos na mesma coorte de validação."""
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
    train = _numeric_targets(train).dropna(subset=["INDE_futuro"])
    validation = _common_validation_cohort(validation)
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes na coorte comum após remover alvos/INDE atual ausentes.")

    y_train = train.INDE_futuro
    y_valid = validation.INDE_futuro
    rows = []
    for label, features, kind in experiments:
        if kind == "baseline":
            prediction = validation.INDE_atual
        else:
            numeric = [c for c in features if c in feature_columns(train)]
            categorical = [c for c in features if c not in numeric]
            estimator = (
                RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1)
                if kind == "rf" else Ridge(alpha=1.0)
            )
            pipe = _build_pipeline(numeric, categorical, estimator)
            pipe.fit(train[features], y_train)
            prediction = pipe.predict(validation[features])
        metrics = _metrics(y_valid, prediction)
        rows.append({
            "experimento": label,
            "n_validacao": metrics["n_avaliado"],
            "n_treino": int(len(train)),
            "mae": metrics["mae"],
            "rmse": metrics["rmse"],
            "variaveis": ", ".join(features),
        })
    return pd.DataFrame(rows)


def evaluate_phase_errors(df: pd.DataFrame):
    """Avalia baseline e Random Forest por fase de origem; retorna apenas agregados."""
    train, validation = development_partitions(df)
    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [c for c in numeric + categorical if c not in FORBIDDEN_MODEL_FEATURES]
    if "fase" not in validation.columns or "fase" not in features:
        raise ValueError("A coluna fase é necessária para a análise segmentada.")

    train = _numeric_targets(train).dropna(subset=["INDE_futuro"])
    validation = _common_validation_cohort(validation)
    validation = validation.loc[validation["fase"].notna()].copy()
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes para análise por fase.")

    estimator = RandomForestRegressor(
        n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
    )
    numeric_used = [c for c in features if pd.api.types.is_numeric_dtype(train[c])]
    categorical_used = [c for c in features if c not in numeric_used]
    pipeline = _build_pipeline(numeric_used, categorical_used, estimator)
    pipeline.fit(train[features], train["INDE_futuro"])

    scored = validation[["fase", "INDE_futuro", "INDE_atual"]].copy()
    scored["previsto_random_forest"] = pipeline.predict(validation[features])
    scored["previsto_baseline"] = scored["INDE_atual"]
    rows = []
    for phase, group in scored.groupby("fase", sort=True):
        for model, prediction_col in [
            ("baseline_persistencia", "previsto_baseline"),
            ("random_forest_completo", "previsto_random_forest"),
        ]:
            actual = group["INDE_futuro"]
            prediction = group[prediction_col]
            errors = prediction - actual
            rows.append({
                "fase_origem": str(phase),
                "modelo": model,
                "n": int(len(group)),
                "mae": float((actual - prediction).abs().mean()),
                "rmse": float(((actual - prediction) ** 2).mean() ** 0.5),
                "erro_medio_assinado": float(errors.mean()),
                "p90_erro_absoluto": float(errors.abs().quantile(0.90)),
            })
    phase_metrics = pd.DataFrame(rows)

    distribution_rows = []
    for model, prediction_col in [
        ("baseline_persistencia", "previsto_baseline"),
        ("random_forest_completo", "previsto_random_forest"),
    ]:
        errors = scored[prediction_col] - scored["INDE_futuro"]
        distribution_rows.append({
            "modelo": model,
            "n": int(errors.notna().sum()),
            "erro_medio": float(errors.mean()),
            "erro_mediano": float(errors.median()),
            "desvio_padrao_erro": float(errors.std()),
            "p50_erro_absoluto": float(errors.abs().quantile(0.50)),
            "p90_erro_absoluto": float(errors.abs().quantile(0.90)),
            "p95_erro_absoluto": float(errors.abs().quantile(0.95)),
            "erro_absoluto_maximo": float(errors.abs().max()),
        })
    return phase_metrics, pd.DataFrame(distribution_rows)


def evaluate_error_by_inde_band(df: pd.DataFrame):
    """Compara erros por faixa de INDE inicial na validação 2023→2024."""
    train, validation = development_partitions(df)
    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [c for c in numeric + categorical if c not in FORBIDDEN_MODEL_FEATURES]
    train = _numeric_targets(train).dropna(subset=["INDE_futuro"])
    validation = _common_validation_cohort(validation)
    validation = validation.loc[validation["INDE_atual"].between(0, 10)].copy()
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes para análise por faixa de INDE.")

    pipeline = _build_pipeline(
        [c for c in features if pd.api.types.is_numeric_dtype(train[c])],
        [c for c in features if not pd.api.types.is_numeric_dtype(train[c])],
        RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1),
    )
    pipeline.fit(train[features], train["INDE_futuro"])
    scored = validation[["INDE_atual", "INDE_futuro"]].copy()
    scored["previsto_random_forest"] = pipeline.predict(validation[features])
    scored["previsto_baseline"] = scored["INDE_atual"]
    bins = [-float("inf"), 6, 7, 8, 9, float("inf")]
    labels = ["<6", "6–<7", "7–<8", "8–<9", "9–10"]
    scored["faixa_inde_inicial"] = pd.cut(
        scored["INDE_atual"], bins=bins, labels=labels, right=False
    )
    rows = []
    for band, group in scored.groupby("faixa_inde_inicial", observed=True, sort=True):
        for model_name, prediction_col in [
            ("baseline_persistencia", "previsto_baseline"),
            ("random_forest_completo", "previsto_random_forest"),
        ]:
            errors = group[prediction_col] - group["INDE_futuro"]
            rows.append({
                "faixa_inde_inicial": str(band),
                "modelo": model_name,
                "n": int(len(group)),
                "inde_inicial_medio": float(group["INDE_atual"].mean()),
                "mae": float(errors.abs().mean()),
                "rmse": float((errors.pow(2).mean()) ** 0.5),
                "erro_medio_assinado": float(errors.mean()),
                "p90_erro_absoluto": float(errors.abs().quantile(0.90)),
            })
    return pd.DataFrame(rows)
