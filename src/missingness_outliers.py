"""Diagnóstico de ausências e valores extremos sem usar o teste final."""
from __future__ import annotations

import pandas as pd

from src.data import feature_columns
from src.modeling import temporal_partitions


def analyze_missingness_and_outliers(
    df: pd.DataFrame,
    iqr_factor: float = 1.5,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Retorna missingness, limites IQR do treino e ocorrências na validação.

    Limites são calculados exclusivamente em 2022→2023 e aplicados em
    2022→2023/2023→2024. 2024→2025 é isolado e não aparece nos resultados.
    Nenhum valor é removido, imputado ou winsorizado.
    """
    if iqr_factor <= 0:
        raise ValueError("iqr_factor deve ser positivo.")
    train, validation, _reserved_test = temporal_partitions(df)
    numeric = list(dict.fromkeys(
        feature_columns(train) + (["INDE_futuro"] if "INDE_futuro" in train else [])
    ))
    numeric = [c for c in numeric if c in train.columns]

    missing_rows = []
    for period, frame in (("treino_2022_2023", train), ("validacao_2023_2024", validation)):
        columns = numeric + (["fase"] if "fase" in frame.columns else [])
        for column in columns:
            values = frame[column]
            missing_rows.append({
                "periodo": period,
                "variavel": column,
                "n_total": int(len(frame)),
                "n_ausentes": int(values.isna().sum()),
                "ausentes_pct": float(values.isna().mean() * 100),
                "classificacao": "a_investigar",
            })
            if column == "fase":
                continue
            if column in numeric and "fase" in frame.columns:
                for phase, group in frame.assign(_fase=frame["fase"].astype("string").fillna("Não informada")).groupby("_fase", dropna=False):
                    s = group[column]
                    missing_rows.append({
                        "periodo": period,
                        "variavel": column,
                        "fase": str(phase),
                        "n_total": int(len(group)),
                        "n_ausentes": int(s.isna().sum()),
                        "ausentes_pct": float(s.isna().mean() * 100),
                        "classificacao": "a_investigar",
                    })

    limit_rows = []
    occurrence_rows = []
    for column in numeric:
        reference = pd.to_numeric(train[column], errors="coerce").dropna()
        if reference.empty:
            continue
        q1, q3 = reference.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        lower, upper = float(q1 - iqr_factor * iqr), float(q3 + iqr_factor * iqr)
        limit_rows.append({
            "variavel": column, "n_treino": int(reference.size),
            "q1_treino": float(q1), "q3_treino": float(q3), "iqr_treino": iqr,
            "limite_inferior": lower, "limite_superior": upper,
            "metodo": f"IQR_{iqr_factor:g}", "origem_limites": "treino_2022_2023",
        })
        for period, frame in (("treino_2022_2023", train), ("validacao_2023_2024", validation)):
            values = pd.to_numeric(frame[column], errors="coerce")
            mask = values.notna() & ((values < lower) | (values > upper))
            occurrence_rows.append({
                "periodo": period, "variavel": column,
                "n_avaliado": int(values.notna().sum()),
                "n_extremos_iqr": int(mask.sum()),
                "extremos_iqr_pct": float(mask.sum() / values.notna().sum() * 100) if values.notna().any() else 0.0,
                "min_observado": float(values.min()) if values.notna().any() else float("nan"),
                "max_observado": float(values.max()) if values.notna().any() else float("nan"),
                "n_acima_10": int((values > 10).sum()) if column in {"IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE"} else 0,
                "acao": "reportar_e_investigar_sem_correcao_automatica",
            })
    return pd.DataFrame(missing_rows), pd.DataFrame(limit_rows), pd.DataFrame(occurrence_rows)
