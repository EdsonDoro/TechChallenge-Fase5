import pandas as pd

from src.stability import analyze_temporal_stability


def _data():
    rows = []
    for year_from, year_to, offset, phase in [
        (2022, 2023, 0.0, "FASE 1"),
        (2023, 2024, 0.5, "FASE 2"),
        (2024, 2025, 4.0, "FASE 9"),
    ]:
        for i in range(10):
            current = 5.0 + i * 0.1
            rows.append({
                "RA": f"student-{i}",
                "ano_referencia": year_from,
                "ano_alvo": year_to,
                "INDE_atual": current,
                "INDE_futuro": current + offset,
                "IDA": current - 0.2 + offset,
                "fase": phase,
                "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_temporal_stability_compares_only_development_periods():
    distributions, shifts, phases = analyze_temporal_stability(_data())
    assert set(distributions.periodo) == {"treino_2022_2023", "validacao_2023_2024"}
    assert set(phases.periodo) == {"treino_2022_2023", "validacao_2023_2024"}
    assert "FASE 9" not in set(phases.fase)
    assert "INDE_futuro" in set(distributions.variavel)
    assert "abs_smd" in shifts.columns


def test_temporal_stability_detects_shift_in_feature_mean():
    _, shifts, _ = analyze_temporal_stability(_data())
    ida = shifts.loc[shifts.variavel.eq("IDA")].iloc[0]
    assert ida.diferenca_media > 0
    assert ida.abs_smd > 0

def test_indicators_by_original_phase_preserves_raw_labels_and_excludes_holdout():
    from src.stability import analyze_indicators_by_original_phase

    data = _data()
    data["fase_original"] = ["0"] * 10 + ["ALFA-G0"] * 10 + ["FASE 9"] * 10
    result = analyze_indicators_by_original_phase(data)

    assert set(result["periodo"]) == {"treino_2022_2023", "validacao_2023_2024"}
    assert set(result["fase_original"]) == {"0", "ALFA-G0"}
    assert not result["fase_original"].isin(["FASE 9"]).any()
    row = result.loc[
        result["periodo"].eq("treino_2022_2023")
        & result["fase_original"].eq("0")
        & result["variavel"].eq("IDA")
    ].iloc[0]
    assert row["n_coorte"] == 10
    assert row["n_preenchidos"] == 10
    assert row["cobertura_pct"] == 100.0

def test_stability_runs_without_final_holdout_period():
    from src.stability import analyze_indicators_by_original_phase

    data = _data()
    development = data.loc[data["ano_alvo"].isin([2023, 2024])].copy()
    distributions, shifts, phases = analyze_temporal_stability(development)
    by_phase = analyze_indicators_by_original_phase(development)

    assert set(distributions["periodo"]) == {"treino_2022_2023", "validacao_2023_2024"}
    assert set(phases["periodo"]) == {"treino_2022_2023", "validacao_2023_2024"}
    assert set(by_phase["periodo"]) == {"treino_2022_2023", "validacao_2023_2024"}
