import pandas as pd
import pytest

from src.modeling import temporal_partitions, development_partitions, train_and_evaluate, evaluate_phase_errors


def _modeling_data():
    rows = []
    for year_from, year_to, offset in [(2022, 2023, 0.0), (2023, 2024, 0.5), (2024, 2025, 4.0)]:
        for i in range(12):
            current = 5.0 + i * 0.1
            rows.append({
                "RA": f"student-{i}",
                "ano_referencia": year_from,
                "ano_alvo": year_to,
                "INDE_atual": current,
                "INDE_futuro": current + offset + (i % 2) * 0.1,
                "IDA": current - 0.2,
                "fase": "Fase 2" if i < 6 else "Fase 3",
                "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_temporal_partitions_keep_final_test_separate():
    train, validation, final_test = temporal_partitions(_modeling_data())
    assert set(train.ano_alvo) == {2023}
    assert set(validation.ano_alvo) == {2024}
    assert set(final_test.ano_alvo) == {2025}


def test_temporal_partitions_fail_when_a_period_is_missing():
    data = _modeling_data()
    data = data[data.ano_alvo.ne(2025)]
    with pytest.raises(ValueError, match="Partições temporais incompletas"):
        temporal_partitions(data)


def test_development_partitions_do_not_require_final_holdout():
    data = _modeling_data()
    development = data[data.ano_alvo.ne(2025)].copy()

    train, validation = development_partitions(development)

    assert set(zip(train.ano_referencia, train.ano_alvo)) == {(2022, 2023)}
    assert set(zip(validation.ano_referencia, validation.ano_alvo)) == {(2023, 2024)}
    assert len(train) == 12
    assert len(validation) == 12


def test_training_metrics_are_identical_with_or_without_final_holdout():
    data = _modeling_data()
    development = data[data.ano_alvo.ne(2025)].copy()

    with_holdout = train_and_evaluate(data)
    without_holdout = train_and_evaluate(development)

    pd.testing.assert_frame_equal(with_holdout, without_holdout)


def test_models_compare_against_baseline_without_using_final_test():
    result = train_and_evaluate(_modeling_data())
    assert result.modelo.tolist() == [
        "baseline_persistencia", "ridge", "random_forest"
    ]
    assert result.n_avaliado.nunique() == 1
    assert result.loc[result.modelo.eq("baseline_persistencia"), "mae"].iloc[0] > 0


def test_all_models_use_same_validation_cohort_when_current_inde_is_missing():
    data = _modeling_data()
    missing_current = data.index[
        data.ano_referencia.eq(2023) & data.ano_alvo.eq(2024)
    ][0]
    data.loc[missing_current, "INDE_atual"] = float("nan")

    result = train_and_evaluate(data)

    assert result.n_avaliado.tolist() == [11, 11, 11]



def test_phase_error_analysis_returns_only_aggregated_metrics():
    data = _modeling_data()
    phase_metrics, error_distribution = evaluate_phase_errors(data)

    assert set(phase_metrics["modelo"]) == {
        "baseline_persistencia", "random_forest_completo"
    }
    assert phase_metrics["n"].sum() == 24
    assert set(error_distribution["modelo"]) == {
        "baseline_persistencia", "random_forest_completo"
    }
    assert "RA" not in phase_metrics.columns
    assert "RA" not in error_distribution.columns



def test_error_by_inde_band_uses_validation_cohort_and_returns_aggregates():
    from src.modeling import evaluate_error_by_inde_band

    data = _modeling_data()
    result = evaluate_error_by_inde_band(data)

    assert set(result["modelo"]) == {
        "baseline_persistencia", "random_forest_completo"
    }
    assert result["n"].sum() == 24
    assert {"faixa_inde_inicial", "mae", "rmse", "erro_medio_assinado"} <= set(result.columns)
    assert "RA" not in result.columns
