import pandas as pd
import pytest

from src.predictor_eligibility import build_predictor_eligibility


def _report():
    return pd.DataFrame([
        # 2022→2023: X completo; Y parcial.
        {"ano_referencia": 2022, "ano_alvo": 2023, "rotulo_fase_original": "0",
         "variavel": "X", "n_fase": 20, "n_preenchidos": 20, "n_ausentes": 0, "cobertura_pct": 100.0},
        {"ano_referencia": 2022, "ano_alvo": 2023, "rotulo_fase_original": "0",
         "variavel": "Y", "n_fase": 20, "n_preenchidos": 10, "n_ausentes": 10, "cobertura_pct": 50.0},
        {"ano_referencia": 2022, "ano_alvo": 2023, "rotulo_fase_original": "1",
         "variavel": "Z", "n_fase": 20, "n_preenchidos": 0, "n_ausentes": 20, "cobertura_pct": 0.0},
        # 2023→2024: X completo; Y ausente parcialmente; Z disponível.
        {"ano_referencia": 2023, "ano_alvo": 2024, "rotulo_fase_original": "ALFA",
         "variavel": "X", "n_fase": 20, "n_preenchidos": 20, "n_ausentes": 0, "cobertura_pct": 100.0},
        {"ano_referencia": 2023, "ano_alvo": 2024, "rotulo_fase_original": "ALFA",
         "variavel": "Y", "n_fase": 20, "n_preenchidos": 20, "n_ausentes": 0, "cobertura_pct": 100.0},
        {"ano_referencia": 2023, "ano_alvo": 2024, "rotulo_fase_original": "ALFA",
         "variavel": "Z", "n_fase": 20, "n_preenchidos": 20, "n_ausentes": 0, "cobertura_pct": 100.0},
        # Holdout: deve ser descartado.
        {"ano_referencia": 2024, "ano_alvo": 2025, "rotulo_fase_original": "FASE 99",
         "variavel": "Z", "n_fase": 100, "n_preenchidos": 100, "n_ausentes": 0, "cobertura_pct": 100.0},
    ])


def test_classifies_complete_restricted_and_unavailable_predictors():
    summary, detail = build_predictor_eligibility(_report())
    statuses = summary.set_index("variavel").status_elegibilidade.to_dict()
    assert statuses == {
        "X": "DISPONIVEL_GERAL",
        "Y": "DISPONIVEL_COM_RESTRICOES",
        "Z": "INDISPONIVEL_NO_PERIODO",
    }
    assert not detail.ano_referencia.eq(2024).any()


def test_keeps_phase_labels_separate_and_marks_small_groups():
    report = _report()
    report.loc[report.variavel.eq("X") & report.ano_referencia.eq(2023), "n_fase"] = 10
    report.loc[report.variavel.eq("X") & report.ano_referencia.eq(2023), "n_preenchidos"] = 10
    report.loc[report.variavel.eq("X") & report.ano_referencia.eq(2023), "cobertura_pct"] = 100.0
    _, detail = build_predictor_eligibility(report)
    assert set(zip(detail.ano_referencia, detail.rotulo_fase_original)) >= {
        (2022, "0"), (2023, "ALFA")
    }
    small = detail[detail.variavel.eq("X") & detail.ano_referencia.eq(2023)].iloc[0]
    assert small.amostra_fase == "PEQUENA"


def test_requires_phase_coverage_fields():
    with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
        build_predictor_eligibility(pd.DataFrame({"variavel": ["X"]}))
