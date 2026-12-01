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
