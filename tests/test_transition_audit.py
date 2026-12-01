import pandas as pd

from src.transition_audit import audit_transitions


def test_transition_audit_counts_unique_matches_and_complete_inde_pairs():
    sheets = {
        2022: pd.DataFrame({
            "RA": ["A", "B", "C", "C", None],
            "INDE 22": [6.0, None, 8.0, 7.0, 5.0],
        }),
        2023: pd.DataFrame({
            "RA": ["A", "B", "C", "D"],
            "INDE 2023": [6.5, 7.0, 8.5, 9.0],
        }),
        2024: pd.DataFrame({
            "RA": ["A", "B", "C", "D"],
            "INDE 2024": [7.0, 7.5, 8.0, 9.5],
        }),
        # Holdout fornecido de propósito: a função deve ignorá-lo.
        2025: pd.DataFrame({"RA": ["A"], "INDE 2025": [10.0]}),
    }
    result = audit_transitions(sheets)
    assert result[["ano_referencia", "ano_alvo"]].values.tolist() == [[2022, 2023], [2023, 2024]]
    first = result.iloc[0]
    assert first["ra_duplicados_referencia"] == 1
    assert first["ra_ausentes_referencia"] == 1
    assert first["ra_pareados_unicos"] == 2
    # C é excluído por duplicidade na referência; A e B são os únicos IDs válidos pareados.
    assert first["ra_sem_pareamento_referencia"] == 0
    assert first["ra_sem_pareamento_alvo"] == 2
    assert first["pareamento_pct_referencia"] == 100.0
    assert first["pareamento_pct_alvo"] == 50.0
    assert first["pares_completos_inde"] == 1
    assert first["cobertura_par_inde_pct"] == 50.0


def test_transition_audit_handles_missing_ra_column_without_exposing_records():
    sheets = {
        2022: pd.DataFrame({"INDE 22": [6.0]}),
        2023: pd.DataFrame({"RA": ["A"], "INDE 2023": [7.0]}),
    }
    result = audit_transitions(sheets)
    assert result.iloc[0]["ra_ausentes_referencia"] == 1
    assert result.iloc[0]["ra_pareados_unicos"] == 0
    assert "RA" not in result.columns
