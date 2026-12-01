import pandas as pd
import pytest

from src.phase_audit import audit_phase_labels


def test_phase_audit_preserves_labels_and_excludes_final_holdout():
    data = pd.DataFrame({
        "ano_referencia": [2022, 2022, 2023, 2023, 2024],
        "ano_alvo": [2023, 2023, 2024, 2024, 2025],
        "fase": ["0", "1", "ALFA", "FASE 1", "FASE 11"],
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
    })
    result = audit_phase_labels(data).set_index("rotulo_fase_original")

    assert result.loc["0", "n"] == 2
    assert result.loc["0", "percentual_no_periodo"] == pytest.approx(200 / 3)
    assert result.loc["1", "percentual_no_periodo"] == pytest.approx(100 / 3)


def test_phase_audit_requires_phase_and_period_columns():
    data = pd.DataFrame({"fase": ["0"]})
    try:
        audit_phase_labels(data)
    except ValueError as exc:
        assert "ano_alvo" in str(exc)
    else:
        raise AssertionError("Era esperado ValueError para colunas ausentes")
