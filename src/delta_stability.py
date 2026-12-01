"""Diagnósticos temporais da variação do INDE."""
from __future__ import annotations

import pandas as pd

from src.modeling import temporal_partitions


def summarize_delta_shift(df: pd.DataFrame) -> pd.DataFrame:
    """Compara a distribuição de INDE_futuro - INDE_atual por fase.

    Usa somente treino 2022→23 e validação 2023→24. O holdout 2024→25
    é separado por temporal_partitions e não entra no diagnóstico.
    """
    train, validation, _reserved = temporal_partitions(df)
    rows = []
    for period, frame in (("treino_2022_2023", train), ("validacao_2023_2024", validation)):
        current = pd.to_numeric(frame["INDE_atual"], errors="coerce")
        future = pd.to_numeric(frame["INDE_futuro"], errors="coerce")
        clean = frame.assign(delta=future - current).dropna(subset=["delta"]).copy()
        clean["fase"] = (
            clean["fase"].astype("string").fillna("Não informada")
            if "fase" in clean.columns else "Não informada"
        )
        for phase, group in [("TOTAL", clean), *list(clean.groupby("fase", sort=True))]:
            delta = group["delta"]
            rows.append({
                "periodo": period,
                "fase": str(phase),
                "n": int(len(group)),
                "media_delta": float(delta.mean()),
                "mediana_delta": float(delta.median()),
                "desvio_padrao_delta": float(delta.std(ddof=1)) if len(delta) > 1 else 0.0,
                "q10_delta": float(delta.quantile(0.10)),
                "q90_delta": float(delta.quantile(0.90)),
                "pct_delta_positivo": float((delta > 0).mean() * 100),
                "pct_delta_negativo": float((delta < 0).mean() * 100),
                "pct_delta_zero": float((delta == 0).mean() * 100),
            })
    return pd.DataFrame(rows)
