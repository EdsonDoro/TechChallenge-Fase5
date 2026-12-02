import pandas as pd
import pytest

from src.delta_adjustment import (
    evaluate_delta_adjustments,
    evaluate_grouped_delta_adjustments,
)


def _dataset(n=10):
    rows = []
    for i in range(n):
        current = 5.0 + i * 0.1
        rows.append({
            "RA": f"id-{i}", "ano_referencia": 2022, "ano_alvo": 2023,
            "INDE_atual": current, "INDE_futuro": current + (0.2 if i % 2 == 0 else -0.1),
        })
        rows.append({
            "RA": f"id-{i}", "ano_referencia": 2023, "ano_alvo": 2024,
            "INDE_atual": current + (0.2 if i % 2 == 0 else -0.1),
            "INDE_futuro": current + (0.3 if i % 2 == 0 else -0.2),
        })
    rows.append({
        "RA": "holdout", "ano_referencia": 2024, "ano_alvo": 2025,
        "INDE_atual": 8.0, "INDE_futuro": 1.0,
    })
    return pd.DataFrame(rows)


def test_temporal_adjustments_use_only_development_periods():
    df = _dataset()
    result = evaluate_delta_adjustments(df).set_index("experimento")
    assert result.loc["correcao_media_historica", "correcao_delta_treino"] == pytest.approx(0.05)
    assert result.loc["correcao_mediana_historica", "correcao_delta_treino"] == pytest.approx(0.05)
    changed = df.copy()
    changed.loc[changed.ano_referencia.eq(2024), ["INDE_atual", "INDE_futuro"]] = [0.0, 10.0]
    pd.testing.assert_frame_equal(result, evaluate_delta_adjustments(changed).set_index("experimento"))


def test_grouped_adjustments_validate_each_shared_student_once():
    result = evaluate_grouped_delta_adjustments(_dataset(), n_splits=5)
    oof = result[result.tipo_resultado.eq("oof_agregado")]
    assert set(oof.experimento) == {
        "baseline_persistencia", "correcao_media_historica",
        "correcao_mediana_historica",
    }
    assert set(oof.n_validacao) == {10}
    assert "RA" not in result.columns


def test_grouped_adjustments_are_invariant_to_holdout_values():
    df = _dataset()
    original = evaluate_grouped_delta_adjustments(df, n_splits=5)
    changed = df.copy()
    changed.loc[changed.ano_referencia.eq(2024), ["INDE_atual", "INDE_futuro"]] = [0.0, 10.0]
    pd.testing.assert_frame_equal(original, evaluate_grouped_delta_adjustments(changed, n_splits=5))


def test_grouped_adjustments_reject_duplicate_ra():
    df = _dataset()
    duplicate = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="duplicado"):
        evaluate_grouped_delta_adjustments(duplicate, n_splits=5)


def test_adjustments_require_both_development_periods():
    df = _dataset()
    with pytest.raises(ValueError, match="precisam ter pares completos"):
        evaluate_delta_adjustments(df[df.ano_referencia.eq(2022)])
