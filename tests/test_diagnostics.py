import pandas as pd

from src.diagnostics import analyze_validation_errors

from tests.test_modeling import _modeling_data


def test_diagnostics_return_feature_importance_and_phase_errors():
    importance, by_phase = analyze_validation_errors(_modeling_data())
    assert {"variavel", "aumento_mae_medio", "desvio_padrao"} <= set(importance.columns)
    assert {"fase", "n", "mae_baseline", "mae_random_forest"} <= set(by_phase.columns)
    assert set(by_phase.fase) == {"Fase 2", "Fase 3"}
    assert by_phase.n.sum() == 12
