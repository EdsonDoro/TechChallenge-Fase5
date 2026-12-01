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
