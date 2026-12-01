import pandas as pd

from src.missingness_patterns import audit_missingness_patterns


def test_missingness_patterns_aggregate_rows_and_exclude_holdout():
    data = pd.DataFrame({
        "ano_referencia": [2023, 2023, 2023, 2024],
        "ano_alvo": [2024, 2024, 2024, 2025],
        "fase": ["FASE 7", "FASE 7", "FASE 4", "FASE 11"],
        "INDE_atual": [None, None, 6.0, None],
        "IDA": [None, None, 8.0, 9.0],
        "IAN": [7.0, 7.5, 8.0, 9.0],
    })
    result = audit_missingness_patterns(data)

    phase7 = result[result["rotulo_fase_original"].eq("FASE 7")]
    assert len(phase7) == 1
    assert phase7.iloc[0]["n_registros"] == 2
    assert phase7.iloc[0]["percentual_na_fase"] == 100
    assert "INDE_atual" in phase7.iloc[0]["assinatura_ausencias"]
    assert "IDA" in phase7.iloc[0]["assinatura_ausencias"]
    assert not result["ano_referencia"].eq(2024).any()


def test_missingness_patterns_identify_complete_rows():
    data = pd.DataFrame({
        "ano_referencia": [2022],
        "ano_alvo": [2023],
        "fase": ["0"],
        "INDE_atual": [6.0],
        "IAN": [7.0],
    })
    result = audit_missingness_patterns(data)
    assert result.iloc[0]["assinatura_ausencias"] == "SEM_AUSENCIAS_NAS_VARIAVEIS_AUDITADAS"
