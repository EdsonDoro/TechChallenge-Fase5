"""Perfis conjuntos de preenchimento por período e fase, sem dados identificáveis."""
from __future__ import annotations

import pandas as pd

from src.missingness_audit import AUDIT_FEATURES


def audit_missingness_patterns(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa registros por assinatura de variáveis ausentes.

    São consideradas apenas variáveis presentes no DataFrame de entrada.
    Uma coluna inexistente na fonte não é tratada como ausência por registro.
    A assinatura descreve o padrão observado; não classifica a causa como
    estrutural, não aplicável ou falha de coleta.
    """
    required = {"ano_referencia", "ano_alvo", "fase"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")

    data = df.loc[
        df["ano_referencia"].isin([2022, 2023])
        & df["ano_alvo"].isin([2023, 2024])
    ].copy()
    data = data.dropna(subset=["fase"])
    data["rotulo_fase_original"] = data["fase"].astype("string").str.strip()
    data = data.loc[data["rotulo_fase_original"].ne("")].copy()
    if data.empty:
        return pd.DataFrame(columns=[
            "ano_referencia", "ano_alvo", "rotulo_fase_original",
            "assinatura_ausencias", "n_registros", "percentual_na_fase",
        ])

    audit_features = [column for column in AUDIT_FEATURES if column in data.columns]
    for column in audit_features:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data["assinatura_ausencias"] = data.apply(
        lambda row: " | ".join(
            column for column in audit_features if pd.isna(row[column])
        ) or "SEM_AUSENCIAS_NAS_VARIAVEIS_AUDITADAS",
        axis=1,
    )
    keys = ["ano_referencia", "ano_alvo", "rotulo_fase_original"]
    counts = (
        data.groupby(keys + ["assinatura_ausencias"], dropna=False)
        .size().rename("n_registros").reset_index()
    )
    totals = data.groupby(keys).size().rename("total_fase").reset_index()
    result = counts.merge(totals, on=keys, validate="many_to_one")
    result["percentual_na_fase"] = (
        result["n_registros"] / result["total_fase"] * 100
    )
    return result.drop(columns="total_fase").sort_values(
        keys + ["n_registros", "assinatura_ausencias"],
        ascending=[True, True, True, False, True],
    ).reset_index(drop=True)
