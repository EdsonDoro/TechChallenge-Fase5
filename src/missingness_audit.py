"""Auditoria agregada de ausências por período e rótulo original de fase."""
from __future__ import annotations

import pandas as pd

AUDIT_FEATURES = [
    "INDE_atual", "IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV",
    "ITP", "OE", "idade", "ano_ingresso", "matematica", "portugues", "ingles",
]


def audit_missingness_by_phase(df: pd.DataFrame) -> pd.DataFrame:
    """Resume preenchimento por fase sem expor identificadores individuais.

    Considera apenas 2022→2023 e 2023→2024. Os rótulos de fase são
    preservados literalmente; 2024→2025 fica reservado como holdout.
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
    data["rotulo_fase_original"] = (
        data["fase"].astype("string").str.strip()
    )
    data = data.loc[data["rotulo_fase_original"].ne("")].copy()
    if data.empty:
        return pd.DataFrame(columns=[
            "ano_referencia", "ano_alvo", "rotulo_fase_original",
            "variavel", "n_registros", "n_preenchidos", "n_ausentes",
            "ausentes_pct", "n_registros_sem_inde_atual_com_variavel",
        ])

    for column in AUDIT_FEATURES:
        if column not in data:
            data[column] = float("nan")
        data[column] = pd.to_numeric(data[column], errors="coerce")

    groups = ["ano_referencia", "ano_alvo", "rotulo_fase_original"]
    rows: list[dict] = []
    for keys, group in data.groupby(groups, sort=True, dropna=False):
        current_missing = group["INDE_atual"].isna()
        for variable in AUDIT_FEATURES:
            present = group[variable].notna()
            rows.append({
                "ano_referencia": keys[0],
                "ano_alvo": keys[1],
                "rotulo_fase_original": keys[2],
                "variavel": variable,
                "n_registros": len(group),
                "n_preenchidos": int(present.sum()),
                "n_ausentes": int((~present).sum()),
                "ausentes_pct": float((~present).mean() * 100),
                "n_registros_sem_inde_atual_com_variavel": int(
                    (current_missing & present).sum()
                ),
            })
    return pd.DataFrame(rows)
