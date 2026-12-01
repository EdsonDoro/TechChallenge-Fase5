import pandas as pd

from src.residual_modeling import evaluate_residual_models


def _data():
    rows = []
    for start, end, offset in [(2022, 2023, 0.2), (2023, 2024, 0.4), (2024, 2025, 3.0)]:
        for i in range(24):
            current = 4.0 + i * 0.1
            rows.append({
                "RA": f"student-{i}",
                "ano_referencia": start,
                "ano_alvo": end,
                "INDE_atual": current,
                "INDE_futuro": current + offset + (i % 3) * 0.01,
                "IDA": current * 0.7,
                "idade": 10 + i % 5,
                "fase": "Fase 1" if i < 12 else "Fase 2",
                "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_residual_models_compare_with_persistence_and_keep_final_test_separate():
    result = evaluate_residual_models(_data())
    assert result.modelo.tolist() == [
        "baseline_persistencia", "ridge_delta", "random_forest_delta"
    ]
    assert result.n_treino.eq(24).all()
    assert result.n_validacao.eq(24).all()
    assert set(result.origem_treino) == {"2022_2023"}
    assert set(result.origem_validacao) == {"2023_2024"}
    assert result.mae.notna().all()
    assert result.rmse.notna().all()
