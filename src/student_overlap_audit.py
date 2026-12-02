"""Auditoria agregada da sobreposição de estudantes entre treino e validação.

RA é utilizado internamente para contar interseções; identificadores nunca são
retornados nem exportados. O holdout 2024→2025 não é consultado.
"""
from __future__ import annotations

import pandas as pd

from src.modeling import TRAIN_PERIOD, VALIDATION_PERIOD


def audit_student_overlap(df: pd.DataFrame) -> pd.DataFrame:
    """Mede a sobreposição de RA nas coortes efetivamente avaliáveis.

    Treino: transições 2022→2023 com INDE futuro numérico.
    Validação: transições 2023→2024 com INDE futuro e atual numéricos.
    """
    required = {
        "RA", "ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro"
    }
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes: {missing}")

    train = df[
        df["ano_referencia"].eq(TRAIN_PERIOD[0])
        & df["ano_alvo"].eq(TRAIN_PERIOD[1])
    ].copy()
    validation = df[
        df["ano_referencia"].eq(VALIDATION_PERIOD[0])
        & df["ano_alvo"].eq(VALIDATION_PERIOD[1])
    ].copy()

    train = train[pd.to_numeric(train["INDE_futuro"], errors="coerce").notna()]
    validation = validation[
        pd.to_numeric(validation["INDE_futuro"], errors="coerce").notna()
        & pd.to_numeric(validation["INDE_atual"], errors="coerce").notna()
    ]

    def valid_ids(frame: pd.DataFrame, label: str) -> set[str]:
        ra = frame["RA"].astype("string").str.strip().replace("", pd.NA)
        if ra.isna().any():
            raise ValueError(f"Há RA ausente na coorte de {label}.")
        if ra.duplicated().any():
            raise ValueError(f"Há RA duplicado na coorte de {label}.")
        return set(ra.astype(str))

    train_ids = valid_ids(train, "treino")
    validation_ids = valid_ids(validation, "validação")
    overlap = train_ids & validation_ids
    union = train_ids | validation_ids

    n_train = len(train_ids)
    n_validation = len(validation_ids)
    n_overlap = len(overlap)
    return pd.DataFrame([{
        "periodo_treino": "2022_2023",
        "periodo_validacao": "2023_2024",
        "registros_treino_elegiveis": len(train),
        "estudantes_treino_unicos": n_train,
        "registros_validacao_elegiveis": len(validation),
        "estudantes_validacao_unicos": n_validation,
        "estudantes_presentes_em_ambos": n_overlap,
        "sobreposicao_pct_treino": n_overlap / n_train * 100 if n_train else 0.0,
        "sobreposicao_pct_validacao": n_overlap / n_validation * 100 if n_validation else 0.0,
        "estudantes_unicos_uniao": len(union),
        "validacao_completamente_independente": n_overlap == 0,
    }])
