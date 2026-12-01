"""Auditoria agregada de cobertura e distribuição de preditores por fase."""
from __future__ import annotations

import pandas as pd

from src.data import NUMERIC_FEATURES

DEVELOPMENT_PERIODS = ((2022, 2023), (2023, 2024))
EXCLUDED = {"RA", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"}


def audit_predictors_by_phase(df: pd.DataFrame) -> pd.DataFrame:
    """Resume cobertura e distribuição dos preditores por rótulo original de fase.

    Cada período é analisado separadamente. Não há equivalência presumida entre
    rótulos de fases de anos diferentes. 2024→2025 é excluído integralmente.
    """
    required = {"ano_referencia", "ano_alvo", "fase"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")

    features = [c for c in NUMERIC_FEATURES if c in df.columns and c not in EXCLUDED]
    if not features:
        raise ValueError("Nenhum preditor numérico conhecido disponível.")

    rows: list[dict] = []
    for year_from, year_to in DEVELOPMENT_PERIODS:
        period = df.loc[
            df["ano_referencia"].eq(year_from) & df["ano_alvo"].eq(year_to)
        ].copy()
        if period.empty:
            continue

        period["_fase_original"] = (
            period["fase"].astype("string").str.strip()
            if period["fase"].notna().any()
            else pd.Series("Não informada", index=period.index, dtype="string")
        )
        period["_fase_original"] = period["_fase_original"].fillna("Não informada")
        period.loc[period["_fase_original"].eq(""), "_fase_original"] = "Não informada"

        for phase, group in period.groupby("_fase_original", sort=True, dropna=False):
            for feature in features:
                values = pd.to_numeric(group[feature], errors="coerce")
                observed = values.dropna()
                rows.append({
                    "ano_referencia": year_from,
                    "ano_alvo": year_to,
                    "rotulo_fase_original": str(phase),
                    "variavel": feature,
                    "n_fase": int(len(group)),
                    "n_preenchidos": int(observed.size),
                    "n_ausentes": int(values.isna().sum()),
                    "cobertura_pct": float(values.notna().mean() * 100),
                    "ausentes_pct": float(values.isna().mean() * 100),
                    "media": float(observed.mean()) if not observed.empty else float("nan"),
                    "desvio_padrao": float(observed.std()) if observed.size > 1 else float("nan"),
                    "mediana": float(observed.median()) if not observed.empty else float("nan"),
                    "p10": float(observed.quantile(.10)) if not observed.empty else float("nan"),
                    "p90": float(observed.quantile(.90)) if not observed.empty else float("nan"),
                })

    columns = [
        "ano_referencia", "ano_alvo", "rotulo_fase_original", "variavel",
        "n_fase", "n_preenchidos", "n_ausentes", "cobertura_pct",
        "ausentes_pct", "media", "desvio_padrao", "mediana", "p10", "p90",
    ]
    if not rows:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(rows, columns=columns).sort_values(
        ["ano_referencia", "ano_alvo", "rotulo_fase_original", "variavel"],
        ignore_index=True,
    )
