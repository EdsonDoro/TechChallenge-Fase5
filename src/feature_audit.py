"""Auditoria de cobertura, redundância e contribuição incremental dos preditores."""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from src.data import categorical_feature_columns, feature_columns
from src.modeling import _build_pipeline, temporal_partitions

FEATURE_GROUPS = {
    "inde_atual": ["INDE_atual"],
    "indicadores": ["IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE"],
    "notas": ["matematica", "portugues", "ingles"],
    "contexto": ["idade", "ano_ingresso", "fase"],
}
FORBIDDEN = {"RA", "Nome", "INDE_futuro", "variacao_INDE", "ano_referencia", "ano_alvo"}


def audit_feature_candidates(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Retorna cobertura, correlações absolutas e ablação RF na validação temporal.

    Estatísticas/correlações são calculadas no treino 2022→2023.
    Ablações são treinadas no mesmo treino e avaliadas em 2023→2024.
    2024→2025 é separado e não consultado.
    """
    train, validation, _reserved = temporal_partitions(df)
    numeric = [c for c in feature_columns(train) if c not in FORBIDDEN]
    categorical = [c for c in categorical_feature_columns(train) if c not in FORBIDDEN]
    candidates = numeric + categorical
    if not candidates:
        raise ValueError("Nenhuma variável candidata disponível no treino.")

    coverage = pd.DataFrame([{
        "variavel": col,
        "tipo": "categorica" if col in categorical else "numerica",
        "n_treino": len(train),
        "n_preenchidos_treino": int(train[col].notna().sum()),
        "ausentes_treino_pct": float(train[col].isna().mean() * 100),
        "grupo": next((g for g, cols in FEATURE_GROUPS.items() if col in cols), "outros"),
        "elegivel": True,
    } for col in candidates])

    numeric_present = [c for c in numeric if pd.to_numeric(train[c], errors="coerce").notna().any()]
    correlations = train[numeric_present].apply(pd.to_numeric, errors="coerce").corr()
    corr_rows = []
    for i, left in enumerate(numeric_present):
        for right in numeric_present[i + 1:]:
            value = correlations.loc[left, right]
            if pd.notna(value):
                corr_rows.append({
                    "variavel_a": left, "variavel_b": right,
                    "correlacao_pearson": float(value),
                    "correlacao_absoluta": float(abs(value)),
                    "origem": "treino_2022_2023",
                })
    corr_report = pd.DataFrame(corr_rows, columns=[
        "variavel_a", "variavel_b", "correlacao_pearson",
        "correlacao_absoluta", "origem"
    ]).sort_values("correlacao_absoluta", ascending=False, ignore_index=True)

    train = train.dropna(subset=["INDE_futuro"]).copy()
    validation = validation.dropna(subset=["INDE_futuro", "INDE_atual"]).copy()
    y_train = pd.to_numeric(train["INDE_futuro"], errors="coerce")
    y_valid = pd.to_numeric(validation["INDE_futuro"], errors="coerce")
    train = train.loc[y_train.notna()].copy()
    validation = validation.loc[y_valid.notna()].copy()
    y_train = y_train.loc[y_train.notna()]
    y_valid = y_valid.loc[y_valid.notna()]
    if train.empty or validation.empty:
        raise ValueError("Dados insuficientes para ablação temporal.")

    groups = {
        "todos_candidatos": candidates,
        "sem_inde_atual": [c for c in candidates if c != "INDE_atual"],
        "somente_inde_atual": [c for c in candidates if c == "INDE_atual"],
        "indicadores_sem_inde": [c for c in candidates if c in FEATURE_GROUPS["indicadores"]],
        "notas_contexto_sem_inde": [c for c in candidates if c in FEATURE_GROUPS["notas"] + FEATURE_GROUPS["contexto"]],
    }
    rows = []
    for name, selected in groups.items():
        if not selected:
            continue
        nums = [c for c in selected if c in numeric]
        cats = [c for c in selected if c in categorical]
        pipeline = _build_pipeline(
            nums, cats,
            RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1),
        )
        pipeline.fit(train[selected], y_train)
        prediction = pipeline.predict(validation[selected])
        rows.append({
            "experimento": name, "variaveis": ", ".join(selected),
            "n_variaveis": len(selected), "n_treino": len(train),
            "n_validacao": len(validation),
            "mae_validacao": float(mean_absolute_error(y_valid, prediction)),
            "origem_treino": "2022_2023", "origem_validacao": "2023_2024",
        })
    ablation = pd.DataFrame(rows).sort_values("mae_validacao", ignore_index=True)
    return coverage, corr_report, ablation
