import pandas as pd

from src.diagnostics import analyze_validation_errors


def _data():
    rows = []
    for year_from, year_to, offset in [(2022, 2023, 0.0), (2023, 2024, 0.5), (2024, 2025, 4.0)]:
        for i in range(12):
            current = 5.0 + i * 0.1
            rows.append({
                "RA": f"student-{i}",
                "ano_referencia": year_from,
                "ano_alvo": year_to,
                "INDE_atual": current,
                "INDE_futuro": current + offset + (i % 2) * 0.1,
                "IDA": current - 0.2,
                "fase": "Fase 2" if i < 6 else "Fase 3",
                "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_diagnostics_return_feature_importance_and_phase_errors():
    importance, by_phase = analyze_validation_errors(_data())
    assert {"variavel", "aumento_mae_medio", "desvio_padrao"} <= set(importance.columns)
    assert {"fase", "n", "mae_baseline", "mae_random_forest"} <= set(by_phase.columns)
    assert set(by_phase.fase) == {"Fase 2", "Fase 3"}
    assert by_phase.n.sum() == 12
