import pandas as pd
import pytest

from src.data import (
    build_transition_dataset,
    categorical_feature_columns,
    dataset_integrity_report,
    feature_columns,
    persistence_baseline_report,
    longitudinal_phase_diagnostics,
    normalize_phase,
    raw_phase_code_diagnostics,
    validate_transition_dataset,
)


def _sample_sheets():
    return {
        2022: pd.DataFrame({
            "RA": ["A", "B", "C"], "Fase": ["Fase 2", "Fase 3", "Fase 4"],
            "INDE 22": [6.0, 7.0, 8.0], "IDA": [5.0, 6.0, 7.0],
            "IEG": [8.0, 8.0, 9.0], "IAA": [7.0, 7.0, 8.0],
            "IPS": [6.0, 7.0, 8.0], "Idade 22": [9, 10, 11],
        }),
        2023: pd.DataFrame({
            "RA": ["A", "B", "D"], "Fase": ["Fase 3", "Fase 4", "Fase 5"], "INDE 2023": [6.5, 7.5, 8.5],
        }),
    }


def test_transition_pairs_only_matching_ra_and_uses_future_target():
    data = build_transition_dataset(_sample_sheets())
    assert len(data) == 2
    assert set(data["RA"]) == {"A", "B"}
    assert data["INDE_futuro"].tolist() == [6.5, 7.5]
    assert data["ano_referencia"].unique().tolist() == [2022]
    assert "Nome" not in data.columns


def test_integrity_report_detects_duplicate_ra():
    sheets = _sample_sheets()
    sheets[2022] = pd.concat([sheets[2022], sheets[2022].iloc[[0]]], ignore_index=True)
    report = dataset_integrity_report(sheets)
    assert report.loc[report.ano == 2022, "ra_duplicados"].iloc[0] == 1


def test_features_exclude_ra_and_target_and_keep_phase_categorical():
    data = build_transition_dataset(_sample_sheets())
    numeric = feature_columns(data)
    categorical = categorical_feature_columns(data)
    assert "INDE_atual" in numeric
    assert "IDA" in numeric
    assert "fase" not in numeric
    assert "fase" in categorical
    assert data["fase"].tolist() == ["FASE 2", "FASE 3"]
    assert "RA" not in numeric
    assert "INDE_futuro" not in numeric


def test_quality_gate_rejects_out_of_range_target():
    data = build_transition_dataset(_sample_sheets())
    data.loc[0, "INDE_futuro"] = 12
    assert any("fora do intervalo" in item for item in validate_transition_dataset(data))


def test_numeric_converts_excel_january_1900_date_without_parsing_arbitrary_text():
    from src.data import _numeric

    values = pd.Series(["1900-01-09 00:00:00", "texto livre", "7,5"])
    converted = _numeric(values)
    assert converted.iloc[0] == 9
    assert pd.isna(converted.iloc[1])
    assert converted.iloc[2] == 7.5


def test_transition_rejects_duplicate_ra_in_source():
    sheets = _sample_sheets()
    sheets[2022] = pd.concat([sheets[2022], sheets[2022].iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="RA duplicado"):
        build_transition_dataset(sheets)


def test_transition_rejects_missing_ra_in_source():
    sheets = _sample_sheets()
    sheets[2022].loc[0, "RA"] = " "
    with pytest.raises(ValueError, match="RA ausente"):
        build_transition_dataset(sheets)


def test_persistence_baseline_metrics():
    data = pd.DataFrame({
        "ano_referencia": [2022, 2022, 2023],
        "ano_alvo": [2023, 2023, 2024],
        "INDE_atual": [6.0, 8.0, 7.0],
        "INDE_futuro": [7.0, 7.0, 9.0],
    })
    report = persistence_baseline_report(data)
    first = report.iloc[0]
    assert first["n_avaliado"] == 2
    assert first["mae"] == 1.0
    assert first["rmse"] == 1.0
    assert report.iloc[-1]["ano_referencia"] == "TODOS"


def test_transition_quality_gate_rejects_future_or_non_forward_year():
    data = build_transition_dataset(_sample_sheets())
    data.loc[0, "ano_alvo"] = 2022
    assert any("não posterior" in item for item in validate_transition_dataset(data))



def test_transition_dataset_keeps_future_phase_for_aggregate_diagnostics():
    data = build_transition_dataset(_sample_sheets())
    assert data["fase_futura"].tolist() == ["Fase 3", "Fase 4"]


def test_longitudinal_phase_diagnostics_returns_aggregates_without_identifiers():
    data = build_transition_dataset(_sample_sheets())
    transitions, distributions = longitudinal_phase_diagnostics(data)

    assert transitions["n_estudantes"].sum() == 2
    assert set(transitions["fase_futura"]) == {"FASE 3", "FASE 4"}
    assert set(distributions["papel_fase"]) == {"origem", "destino"}
    assert {"media", "mediana", "p25", "p75"}.issubset(distributions.columns)
    assert "RA" not in transitions.columns
    assert "RA" not in distributions.columns



@pytest.mark.parametrize(("raw", "expected"), [
    ("1A", "FASE 1"), ("1B", "FASE 1"), ("FASE 1", "FASE 1"),
    (" 2l ", "FASE 2"), ("7E", "FASE 7"), ("ALFA", "ALFA"),
    ("modalidade especial", "MODALIDADE ESPECIAL"), (None, pd.NA),
])
def test_normalize_phase_codes(raw, expected):
    result = normalize_phase(raw)
    if expected is pd.NA:
        assert pd.isna(result)
    else:
        assert result == expected


def test_transition_preserves_raw_phase_codes_and_maps_canonical_phase():
    sheets = _sample_sheets()
    sheets[2022].loc[0, "Fase"] = "2A"
    sheets[2023].loc[0, "Fase"] = "3C"
    data = build_transition_dataset(sheets)
    assert data.loc[0, "fase_original"] == "2A"
    assert data.loc[0, "fase"] == "FASE 2"
    assert data.loc[0, "fase_futura_original"] == "3C"
    assert data.loc[0, "fase_futura"] == "FASE 3"


def test_raw_phase_code_diagnostics_are_aggregated():
    from src.data import raw_phase_code_diagnostics

    data = build_transition_dataset(_sample_sheets())
    audit = raw_phase_code_diagnostics(data)
    assert {"codigo_original", "fase_canonica", "n_estudantes", "papel_fase"}.issubset(audit.columns)
    assert "RA" not in audit.columns
