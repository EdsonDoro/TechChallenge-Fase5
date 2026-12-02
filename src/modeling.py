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
DEVELOPMENT_PERIODS = (TRAIN_PERIOD, VALIDATION_PERIOD)

FORBIDDEN_MODEL_FEATURES = {
    "RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"
}
RESTRICTED_FEATURES = ["INDE_atual", "IAA", "IAN", "idade", "ano_ingresso"]


def development_partitions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna exclusivamente treino 2022→23 e validação 2023→24."""
    required = {"ano_referencia", "ano_alvo", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")
    train = df[df.ano_referencia.eq(2022) & df.ano_alvo.eq(2023)].copy()
    validation = df[df.ano_referencia.eq(2023) & df.ano_alvo.eq(2024)].copy()
    if train.empty or validation.empty:
        raise ValueError("São necessárias as transições 2022→2023 e 2023→2024.")
    return train, validation


def _metrics(y_true: pd.Series, y_pred) -> dict[str, float | int]:
    return {
        "n_avaliado": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(mean_squared_error(y_true, y_pred) ** 0.5),
    }


def _build_pipeline(numeric_features: list[str], categorical_features: list[str], estimator) -> Pipeline:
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


def train_and_evaluate(df: pd.DataFrame) -> pd.DataFrame:
    """Compara persistência, Ridge e RF; não seleciona nem acessa 2024→25."""
    train, validation = development_partitions(df)
    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [c for c in numeric + categorical if c not in FORBIDDEN_MODEL_FEATURES]
    if not features:
        raise ValueError("Nenhuma feature disponível no conjunto de treino.")

    train = train.dropna(subset=["INDE_futuro"]).copy()
    validation = validation.dropna(subset=["INDE_futuro", "INDE_atual"]).copy()
    train["INDE_futuro"] = pd.to_numeric(train.INDE_futuro, errors="coerce")
    validation["INDE_futuro"] = pd.to_numeric(validation.INDE_futuro, errors="coerce")
    validation["INDE_atual"] = pd.to_numeric(validation.INDE_atual, errors="coerce")
    train = train.dropna(subset=["INDE_futuro"])
    validation = validation.dropna(subset=["INDE_futuro", "INDE_atual"])
    if train.empty or validation.empty:
        raise ValueError("Sem registros suficientes após remover alvos/INDE ausentes.")

    y_train, y_valid = train.INDE_futuro, validation.INDE_futuro
    rows = [{"modelo": "baseline_persistencia", **_metrics(y_valid, validation.INDE_atual)}]
    estimators = [
        ("ridge", Ridge(alpha=1.0)),
        ("random_forest", RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
        )),
    ]
    for name, estimator in estimators:
        pipeline = _build_pipeline(numeric, categorical, estimator)
        pipeline.fit(train[features], y_train)
        rows.append({"modelo": name, **_metrics(y_valid, pipeline.predict(validation[features]))})
    result = pd.DataFrame(rows)
    result["origem_treino"] = "2022_2023"
    result["origem_validacao"] = "2023_2024"
    return result
