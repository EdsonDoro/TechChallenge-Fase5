"""Auditoria de anomalias e estabilidade dos indicadores, somente em desenvolvimento."""
from __future__ import annotations

import pandas as pd

from src.modeling import development_partitions

INDICATORS = [
    "IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE",
    "INDE_atual", "INDE_futuro",
]


def audit_indicator_quality(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna perfis agregados e contagens de anomalias por período/fase.

    A faixa [0, 10] é usada como verificação exploratória para indicadores e
    INDE; valores não são corrigidos, truncados ou imputados. Rótulos originais
    de fase são mantidos. Nenhum identificador individual é exportado.
    """
    train, validation = development_partitions(df)
    phase_col = "fase_original" if "fase_original" in df.columns else "fase"
    profiles: list[dict] = []
    anomalies: list[dict] = []

    for period, frame in (
        ("treino_2022_2023", train),
        ("validacao_2023_2024", validation),
    ):
        if phase_col in frame:
            phases = frame[phase_col].astype("string").str.strip().replace("", pd.NA)
        elif "fase" in frame:
            phases = frame["fase"].astype("string").str.strip().replace("", pd.NA)
        else:
            phases = pd.Series(pd.NA, index=frame.index, dtype="string")

        work = frame.copy()
        work["_fase_auditoria"] = phases.fillna("FASE_NAO_INFORMADA")
        for phase, group in work.groupby("_fase_auditoria", sort=True, dropna=False):
            for indicator in INDICATORS:
                if indicator not in group:
                    continue
                values = pd.to_numeric(group[indicator], errors="coerce")
                observed = values.dropna()
                n = len(group)
                zeros = int(observed.eq(0).sum())
                below = int(observed.lt(0).sum())
                above = int(observed.gt(10).sum())
                profiles.append({
                    "periodo": period,
                    "fase_original": str(phase),
                    "indicador": indicator,
                    "n_coorte": n,
                    "n_preenchidos": int(observed.size),
                    "n_ausentes": int(values.isna().sum()),
                    "cobertura_pct": float(values.notna().mean() * 100) if n else float("nan"),
                    "n_zeros": zeros,
                    "zeros_pct_preenchidos": float(zeros / len(observed) * 100) if len(observed) else float("nan"),
                    "media": float(observed.mean()) if len(observed) else float("nan"),
                    "desvio_padrao": float(observed.std()) if len(observed) > 1 else float("nan"),
                    "mediana": float(observed.median()) if len(observed) else float("nan"),
                    "p10": float(observed.quantile(.10)) if len(observed) else float("nan"),
                    "p90": float(observed.quantile(.90)) if len(observed) else float("nan"),
                    "minimo": float(observed.min()) if len(observed) else float("nan"),
                    "maximo": float(observed.max()) if len(observed) else float("nan"),
                })
                anomalies.append({
                    "periodo": period,
                    "fase_original": str(phase),
                    "indicador": indicator,
                    "n_coorte": n,
                    "n_preenchidos": int(observed.size),
                    "n_zeros": zeros,
                    "n_negativos": below,
                    "n_acima_de_10": above,
                    "n_fora_de_0_a_10": below + above,
                    "minimo_observado": float(observed.min()) if len(observed) else float("nan"),
                    "maximo_observado": float(observed.max()) if len(observed) else float("nan"),
                })

    return pd.DataFrame(profiles), pd.DataFrame(anomalies)
