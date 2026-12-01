"""Matriz descritiva de cobertura e disponibilidade por período/fase.

A matriz não declara equivalência metodológica entre fases nem valida a
semântica do INDE. Ela resume evidências observadas nos períodos de
desenvolvimento e exclui 2024→2025.
"""
from __future__ import annotations

import pandas as pd

from src.missingness_audit import AUDIT_FEATURES


def build_methodology_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Resume cobertura do alvo e disponibilidade de variáveis por fase."""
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

    columns = [
        "ano_referencia", "ano_alvo", "rotulo_fase_original", "n_registros",
        "n_com_inde_atual", "n_com_inde_futuro", "n_com_par_inde",
        "cobertura_par_inde_pct", "situacao_cobertura_alvo",
        "variaveis_100_ausentes", "variaveis_parciais",
        "variaveis_100_preenchidas",
    ]
    if data.empty:
        return pd.DataFrame(columns=columns)

    for column in ["INDE_atual", "INDE_futuro", *AUDIT_FEATURES]:
        if column not in data:
            data[column] = float("nan")
        data[column] = pd.to_numeric(data[column], errors="coerce")

    keys = ["ano_referencia", "ano_alvo", "rotulo_fase_original"]
    rows: list[dict] = []
    for values, group in data.groupby(keys, sort=True, dropna=False):
        n = len(group)
        current = group["INDE_atual"].notna()
        future = group["INDE_futuro"].notna()
        paired = current & future
        absent = []
        partial = []
        complete = []
        for feature in AUDIT_FEATURES:
            count = int(group[feature].notna().sum())
            if count == 0:
                absent.append(feature)
            elif count == n:
                complete.append(feature)
            else:
                partial.append(feature)

        coverage = float(paired.mean() * 100)
        if paired.sum() == 0:
            status = "SEM_PARES_INDE"
        elif paired.sum() < n:
            status = "COBERTURA_PARCIAL"
        else:
            status = "COBERTURA_COMPLETA"

        rows.append({
            "ano_referencia": values[0],
            "ano_alvo": values[1],
            "rotulo_fase_original": values[2],
            "n_registros": n,
            "n_com_inde_atual": int(current.sum()),
            "n_com_inde_futuro": int(future.sum()),
            "n_com_par_inde": int(paired.sum()),
            "cobertura_par_inde_pct": coverage,
            "situacao_cobertura_alvo": status,
            "variaveis_100_ausentes": " | ".join(absent),
            "variaveis_parciais": " | ".join(partial),
            "variaveis_100_preenchidas": " | ".join(complete),
        })

    return pd.DataFrame(rows, columns=columns).sort_values(keys).reset_index(drop=True)
