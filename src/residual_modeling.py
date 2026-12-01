"""Modelagem da variação do INDE em relação ao baseline de persistência."""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error

from src.data import categorical_feature_columns, feature_columns
from src.modeling import _build_pipeline, temporal_partitions

FORBIDDEN = {"RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"}


def evaluate_residual_models(df: pd.DataFrame) -> pd.DataFrame:
    """Treina modelos para prever delta INDE em 2022→23 e avalia 2023→24.

    O teste temporal 2024→25 é isolado e não participa de qualquer cálculo.
    A previsão final é INDE_atual + delta previsto; o baseline prevê delta zero.
    """
    train, validation, _reserved = temporal_partitions(df)
    numeric = [c for c in feature_columns(train) if c not in FORBIDDEN]
    categorical = [c for c in categorical_feature_columns(train) if c not in FORBIDDEN]
    features = numeric + categorical
    if not features:
        raise ValueError("Nenhuma variável preditora disponível.")

    required = ["INDE_atual", "INDE_futuro"]
    train = train.copy()
    validation = validation.copy()
    for frame in (train, validation):
        for col in required:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
        frame.dropna(subset=required, inplace=True)
    if train.empty or validation.empty:
        raise ValueError("Dados insuficientes para modelagem da variação.")

    y_train = train["INDE_futuro"] - train["INDE_atual"]
    y_valid = validation["INDE_futuro"] - validation["INDE_atual"]
    baseline_prediction = validation["INDE_atual"]
    rows = []

    def append_metrics(name: str, prediction):
        rows.append({
            "modelo": name,
            "n_treino": len(train),
            "n_validacao": len(validation),
            "mae": float(mean_absolute_error(validation["INDE_futuro"], prediction)),
            "rmse": float(mean_squared_error(validation["INDE_futuro"], prediction) ** 0.5),
            "origem_treino": "2022_2023",
            "origem_validacao": "2023_2024",
        })

    append_metrics("baseline_persistencia", baseline_prediction)
    estimators = [
        ("ridge_delta", Ridge(alpha=1.0)),
        ("random_forest_delta", RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
        )),
    ]
    for name, estimator in estimators:
        pipeline = _build_pipeline(numeric, categorical, estimator)
        pipeline.fit(train[features], y_train)
        predicted_delta = pipeline.predict(validation[features])
        prediction = validation["INDE_atual"] + predicted_delta
        append_metrics(name, prediction)
    return pd.DataFrame(rows)


def diagnose_residual_predictions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Detalha se a correção residual ajuda no conjunto e em cada fase."""
    train, validation, _reserved = temporal_partitions(df)
    numeric = [c for c in feature_columns(train) if c not in FORBIDDEN]
    categorical = [c for c in categorical_feature_columns(train) if c not in FORBIDDEN]
    features = numeric + categorical
    train = train.copy()
    validation = validation.copy()
    for frame in (train, validation):
        for col in ("INDE_atual", "INDE_futuro"):
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
        frame.dropna(subset=["INDE_atual", "INDE_futuro"], inplace=True)
    if train.empty or validation.empty or not features:
        raise ValueError("Dados insuficientes para diagnóstico residual.")

    target_delta = train["INDE_futuro"] - train["INDE_atual"]
    pipeline = _build_pipeline(
        numeric, categorical,
        RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
        ),
    )
    pipeline.fit(train[features], target_delta)
    predicted_delta = pipeline.predict(validation[features])
    actual = validation["INDE_futuro"].to_numpy()
    baseline = validation["INDE_atual"].to_numpy()
    corrected = baseline + predicted_delta
    baseline_error = abs(actual - baseline)
    corrected_error = abs(actual - corrected)
    detail = pd.DataFrame({
        "fase": validation["fase"].astype("string").fillna("Não informada").to_numpy()
        if "fase" in validation.columns else "Não informada",
        "delta_real": (actual - baseline),
        "delta_previsto": predicted_delta,
        "erro_abs_baseline": baseline_error,
        "erro_abs_random_forest": corrected_error,
        "melhorou_vs_baseline": corrected_error < baseline_error,
    })

    def summarize(frame: pd.DataFrame, label: str) -> dict:
        return {
            "grupo": label,
            "n": len(frame),
            "mae_baseline": float(frame["erro_abs_baseline"].mean()),
            "mae_random_forest": float(frame["erro_abs_random_forest"].mean()),
            "diferenca_mae_rf_menos_baseline": float(
                frame["erro_abs_random_forest"].mean() - frame["erro_abs_baseline"].mean()
            ),
            "pct_casos_rf_melhor": float(frame["melhorou_vs_baseline"].mean() * 100),
            "delta_real_medio": float(frame["delta_real"].mean()),
            "delta_previsto_medio": float(frame["delta_previsto"].mean()),
            "delta_previsto_abs_medio": float(frame["delta_previsto"].abs().mean()),
        }

    overall = pd.DataFrame([summarize(detail, "TOTAL")])
    by_phase = pd.DataFrame([
        summarize(group, str(phase))
        for phase, group in detail.groupby("fase", dropna=False, sort=True)
    ])
    return overall, by_phase
