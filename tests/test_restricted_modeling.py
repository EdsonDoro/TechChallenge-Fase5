import pandas as pd
import pytest

from src.modeling import evaluate_feature_sets


def _data():
    rows = []
    for start, end, offset in [(2022, 2023, 0.15), (2023, 2024, 0.35), (2024, 2025, 5.0)]:
        for i in range(24):
            current = 4.5 + i * 0.12
            rows.append({
                "RA": f"student-{i}",
                "ano_referencia": start,
                "ano_alvo": end,
                "INDE_atual": current,
                "INDE_futuro": current + offset + (i % 3) * 0.04,
                "IAA": 5.0 + i * 0.08,
                "IAN": 6.0 + i * 0.03,
                "idade": 10 + (i % 8),
                "ano_ingresso": 2018 + (i % 5),
                "IDA": 4.0 + i * 0.1,
                "matematica": 5.0 + i * 0.06,
                "fase": "Fase 1" if i < 12 else "Fase 2",
                "variacao_INDE": offset,
            })
    return pd.DataFrame(rows)


def test_restricted_experiment_compares_four_methods_on_same_cohort():
    result = evaluate_feature_sets(_data())
    assert result.experimento.tolist() == [
        "baseline_persistencia",
        "random_forest_completo",
        "random_forest_restrito",
        "ridge_restrito",
    ]
    assert result.n_validacao.nunique() == 1
    assert result.n_treino.nunique() == 1
    assert result.n_validacao.iloc[0] == 24
    assert result.loc[
        result.experimento.eq("random_forest_restrito"), "variaveis"
    ].iloc[0] == "INDE_atual, IAA, IAN, idade, ano_ingresso"


def test_holdout_changes_do_not_change_experiment_results():
    data = _data()
    original = evaluate_feature_sets(data)
    changed = data.copy()
    mask = changed.ano_referencia.eq(2024) & changed.ano_alvo.eq(2025)
    changed.loc[mask, "INDE_futuro"] = -999999
    changed.loc[mask, "INDE_atual"] = 999999
    changed.loc[mask, "IAA"] = -999999
    repeated = evaluate_feature_sets(changed)
    pd.testing.assert_frame_equal(original, repeated)


def test_missing_restricted_predictor_fails_with_clear_message():
    data = _data().drop(columns=["IAA"])
    with pytest.raises(ValueError, match="Preditores restritos ausentes no treino"):
        evaluate_feature_sets(data)


def test_forbidden_target_cannot_be_selected_as_predictor():
    with pytest.raises(ValueError, match="Variáveis proibidas"):
        evaluate_feature_sets(_data(), ["INDE_atual", "INDE_futuro"])
