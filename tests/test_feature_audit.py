import pandas as pd

from src.feature_audit import audit_feature_candidates


def _data():
    rows = []
    for start, end, offset in [(2022, 2023, 0.1), (2023, 2024, 0.2), (2024, 2025, 3.0)]:
        for i in range(20):
            current = 5 + i * 0.1
            rows.append({
                "RA": f"ra-{i}", "ano_referencia": start, "ano_alvo": end,
                "INDE_atual": current, "IDA": current * 0.8,
                "matematica": current + 0.2, "portugues": current + 0.1,
                "ingles": current - 0.1,
                "fase": "Fase 1" if i < 10 else "Fase 2",
                "INDE_futuro": current + offset, "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_feature_audit_excludes_identifiers_targets_and_final_test():
    coverage, correlations, ablation = audit_feature_candidates(_data())
    assert not set(coverage.variavel) & {"RA", "INDE_futuro", "variacao_INDE"}
    assert set(ablation.origem_treino) == {"2022_2023"}
    assert set(ablation.origem_validacao) == {"2023_2024"}
    assert ablation.n_treino.eq(20).all()
    assert ablation.n_validacao.eq(20).all()


def test_correlations_are_derived_from_training_only():
    data = _data()
    data.loc[data.ano_referencia.eq(2024), "IDA"] = 9999
    _, correlations, _ = audit_feature_candidates(data)
    row = correlations[
        correlations.variavel_a.eq("INDE_atual") & correlations.variavel_b.eq("IDA")
    ]
    assert len(row) == 1
    assert row.iloc[0].origem == "treino_2022_2023"


def test_feature_with_missing_values_is_flagged_for_missingness_review():
    data = _data()
    # Mantém a variável observável no treino, mas introduz ausências suficientes
    # para verificar que a auditoria não a considera elegível automaticamente.
    data.loc[data.ano_referencia.eq(2022) & data.index.to_series().mod(2).eq(0), "ingles"] = float("nan")
    coverage, _, _ = audit_feature_candidates(data)
    english = coverage[coverage.variavel.eq("ingles")].iloc[0]
    assert not english.elegivel
    assert english.status_cobertura == "CANDIDATA_COM_AUSENCIAS_REQUER_ANALISE"
