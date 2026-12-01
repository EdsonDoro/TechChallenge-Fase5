import pandas as pd
import pytest

from src.methodology_matrix import build_methodology_matrix


def test_methodology_matrix_summarizes_coverage_and_feature_availability():
    data = pd.DataFrame({
        "ano_referencia": [2023, 2023, 2024],
        "ano_alvo": [2024, 2024, 2025],
        "fase": ["FASE 4", "FASE 4", "FASE 11"],
        "INDE_atual": [6.0, None, None],
        "INDE_futuro": [7.0, 7.5, 8.0],
        "IAN": [8.0, 9.0, 9.0],
        "IDA": [7.0, 8.0, 8.0],
    })

    result = build_methodology_matrix(data)
    assert len(result) == 1
    row = result.iloc[0]
    assert row["rotulo_fase_original"] == "FASE 4"
    assert row["n_registros"] == 2
    assert row["n_com_inde_atual"] == 1
    assert row["n_com_inde_futuro"] == 2
    assert row["n_com_par_inde"] == 1
    assert row["cobertura_par_inde_pct"] == 50
    assert row["situacao_cobertura_alvo"] == "COBERTURA_PARCIAL"
    assert "IAN" not in row["variaveis_100_ausentes"]
    assert "IDA" not in row["variaveis_100_ausentes"]
    assert "IDA" in row["variaveis_100_preenchidas"]


def test_methodology_matrix_marks_phase_without_inde_pairs():
    data = pd.DataFrame({
        "ano_referencia": [2023],
        "ano_alvo": [2024],
        "fase": ["FASE 7"],
        "INDE_atual": [None],
        "INDE_futuro": [8.0],
        "IAN": [7.0],
    })
    row = build_methodology_matrix(data).iloc[0]
    assert row["n_com_par_inde"] == 0
    assert row["situacao_cobertura_alvo"] == "SEM_PARES_INDE"
    assert "IAN" in row["variaveis_100_preenchidas"]


def test_methodology_matrix_excludes_final_holdout():
    data = pd.DataFrame({
        "ano_referencia": [2024],
        "ano_alvo": [2025],
        "fase": ["FASE 11"],
        "INDE_atual": [6.0],
        "INDE_futuro": [7.0],
        "IAN": [8.0],
    })
    assert build_methodology_matrix(data).empty


def test_methodology_matrix_requires_phase_and_period_columns():
    with pytest.raises(ValueError, match="ano_alvo"):
        build_methodology_matrix(pd.DataFrame({"fase": ["ALFA"]}))
