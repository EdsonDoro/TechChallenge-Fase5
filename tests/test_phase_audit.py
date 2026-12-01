import pandas as pd
import pytest

from src.phase_audit import audit_phase_labels


def test_phase_audit_preserves_labels_and_excludes_final_holdout():
    data = pd.DataFrame({
        "ano_referencia": [2022, 2022, 2023, 2023, 2024],
        "ano_alvo": [2023, 2023, 2024, 2024, 2025],
        "fase": ["0", "1", "ALFA", "FASE 1", "FASE 11"],
        "INDE_atual": [5.0, 6.0, 7.0, 8.0, 9.0],
        "INDE_futuro": [5.5, 6.5, 7.5, 8.5, 9.5],
    })
    result = audit_phase_labels(data)

    assert set(result.rotulo_fase_original) == {"0", "1", "ALFA", "FASE 1"}
    assert len(result) == 4
    assert not result.ano_referencia.eq(2024).any()


def test_phase_audit_reports_period_percentages():
    data = pd.DataFrame({
        "ano_referencia": [2022, 2022, 2022],
        "ano_alvo": [2023, 2023, 2023],
        "fase": ["0", "0", "1"],
        "INDE_atual": [5.0, 5.0, 6.0],
        "INDE_futuro": [5.5, 5.5, 6.5],
    })
    result = audit_phase_labels(data).set_index("rotulo_fase_original")

    assert result.loc["0", "n"] == 2
    assert result.loc["0", "percentual_no_periodo"] == pytest.approx(200 / 3)
    assert result.loc["1", "percentual_no_periodo"] == pytest.approx(100 / 3)


def test_phase_audit_reports_valid_inde_pair_coverage():
    data = pd.DataFrame({
        "ano_referencia": [2023, 2023, 2023],
        "ano_alvo": [2024, 2024, 2024],
        "fase": ["FASE 4", "FASE 4", "FASE 5"],
        "INDE_atual": [5.0, None, 6.0],
        "INDE_futuro": [5.5, 6.0, 6.5],
    })
    result = audit_phase_labels(data).set_index("rotulo_fase_original")

    assert result.loc["FASE 4", "n"] == 2
    assert result.loc["FASE 4", "n_com_par_inde"] == 1
    assert result.loc["FASE 4", "cobertura_par_inde_pct"] == 50.0
    assert result.loc["FASE 5", "cobertura_par_inde_pct"] == 100.0


def test_phase_audit_requires_phase_and_period_columns():
    data = pd.DataFrame({"fase": ["0"]})
    with pytest.raises(ValueError, match="ano_alvo"):
        audit_phase_labels(data)
