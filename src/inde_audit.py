"""Auditoria descritiva das colunas INDE nos anos de desenvolvimento."""
from __future__ import annotations

import itertools
import pandas as pd

from src.data import _find_ind_e_column, _norm, _numeric

DEVELOPMENT_YEARS = (2022, 2023, 2024)


def audit_inde_columns(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Resume todas as colunas INDE em 2022–2024; não acessa o holdout."""
    rows: list[dict] = []
    for year in DEVELOPMENT_YEARS:
        if year not in sheets:
            continue
        frame = sheets[year]
        candidates = [column for column in frame.columns if "inde" in _norm(column)]
        selected = _find_ind_e_column(frame, year)
        for column in candidates:
            values = _numeric(frame[column]).dropna()
            rows.append({
                "ano_aba": year,
                "coluna_original": str(column),
                "selecionada_pela_regra_atual": column == selected,
                "n_registros": len(frame),
                "n_preenchidos": int(values.size),
                "n_ausentes_ou_nao_numericos": int(len(frame) - values.size),
                "cobertura_pct": float(values.size / len(frame) * 100) if len(frame) else 0.0,
                "valores_unicos": int(values.nunique()),
                "minimo": float(values.min()) if not values.empty else float("nan"),
                "maximo": float(values.max()) if not values.empty else float("nan"),
                "media": float(values.mean()) if not values.empty else float("nan"),
                "mediana": float(values.median()) if not values.empty else float("nan"),
                "desvio_padrao": float(values.std()) if values.size > 1 else float("nan"),
            })
    return pd.DataFrame(rows)


def compare_inde_columns(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Compara colunas INDE dentro da mesma aba, somente em 2022–2024."""
    rows: list[dict] = []
    for year in DEVELOPMENT_YEARS:
        if year not in sheets:
            continue
        frame = sheets[year]
        candidates = [column for column in frame.columns if "inde" in _norm(column)]
        for left, right in itertools.combinations(candidates, 2):
            a = _numeric(frame[left])
            b = _numeric(frame[right])
            paired = pd.DataFrame({"a": a, "b": b}).dropna()
            n = len(paired)
            equal = int(paired["a"].eq(paired["b"]).sum())
            diff = paired["a"] - paired["b"]
            corr = paired["a"].corr(paired["b"]) if n > 1 else float("nan")
            rows.append({
                "ano_aba": year,
                "coluna_a": str(left),
                "coluna_b": str(right),
                "n_pares": n,
                "n_iguais_exatos": equal,
                "n_diferentes": n - equal,
                "diferenca_media_a_menos_b": float(diff.mean()) if n else float("nan"),
                "diferenca_absoluta_media": float(diff.abs().mean()) if n else float("nan"),
                "correlacao_pearson": float(corr) if pd.notna(corr) else float("nan"),
            })
    return pd.DataFrame(rows)
