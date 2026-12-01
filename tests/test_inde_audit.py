import pandas as pd

from src.inde_audit import audit_inde_columns, compare_inde_columns


def test_inde_audit_lists_all_columns_and_marks_operational_selection():
    sheets = {
        2022: pd.DataFrame({
            "INDE 22": [6.0, 7.0, None],
            "INDE 21": [5.5, 6.5, 7.5],
            "Outra": [1, 2, 3],
        }),
        2025: pd.DataFrame({"INDE 2025": [9.0]}),
    }
    result = audit_inde_columns(sheets)
    assert set(result["coluna_original"]) == {"INDE 22", "INDE 21"}
    selected = result[result["selecionada_pela_regra_atual"]]
    assert selected.iloc[0]["coluna_original"] == "INDE 22"
    assert selected.iloc[0]["n_preenchidos"] == 2
    assert not result["ano_aba"].eq(2025).any()


def test_inde_comparison_reports_exact_and_numeric_differences():
    sheets = {
        2023: pd.DataFrame({
            "INDE 2023": [6.0, 7.0, None],
            "INDE 22": [6.0, 6.5, 8.0],
        }),
        2024: pd.DataFrame({"INDE 2024": [7.0]}),
    }
    result = compare_inde_columns(sheets)
    assert len(result) == 1
    row = result.iloc[0]
    assert row["n_pares"] == 2
    assert row["n_iguais_exatos"] == 1
    assert row["n_diferentes"] == 1
    assert row["diferenca_media_a_menos_b"] == 0.25


def test_inde_audit_returns_empty_frames_when_no_inde_columns_exist():
    sheets = {2022: pd.DataFrame({"RA": ["A"], "Fase": ["0"]})}
    assert audit_inde_columns(sheets).empty
    assert compare_inde_columns(sheets).empty
