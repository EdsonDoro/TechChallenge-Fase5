"""Auditoria da nomenclatura de fases e cobertura do INDE."""
from __future__ import annotations

import pandas as pd


def audit_phase_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Conta rótulos originais e cobertura do par INDE por fase/período.

    Exclui 2024→2025, reservado como teste temporal final. Não normaliza
    rótulos nem presume equivalências entre anos.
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
            "ano_referencia", "ano_alvo", "rotulo_fase_original", "n",
            "percentual_no_periodo", "n_com_inde_atual",
            "n_com_inde_futuro", "n_com_par_inde", "cobertura_par_inde_pct",
        ])

    development["rotulo_fase_original"] = (
        development["fase"].astype("string").str.strip()
    )
    development = development.loc[
        development["rotulo_fase_original"].ne("")
    ].copy()

    for col in ("INDE_atual", "INDE_futuro"):
        if col in development:
            development[col] = pd.to_numeric(development[col], errors="coerce")
        else:
            development[col] = float("nan")

    development["_tem_atual"] = development["INDE_atual"].notna()
    development["_tem_futuro"] = development["INDE_futuro"].notna()
    development["_tem_par"] = development["_tem_atual"] & development["_tem_futuro"]

    keys = ["ano_referencia", "ano_alvo", "rotulo_fase_original"]
    counts = development.groupby(keys, dropna=False).agg(
        n=("rotulo_fase_original", "size"),
        n_com_inde_atual=("_tem_atual", "sum"),
        n_com_inde_futuro=("_tem_futuro", "sum"),
        n_com_par_inde=("_tem_par", "sum"),
    ).reset_index()

    period_totals = counts.groupby(
        ["ano_referencia", "ano_alvo"]
    )["n"].transform("sum")
    counts["percentual_no_periodo"] = counts["n"] / period_totals * 100
    counts["cobertura_par_inde_pct"] = (
        counts["n_com_par_inde"] / counts["n"] * 100
    )
    return counts[
        [
            "ano_referencia", "ano_alvo", "rotulo_fase_original", "n",
            "percentual_no_periodo", "n_com_inde_atual",
            "n_com_inde_futuro", "n_com_par_inde", "cobertura_par_inde_pct",
        ]
    ].sort_values(keys).reset_index(drop=True)
