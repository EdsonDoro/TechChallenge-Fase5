"""Diagnósticos do Random Forest na validação temporal, sem usar o teste final."""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

from src.modeling import (
    _build_pipeline,
    _metrics,
    temporal_partitions,
)
from src.data import categorical_feature_columns, feature_columns


def analyze_validation_errors(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna importância por permutação e erros por fase na validação 2023→24."""
    train, validation, _reserved_test = temporal_partitions(df)

    numeric = feature_columns(train)
    categorical = categorical_feature_columns(train)
    features = [
        col for col in numeric + categorical
        if col not in {"RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"}
    ]
    if not features:
        raise ValueError("Nenhuma variável preditora elegível para diagnóstico.")

    train = train.dropna(subset=["INDE_futuro"]).copy()
    validation = validation.dropna(subset=["INDE_futuro", "INDE_atual"]).copy()
    train["INDE_futuro"] = pd.to_numeric(train["INDE_futuro"], errors="coerce")
    validation["INDE_futuro"] = pd.to_numeric(validation["INDE_futuro"], errors="coerce")
    train = train.dropna(subset=["INDE_futuro"])
    validation = validation.dropna(subset=["INDE_futuro"])
    if train.empty or validation.empty:
        raise ValueError("Dados insuficientes para diagnóstico na validação.")

    y_train = train["INDE_futuro"]
    y_valid = validation["INDE_futuro"]
    pipeline = _build_pipeline(
        numeric,
        categorical,
        RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
        ),
    )
    pipeline.fit(train[features], y_train)
    predictions = pipeline.predict(validation[features])

    # Permutação mede quanto o MAE piora quando uma variável é embaralhada.
    permutation = permutation_importance(
        pipeline,
        validation[features],
        y_valid,
        scoring="neg_mean_absolute_error",
        n_repeats=10,
        random_state=42,
        n_jobs=-1,
    )
    importance = pd.DataFrame({
        "variavel": features,
        "aumento_mae_medio": permutation.importances_mean,
        "desvio_padrao": permutation.importances_std,
    }).sort_values("aumento_mae_medio", ascending=False, ignore_index=True)

    errors = validation[["INDE_futuro", "INDE_atual"]].copy()
    errors["fase"] = (
        validation["fase"].astype("string").fillna("Não informada")
        if "fase" in validation.columns else "Não informada"
    )
    errors["previsao_random_forest"] = predictions
    errors["erro_rf"] = errors["INDE_futuro"] - errors["previsao_random_forest"]
    errors["erro_absoluto_rf"] = errors["erro_rf"].abs()
    errors["erro_baseline"] = errors["INDE_futuro"] - errors["INDE_atual"]
    errors["erro_absoluto_baseline"] = errors["erro_baseline"].abs()

    rows = []
    for phase, group in errors.groupby("fase", dropna=False, sort=True):
        rows.append({
            "fase": str(phase),
            "n": len(group),
            "mae_baseline": float(group["erro_absoluto_baseline"].mean()),
            "mae_random_forest": float(group["erro_absoluto_rf"].mean()),
            "rmse_baseline": float((group["erro_baseline"].pow(2).mean()) ** 0.5),
            "rmse_random_forest": float((group["erro_rf"].pow(2).mean()) ** 0.5),
            "viés_médio_rf": float(group["erro_rf"].mean()),
        })
    by_phase = pd.DataFrame(rows)
    return importance, by_phase
