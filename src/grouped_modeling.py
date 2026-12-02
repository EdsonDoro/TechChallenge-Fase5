"""Avaliação complementar com separação de estudantes por RA.

Usa somente transições 2022→2023 e 2023→2024. O RA serve exclusivamente
para formar grupos e nunca é incluído nas variáveis preditoras.
"""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error

from src.data import categorical_feature_columns, feature_columns
from src.modeling import (
    FORBIDDEN_MODEL_FEATURES, RESTRICTED_FEATURES, _build_pipeline,
)

GROUP_SPLIT_SEED = 42
GROUP_VALIDATION_SIZE = 0.20


def evaluate_group_split(
    df: pd.DataFrame,
    validation_size: float = GROUP_VALIDATION_SIZE,
    random_state: int = GROUP_SPLIT_SEED,
) -> pd.DataFrame:
    """Treina em estudantes não selecionados e valida em grupos disjuntos.

    A partição é feita entre estudantes que possuem transições elegíveis nos
    dois períodos. Estudantes exclusivos do treino podem permanecer no treino;
    estudantes exclusivos da validação não são usados nesta avaliação.
    """
    required = {
        "RA", "ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro",
        *RESTRICTED_FEATURES,
    }
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes: {missing}")
    if not 0 < validation_size < 1:
        raise ValueError("validation_size deve estar entre 0 e 1.")

    train = df[
        df.ano_referencia.eq(2022) & df.ano_alvo.eq(2023)
    ].copy()
    validation = df[
        df.ano_referencia.eq(2023) & df.ano_alvo.eq(2024)
    ].copy()

    train = train[pd.to_numeric(train.INDE_futuro, errors="coerce").notna()].copy()
    train["RA"] = train.RA.astype("string").str.strip().replace("", pd.NA)
    validation["RA"] = validation.RA.astype("string").str.strip().replace("", pd.NA)
    validation = validation[
        pd.to_numeric(validation.INDE_futuro, errors="coerce").notna()
        & pd.to_numeric(validation.INDE_atual, errors="coerce").notna()
        & validation.RA.notna()
    ].copy()

    if train.RA.isna().any():
        raise ValueError("Há RA ausente na coorte elegível de treino.")
    if train.RA.duplicated().any() or validation.RA.duplicated().any():
        raise ValueError("Há RA duplicado em uma coorte elegível; divisão ambígua.")

    train_ids = set(train.RA.astype(str))
    validation_ids = set(validation.RA.astype(str))
    shared_ids = sorted(train_ids & validation_ids)
    if len(shared_ids) < 2:
        raise ValueError("São necessários ao menos dois estudantes presentes nos dois períodos.")

    splitter = GroupShuffleSplit(
        n_splits=1, test_size=validation_size, random_state=random_state
    )
    positions = pd.DataFrame({"RA": shared_ids})
    train_pos, valid_pos = next(
        splitter.split(positions, groups=positions["RA"])
    )
    validation_group_ids = set(positions.iloc[valid_pos].RA.astype(str))
    train_group_ids = set(positions.iloc[train_pos].RA.astype(str))

    # Estudantes exclusivos do período de treino podem contribuir para o ajuste.
    training_ids = (train_ids - validation_ids) | train_group_ids
    grouped_train = train[train.RA.astype(str).isin(training_ids)].copy()
    grouped_validation = validation[
        validation.RA.astype(str).isin(validation_group_ids)
    ].copy()

    if grouped_train.empty or grouped_validation.empty:
        raise ValueError("A divisão por grupos produziu treino ou validação vazios.")
    if set(grouped_train.RA.astype(str)) & set(grouped_validation.RA.astype(str)):
        raise RuntimeError("Falha interna: há estudantes compartilhados entre partições.")

    numeric = [c for c in feature_columns(grouped_train) if c not in FORBIDDEN_MODEL_FEATURES]
    categorical = [
        c for c in categorical_feature_columns(grouped_train)
        if c not in FORBIDDEN_MODEL_FEATURES
    ]
    full_features = numeric + categorical
    restricted_numeric = [c for c in RESTRICTED_FEATURES if c in numeric]
    restricted_categorical = [c for c in RESTRICTED_FEATURES if c in categorical]
    if len(restricted_numeric) + len(restricted_categorical) != len(RESTRICTED_FEATURES):
        raise ValueError("O conjunto restrito não está disponível no treino por grupos.")

    y_train = pd.to_numeric(grouped_train.INDE_futuro, errors="coerce")
    train_mask = y_train.notna()
    grouped_train = grouped_train.loc[train_mask].copy()
    y_train = y_train.loc[train_mask]
    y_valid = pd.to_numeric(grouped_validation.INDE_futuro, errors="coerce")
    baseline = pd.to_numeric(grouped_validation.INDE_atual, errors="coerce")

    def metrics(name: str, variables: list[str], predictions) -> dict:
        return {
            "experimento": name,
            "variaveis": ", ".join(variables),
            "n_variaveis": len(variables),
            "n_treino": len(grouped_train),
            "n_validacao": len(grouped_validation),
            "grupos_treino": len(set(grouped_train.RA.astype(str))),
            "grupos_validacao": len(set(grouped_validation.RA.astype(str))),
            "grupos_compartilhados": len(shared_ids),
            "mae_validacao": float(mean_absolute_error(y_valid, predictions)),
            "rmse_validacao": float(mean_squared_error(y_valid, predictions) ** 0.5),
            "origem_treino": "2022_2023",
            "origem_validacao": "2023_2024_grupos_disjuntos",
            "seed": random_state,
            "validation_size": validation_size,
        }

    rows = [metrics("baseline_persistencia", ["INDE_atual"], baseline)]
    rf_params = dict(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=1)

    full = _build_pipeline(numeric, categorical, RandomForestRegressor(**rf_params))
    full.fit(grouped_train[full_features], y_train)
    rows.append(metrics(
        "random_forest_completo", full_features,
        full.predict(grouped_validation[full_features]),
    ))

    restricted = RESTRICTED_FEATURES
    for name, estimator in [
        ("random_forest_restrito", RandomForestRegressor(**rf_params)),
        ("ridge_restrito", Ridge(alpha=1.0)),
    ]:
        pipeline = _build_pipeline(
            restricted_numeric, restricted_categorical, estimator
        )
        pipeline.fit(grouped_train[restricted], y_train)
        rows.append(metrics(
            name, restricted, pipeline.predict(grouped_validation[restricted])
        ))

    return pd.DataFrame(rows)
