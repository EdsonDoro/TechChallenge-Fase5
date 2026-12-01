"""Modelos supervisionados e avaliação temporal sem vazamento do teste final."""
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


def temporal_partitions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Separa treino, validação e teste final por transição; não embaralha estudantes."""
    required = {"ano_referencia", "ano_alvo", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")

    train = df[
        df["ano_referencia"].eq(TRAIN_PERIOD[0]) & df["ano_alvo"].eq(TRAIN_PERIOD[1])
    ].copy()
    validation = df[
        df["ano_referencia"].eq(VALIDATION_PERIOD[0]) & df["ano_alvo"].eq(VALIDATION_PERIOD[1])
    ].copy()
    final_test = df[
        df["ano_referencia"].eq(FINAL_TEST_PERIOD[0]) & df["ano_alvo"].eq(FINAL_TEST_PERIOD[1])
    ].copy()

    if train.empty or validation.empty or final_test.empty:
        raise ValueError(
            "Partições temporais incompletas: são necessárias 2022→2023, "
            "2023→2024 e 2024→2025."
        )
    return train, validation, final_test


def _metrics(y_true: pd.Series, y_pred) -> dict[str, float | int]:
    return {
        "n_avaliado": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(mean_squared_error(y_true, y_pred) ** 0.5),
    }


def _build_pipeline(numeric_features: list[str], categorical_features: list[str], estimator) -> Pipeline:
    transformers = []
    if numeric_features:
        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("numericas", numeric_pipeline, numeric_features))
    if categorical_features:
        categorical_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ])
        transformers.append(("categoricas", categorical_pipeline, categorical_features))
    if not transformers:
        raise ValueError("Nenhuma variável preditora elegível foi encontrada.")

    preprocess = ColumnTransformer(transformers=transformers, remainder="drop")
    return Pipeline([("preprocessamento", preprocess), ("modelo", estimator)])


def train_and_evaluate(df: pd.DataFrame) -> pd.DataFrame:
    """Treina em 2022→23 e compara em 2023→24; 2024→25 não é acessado."""
    train, validation, _reserved_test = temporal_partitions(df)

    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = numeric + categorical
    forbidden = {"RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"}
    features = [column for column in features if column not in forbidden]
    if not features:
        raise ValueError("Nenhuma feature disponível no conjunto de treino.")

    train = train.dropna(subset=["INDE_futuro"])
    validation = validation.dropna(subset=["INDE_futuro"])
    # Comparação justa: modelos e baseline usam exatamente os mesmos alunos com INDE atual.
    validation = validation.dropna(subset=["INDE_atual"])
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes após remover alvos/INDE ausentes.")

    y_train = pd.to_numeric(train["INDE_futuro"], errors="coerce")
    valid_mask = y_train.notna()
    train = train.loc[valid_mask].copy()
    y_train = y_train.loc[valid_mask]
    y_valid = pd.to_numeric(validation["INDE_futuro"], errors="coerce")
    valid_mask = y_valid.notna()
    validation = validation.loc[valid_mask].copy()
    y_valid = y_valid.loc[valid_mask]
    if train.empty or validation.empty:
        raise ValueError("Não há alvos numéricos suficientes para treinar/validar.")

    rows = []
    baseline = pd.to_numeric(validation["INDE_atual"], errors="coerce")
    rows.append({"modelo": "baseline_persistencia", **_metrics(y_valid, baseline)})

    estimators = [
        ("ridge", Ridge(alpha=1.0)),
        ("random_forest", RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
        )),
    ]
    for name, estimator in estimators:
        pipeline = _build_pipeline(numeric, categorical, estimator)
        pipeline.fit(train[features], y_train)
        predictions = pipeline.predict(validation[features])
        rows.append({"modelo": name, **_metrics(y_valid, predictions)})

    return pd.DataFrame(rows)



RESTRICTED_FEATURES = ["INDE_atual", "IAA", "IAN", "idade", "ano_ingresso"]
FORBIDDEN_MODEL_FEATURES = {
    "RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"
}


def evaluate_feature_sets(
    df: pd.DataFrame,
    restricted_features: list[str] | None = None,
) -> pd.DataFrame:
    """Compara persistência, RF completo, RF restrito e Ridge restrito.

    Treina exclusivamente em 2022→2023 e valida em 2023→2024.
    2024→2025 é separado pela partição temporal, mas não é inspecionado
    para seleção, ajuste, métricas ou construção dos conjuntos de features.
    Todos os métodos são avaliados na mesma coorte de validação com alvo e
    INDE atual numéricos.
    """
    train, validation, _reserved_test = temporal_partitions(df)
    selected = list(RESTRICTED_FEATURES if restricted_features is None else restricted_features)
    if not selected:
        raise ValueError("A lista de preditores restritos não pode ser vazia.")
    forbidden = sorted(set(selected) & FORBIDDEN_MODEL_FEATURES)
    if forbidden:
        raise ValueError(f"Variáveis proibidas como preditoras: {forbidden}")

    missing = sorted(set(selected) - set(train.columns))
    if missing:
        raise ValueError(f"Preditores restritos ausentes no treino: {missing}")

    numeric = [c for c in feature_columns(train) if c not in FORBIDDEN_MODEL_FEATURES]
    categorical = [
        c for c in categorical_feature_columns(train)
        if c not in FORBIDDEN_MODEL_FEATURES
    ]
    full_features = numeric + categorical
    if not full_features:
        raise ValueError("Nenhuma variável candidata disponível no treino.")

    non_numeric = [
        c for c in selected
        if not pd.to_numeric(train[c], errors="coerce").notna().any()
    ]
    if non_numeric:
        raise ValueError(f"Preditores restritos sem valores numéricos no treino: {non_numeric}")

    train = train.copy()
    validation = validation.copy()
    y_train = pd.to_numeric(train["INDE_futuro"], errors="coerce")
    train = train.loc[y_train.notna()].copy()
    y_train = y_train.loc[y_train.notna()]
    y_valid = pd.to_numeric(validation["INDE_futuro"], errors="coerce")
    inde_current = pd.to_numeric(validation["INDE_atual"], errors="coerce")
    common = y_valid.notna() & inde_current.notna()
    validation = validation.loc[common].copy()
    y_valid = y_valid.loc[common]
    baseline = inde_current.loc[common]
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes para treino ou validação.")

    def add_row(name: str, variables: list[str], predictions) -> dict:
        return {
            "experimento": name,
            "variaveis": ", ".join(variables),
            "n_variaveis": len(variables),
            "n_treino": int(len(train)),
            "n_validacao": int(len(validation)),
            "mae_validacao": float(mean_absolute_error(y_valid, predictions)),
            "rmse_validacao": float(mean_squared_error(y_valid, predictions) ** 0.5),
            "origem_treino": "2022_2023",
            "origem_validacao": "2023_2024",
        }

    rows = [add_row("baseline_persistencia", ["INDE_atual"], baseline)]
    rf_params = dict(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=1)

    full_pipeline = _build_pipeline(
        numeric, categorical, RandomForestRegressor(**rf_params)
    )
    full_pipeline.fit(train[full_features], y_train)
    rows.append(add_row(
        "random_forest_completo", full_features,
        full_pipeline.predict(validation[full_features]),
    ))

    restricted_numeric = [c for c in selected if c in numeric]
    restricted_categorical = [c for c in selected if c in categorical]
    if len(restricted_numeric) + len(restricted_categorical) != len(selected):
        raise ValueError(
            "Todos os preditores restritos devem estar reconhecidos como numéricos "
            "ou categóricos pela camada de dados."
        )
    for name, estimator in [
        ("random_forest_restrito", RandomForestRegressor(**rf_params)),
        ("ridge_restrito", Ridge(alpha=1.0)),
    ]:
        pipeline = _build_pipeline(restricted_numeric, restricted_categorical, estimator)
        pipeline.fit(train[selected], y_train)
        rows.append(add_row(
            name, selected, pipeline.predict(validation[selected])
        ))

    return pd.DataFrame(rows)
