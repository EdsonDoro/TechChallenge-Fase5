"""Analisa estabilidade de distribuições entre treino e validação temporal."""
from __future__ import annotations

import pandas as pd

from src.data import categorical_feature_columns, feature_columns
from src.modeling import temporal_partitions


def analyze_temporal_stability(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compara 2022→23 e 2023→24; o teste 2024→25 não participa dos cálculos."""
    train, validation, _reserved_test = temporal_partitions(df)

    numeric = feature_columns(train)
    numeric = [c for c in numeric if c not in {"RA", "variacao_INDE"}]
    # INDE futuro é alvo, mas sua distribuição é útil como diagnóstico de mudança temporal.
    numeric_diagnostics = list(dict.fromkeys(numeric + ["INDE_futuro"]))

    distribution_rows = []
    for period, frame in (("treino_2022_2023", train), ("validacao_2023_2024", validation)):
        for column in numeric_diagnostics:
            if column not in frame.columns:
                continue
            values = pd.to_numeric(frame[column], errors="coerce")
            valid = values.dropna()
            distribution_rows.append({
                "periodo": period,
                "variavel": column,
                "n_total": int(len(frame)),
                "n_preenchidos": int(valid.size),
                "ausentes_pct": float(values.isna().mean() * 100),
                "media": float(valid.mean()) if not valid.empty else float("nan"),
                "desvio_padrao": float(valid.std()) if valid.size > 1 else float("nan"),
                "mediana": float(valid.median()) if not valid.empty else float("nan"),
                "p10": float(valid.quantile(0.10)) if not valid.empty else float("nan"),
                "p90": float(valid.quantile(0.90)) if not valid.empty else float("nan"),
            })
    distributions = pd.DataFrame(distribution_rows)

    # Diferença padronizada de médias: medida descritiva, não teste de hipótese.
    shift_rows = []
    for column in numeric_diagnostics:
        if column not in train.columns or column not in validation.columns:
            continue
        a = pd.to_numeric(train[column], errors="coerce").dropna()
        b = pd.to_numeric(validation[column], errors="coerce").dropna()
        if a.empty or b.empty:
            continue
        pooled_sd = (((a.var(ddof=1) if len(a) > 1 else 0) +
                      (b.var(ddof=1) if len(b) > 1 else 0)) / 2) ** 0.5
        smd = (float(b.mean()) - float(a.mean())) / pooled_sd if pooled_sd > 0 else float("nan")
        shift_rows.append({
            "variavel": column,
            "media_treino": float(a.mean()),
            "media_validacao": float(b.mean()),
            "diferenca_media": float(b.mean() - a.mean()),
            "smd": float(smd),
            "ausentes_treino_pct": float(pd.to_numeric(train[column], errors="coerce").isna().mean() * 100),
            "ausentes_validacao_pct": float(pd.to_numeric(validation[column], errors="coerce").isna().mean() * 100),
        })
    shifts = pd.DataFrame(shift_rows)
    if not shifts.empty:
        shifts["abs_smd"] = shifts["smd"].abs()
        shifts = shifts.sort_values("abs_smd", ascending=False, ignore_index=True)

    phase_rows = []
    if "fase" in train.columns or "fase" in validation.columns:
        train_phase = (
            train["fase"].astype("string").fillna("Não informada")
            if "fase" in train.columns else pd.Series("Não informada", index=train.index)
        )
        valid_phase = (
            validation["fase"].astype("string").fillna("Não informada")
            if "fase" in validation.columns else pd.Series("Não informada", index=validation.index)
        )
        for period, series in (("treino_2022_2023", train_phase), ("validacao_2023_2024", valid_phase)):
            counts = series.value_counts(dropna=False)
            for phase, count in counts.items():
                phase_rows.append({
                    "periodo": period,
                    "fase": str(phase),
                    "n": int(count),
                    "percentual": float(count / len(series) * 100) if len(series) else 0.0,
                })
    phase_distribution = pd.DataFrame(phase_rows)
    return distributions, shifts, phase_distribution

def analyze_indicators_by_original_phase(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Resume indicadores por período e rótulo bruto da fase, sem equivalência presumida."""
    train, validation, _reserved_test = temporal_partitions(df)
    phase_col = "fase_original" if "fase_original" in df.columns else "fase"
    indicators = [
        column for column in [
            "IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE",
            "INDE_atual", "INDE_futuro",
        ]
        if column in df.columns
    ]

    rows = []
    for period, frame in (
        ("treino_2022_2023", train),
        ("validacao_2023_2024", validation),
    ):
        if phase_col not in frame.columns:
            phase_values = pd.Series("FASE_NAO_INFORMADA", index=frame.index)
        else:
            phase_values = (
                frame[phase_col].astype("string").str.strip()
                .replace("", pd.NA).fillna("FASE_NAO_INFORMADA")
            )
        working = frame.copy()
        working["_fase_original_auditoria"] = phase_values
        for phase, group in working.groupby("_fase_original_auditoria", dropna=False, sort=True):
            for indicator in indicators:
                values = pd.to_numeric(group[indicator], errors="coerce")
                valid = values.dropna()
                rows.append({
                    "periodo": period,
                    "fase_original": str(phase),
                    "variavel": indicator,
                    "n_coorte": int(len(group)),
                    "n_preenchidos": int(valid.size),
                    "n_ausentes": int(values.isna().sum()),
                    "cobertura_pct": float(values.notna().mean() * 100) if len(values) else float("nan"),
                    "media": float(valid.mean()) if not valid.empty else float("nan"),
                    "desvio_padrao": float(valid.std()) if valid.size > 1 else float("nan"),
                    "mediana": float(valid.median()) if not valid.empty else float("nan"),
                    "p10": float(valid.quantile(.10)) if not valid.empty else float("nan"),
                    "p90": float(valid.quantile(.90)) if not valid.empty else float("nan"),
                    "minimo": float(valid.min()) if not valid.empty else float("nan"),
                    "maximo": float(valid.max()) if not valid.empty else float("nan"),
                    "n_zeros": int(valid.eq(0).sum()),
                })
    return pd.DataFrame(rows)
