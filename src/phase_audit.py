"""Auditoria da nomenclatura de fases sem presumir equivalência entre anos."""
from __future__ import annotations

import pandas as pd


def audit_phase_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Conta rótulos originais de fase por transição de desenvolvimento.

    Exclui explicitamente 2024→2025, reservado como teste temporal final.
    Não normaliza números, nomes ou modalidades para evitar equivalências
    não documentadas.
    """
    required = {"ano_referencia", "ano_alvo", "fase"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")

    development = df.loc[
        df["ano_referencia"].isin([2022, 2023])
        & df["ano_alvo"].isin([2023, 2024])
    ].copy()
    development = development.dropna(subset=["fase"])
    if development.empty:
        return pd.DataFrame(columns=[
            "ano_referencia", "ano_alvo", "rotulo_fase_original",
            "n", "percentual_no_periodo",
        ])

    development["rotulo_fase_original"] = (
        development["fase"].astype("string").str.strip()
    )
    development = development.loc[
        development["rotulo_fase_original"].ne("")
    ]
    counts = (
        development.groupby(
            ["ano_referencia", "ano_alvo", "rotulo_fase_original"],
            dropna=False,
        )
        .size()
        .rename("n")
        .reset_index()
    )
    totals = counts.groupby(
        ["ano_referencia", "ano_alvo"]
    )["n"].transform("sum")
    counts["percentual_no_periodo"] = counts["n"] / totals * 100
    return counts.sort_values(
        ["ano_referencia", "ano_alvo", "rotulo_fase_original"]
    ).reset_index(drop=True)
