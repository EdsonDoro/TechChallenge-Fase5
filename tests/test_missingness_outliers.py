import pandas as pd
import pytest

from src.missingness_outliers import analyze_missingness_and_outliers


def _data():
    rows = []
    for start, end, values, phase in [
        (2022, 2023, [1.0, 2.0, 3.0, 4.0], "FASE 1"),
        (2023, 2024, [2.0, 3.0, 4.0, 100.0], "FASE 2"),
        (2024, 2025, [999.0, 999.0, 999.0, 999.0], "FASE 9"),
    ]:
        for i, value in enumerate(values):
            rows.append({
                "RA": f"ra-{i}", "ano_referencia": start, "ano_alvo": end,
                "INDE_atual": value, "INDE_futuro": min(value, 9.0),
                "IDA": None if i == 0 and start == 2023 else value,
                "fase": phase,
            })
    return pd.DataFrame(rows)


def test_missingness_and_outliers_exclude_final_test():
    missing, limits, occurrences = analyze_missingness_and_outliers(_data())
    assert "FASE 9" not in set(missing.get("fase", pd.Series(dtype=str)))
    assert "999.0" not in limits.to_string()
    assert set(occurrences.periodo) == {"treino_2022_2023", "validacao_2023_2024"}


def test_iqr_limits_come_only_from_training_and_flag_validation_extreme():
    _, limits, occurrences = analyze_missingness_and_outliers(_data())
    inde = limits.loc[limits.variavel.eq("INDE_atual")].iloc[0]
    assert inde.limite_superior == pytest.approx(5.5)
    valid = occurrences.loc[
        occurrences.variavel.eq("INDE_atual") &
        occurrences.periodo.eq("validacao_2023_2024")
    ].iloc[0]
    assert valid.n_extremos_iqr == 1


def test_missing_values_are_classified_for_investigation_not_zero():
    missing, _, _ = analyze_missingness_and_outliers(_data())
    ida = missing.loc[
        missing.variavel.eq("IDA") &
        missing.periodo.eq("validacao_2023_2024") &
        missing.fase.eq("FASE 2")
    ].iloc[0]
    assert ida.n_ausentes == 1
    assert ida.classificacao == "a_investigar"


def test_iqr_factor_must_be_positive():
    with pytest.raises(ValueError):
        analyze_missingness_and_outliers(_data(), 0)
