import pandas as pd
import pytest

from src.missingness_audit import audit_missingness_by_phase


def test_missingness_audit_reports_phase_profile_and_joint_missingness():
    data = pd.DataFrame({
        "ano_referencia": [2023, 2023, 2023, 2024],
        "ano_alvo": [2024, 2024, 2024, 2025],
        "fase": ["FASE 7", "FASE 7", "FASE 4", "FASE 11"],
        "INDE_atual": [None, None, 6.0, None],
        "IDA": [7.0, None, 8.0, 9.0],
    })
    result = audit_missingness_by_phase(data)
    phase7_inde = result[
        result["rotulo_fase_original"].eq("FASE 7")
        & result["variavel"].eq("INDE_atual")
    ].iloc[0]
    phase7_ida = result[
        result["rotulo_fase_original"].eq("FASE 7")
        & result["variavel"].eq("IDA")
    ].iloc[0]

    assert phase7_inde["n_registros"] == 2
    assert phase7_inde["n_ausentes"] == 2
    assert phase7_ida["n_preenchidos"] == 1
    assert phase7_ida["n_registros_sem_inde_atual_com_variavel"] == 1
    assert not result["ano_referencia"].eq(2024).any()


def test_missingness_audit_requires_phase_and_period_columns():
    with pytest.raises(ValueError, match="ano_alvo"):
        audit_missingness_by_phase(pd.DataFrame({"fase": ["ALFA"]}))
