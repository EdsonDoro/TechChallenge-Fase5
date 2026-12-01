"""Auditoria agregada de pareamento longitudinal sem exportar identificadores."""
from __future__ import annotations

import pandas as pd

from src.data import _find_ind_e_column, _numeric

DEVELOPMENT_YEARS = (2022, 2023, 2024)


def audit_transitions(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Resume qualidade do pareamento apenas em 2022→23 e 2023→24."""
    rows: list[dict] = []
    for year_from, year_to in zip(DEVELOPMENT_YEARS[:-1], DEVELOPMENT_YEARS[1:]):
        if year_from not in sheets or year_to not in sheets:
            continue
        current, future = sheets[year_from], sheets[year_to]
        current_ra = current["RA"].astype("string").str.strip().replace("", pd.NA) if "RA" in current else pd.Series(pd.NA, index=current.index, dtype="string")
        future_ra = future["RA"].astype("string").str.strip().replace("", pd.NA) if "RA" in future else pd.Series(pd.NA, index=future.index, dtype="string")

        current_valid = current_ra.dropna()
        future_valid = future_ra.dropna()
        current_unique = set(current_valid[current_valid.duplicated(keep=False)].unique())
        future_unique = set(future_valid[future_valid.duplicated(keep=False)].unique())
        current_ids = set(current_valid.unique()) - current_unique
        future_ids = set(future_valid.unique()) - future_unique
        matched = current_ids & future_ids

        current_col = _find_ind_e_column(current, year_from)
        future_col = _find_ind_e_column(future, year_to)
        current_values = _numeric(current[current_col]) if current_col else pd.Series(float("nan"), index=current.index)
        future_values = _numeric(future[future_col]) if future_col else pd.Series(float("nan"), index=future.index)

        current_map = pd.DataFrame({"ra": current_ra, "inde": current_values}).dropna(subset=["ra"])
        future_map = pd.DataFrame({"ra": future_ra, "inde": future_values}).dropna(subset=["ra"])
        current_map = current_map[~current_map["ra"].isin(current_unique)]
        future_map = future_map[~future_map["ra"].isin(future_unique)]
        paired = current_map.merge(future_map, on="ra", how="inner", suffixes=("_atual", "_futuro"))
        complete = paired.dropna(subset=["inde_atual", "inde_futuro"])
        rows.append({
            "ano_referencia": year_from,
            "ano_alvo": year_to,
            "registros_referencia": len(current),
            "registros_alvo": len(future),
            "ra_ausentes_referencia": int(current_ra.isna().sum()),
            "ra_ausentes_alvo": int(future_ra.isna().sum()),
            "ra_duplicados_referencia": int(current_valid.duplicated().sum()),
            "ra_duplicados_alvo": int(future_valid.duplicated().sum()),
            "ra_unicos_validos_referencia": len(current_ids),
            "ra_unicos_validos_alvo": len(future_ids),
            "ra_pareados_unicos": len(matched),
            "ra_sem_pareamento_referencia": len(current_ids - future_ids),
            "ra_sem_pareamento_alvo": len(future_ids - current_ids),
            "pareamento_pct_referencia": float(len(matched) / len(current_ids) * 100) if current_ids else 0.0,
            "pareamento_pct_alvo": float(len(matched) / len(future_ids) * 100) if future_ids else 0.0,
            "coluna_inde_atual": current_col,
            "coluna_inde_futuro": future_col,
            "pares_com_inde_atual": int(paired["inde_atual"].notna().sum()),
            "pares_com_inde_futuro": int(paired["inde_futuro"].notna().sum()),
            "pares_completos_inde": len(complete),
            "cobertura_par_inde_pct": float(len(complete) / len(matched) * 100) if matched else 0.0,
            "inde_atual_fora_0_10": int(((complete["inde_atual"] < 0) | (complete["inde_atual"] > 10)).sum()),
            "inde_futuro_fora_0_10": int(((complete["inde_futuro"] < 0) | (complete["inde_futuro"] > 10)).sum()),
        })
    return pd.DataFrame(rows)
