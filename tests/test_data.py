import pandas as pd

from src.data import (
    build_transition_dataset,
    dataset_integrity_report,
    feature_columns,
    validate_transition_dataset,
)


def _sample_sheets():
    return {
        2022: pd.DataFrame({
            "RA": ["A", "B", "C"], "Fase": [2, 3, 4],
            "INDE 22": [6.0, 7.0, 8.0], "IDA": [5.0, 6.0, 7.0],
            "IEG": [8.0, 8.0, 9.0], "IAA": [7.0, 7.0, 8.0],
            "IPS": [6.0, 7.0, 8.0], "Idade 22": [9, 10, 11],
        }),
        2023: pd.DataFrame({
            "RA": ["A", "B", "D"], "INDE 2023": [6.5, 7.5, 8.5],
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


def test_features_exclude_ra_and_target():
    data = build_transition_dataset(_sample_sheets())
    cols = feature_columns(data)
    assert "INDE_atual" in cols
    assert "IDA" in cols
    assert "RA" not in cols
    assert "INDE_futuro" not in cols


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
