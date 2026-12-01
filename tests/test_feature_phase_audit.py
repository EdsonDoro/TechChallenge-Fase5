import pandas as pd
import pytest

from src.feature_phase_audit import audit_predictors_by_phase


def _data():
    return pd.DataFrame([
        {"ano_referencia": 2022, "ano_alvo": 2023, "fase": "0",
         "INDE_atual": 6.0, "IAN": 7.0, "IDA": 8.0},
        {"ano_referencia": 2022, "ano_alvo": 2023, "fase": "0",
         "INDE_atual": 6.5, "IAN": None, "IDA": 8.5},
        {"ano_referencia": 2022, "ano_alvo": 2023, "fase": "1",
         "INDE_atual": 7.0, "IAN": 6.0, "IDA": 7.0},
        {"ano_referencia": 2023, "ano_alvo": 2024, "fase": "ALFA",
         "INDE_atual": 7.5, "IAN": 6.5, "IDA": None},
        {"ano_referencia": 2023, "ano_alvo": 2024, "fase": "FASE 1",
         "INDE_atual": 8.0, "IAN": 7.0, "IDA": 9.0},
        # O holdout é deliberadamente fornecido e deve ser ignorado.
        {"ano_referencia": 2024, "ano_alvo": 2025, "fase": "FASE 99",
         "INDE_atual": 9.0, "IAN": 10.0, "IDA": 10.0},
    ])


def test_audit_preserves_phase_labels_and_reports_coverage_by_period():
    report = audit_predictors_by_phase(_data())
    assert set(report.ano_referencia) == {2022, 2023}
    assert set(report.ano_alvo) == {2023, 2024}
    assert "FASE 99" not in set(report.rotulo_fase_original)
    assert "0" in set(report.rotulo_fase_original)
    assert "ALFA" in set(report.rotulo_fase_original)

    row = report[
        report.ano_referencia.eq(2022)
        & report.rotulo_fase_original.eq("0")
        & report.variavel.eq("IAN")
    ].iloc[0]
    assert row.n_fase == 2
    assert row.n_preenchidos == 1
    assert row.n_ausentes == 1
    assert row.cobertura_pct == 50.0


def test_audit_does_not_compare_phase_labels_across_periods():
    report = audit_predictors_by_phase(_data())
    assert set(zip(report.ano_referencia, report.rotulo_fase_original)) >= {
        (2022, "0"), (2023, "ALFA")
    }


def test_audit_requires_phase_and_period_columns():
    with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
        audit_predictors_by_phase(pd.DataFrame({"INDE_atual": [5.0]}))
