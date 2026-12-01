import pandas as pd
import pytest

from src.delta_stability import summarize_delta_shift


def _data():
    rows = []
    for start, end, delta in [(2022, 2023, -0.2), (2023, 2024, 0.4), (2024, 2025, 9.0)]:
        for i in range(8):
            rows.append({
                "RA": f"{start}-{i}",
                "ano_referencia": start,
                "ano_alvo": end,
                "INDE_atual": 5.0,
                "INDE_futuro": 5.0 + delta,
                "fase": "FASE 1" if i < 4 else "FASE 2",
            })
    return pd.DataFrame(rows)


def test_delta_stability_compares_development_periods_and_excludes_final_test():
    result = summarize_delta_shift(_data())
    assert set(result.periodo) == {"treino_2022_2023", "validacao_2023_2024"}
    total = result[result.fase.eq("TOTAL")].set_index("periodo")
    assert total.loc["treino_2022_2023", "media_delta"] == pytest.approx(-0.2)
    assert total.loc["validacao_2023_2024", "media_delta"] == pytest.approx(0.4)
    assert result.loc[result.fase.eq("TOTAL"), "n"].eq(8).all()
    assert result.loc[~result.fase.eq("TOTAL"), "n"].eq(4).all()
