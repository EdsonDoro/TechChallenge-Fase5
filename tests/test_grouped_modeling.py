import pandas as pd
import pytest

from src.grouped_modeling import evaluate_group_split


def _data():
    rows = []
    # 40 estudantes comuns, mais 5 exclusivos do treino e 3 exclusivos da validação.
    for start, end, ids, offset in [
        (2022, 2023, [f"S{i}" for i in range(40)] + [f"T{i}" for i in range(5)], .2),
        (2023, 2024, [f"S{i}" for i in range(40)] + [f"V{i}" for i in range(3)], .3),
        (2024, 2025, ["HOLDOUT"], 9.0),
    ]:
        for i, ra in enumerate(ids):
            current = 4.0 + (i % 20) * .15
            rows.append({
                "RA": ra, "ano_referencia": start, "ano_alvo": end,
                "INDE_atual": current, "INDE_futuro": current + offset + (i % 3) * .02,
                "IAA": 5.0 + (i % 10) * .1, "IAN": 6.0 + (i % 8) * .1,
                "idade": 10 + (i % 5), "ano_ingresso": 2018 + (i % 4),
                "IDA": 4.5 + (i % 7) * .1, "matematica": 5.0 + (i % 6) * .1,
                "fase": "Fase 1" if i % 2 else "Fase 2",
            })
    return pd.DataFrame(rows)


def test_group_split_has_disjoint_students_and_reports_four_methods():
    result = evaluate_group_split(_data())
    assert result.experimento.tolist() == [
        "baseline_persistencia", "random_forest_completo",
        "random_forest_restrito", "ridge_restrito",
    ]
    assert result.grupos_treino.nunique() == 1
    assert result.grupos_validacao.nunique() == 1
    assert result.grupos_compartilhados.iloc[0] == 40
    assert result.n_validacao.iloc[0] > 0
    assert result.n_treino.iloc[0] > result.n_validacao.iloc[0]


def test_holdout_values_do_not_change_group_split_results():
    data = _data()
    original = evaluate_group_split(data)
    changed = data.copy()
    mask = changed.ano_referencia.eq(2024) & changed.ano_alvo.eq(2025)
    changed.loc[mask, ["RA", "INDE_atual", "INDE_futuro", "IAA"]] = [
        "CHANGED", -999999, 999999, -999999
    ]
    pd.testing.assert_frame_equal(original, evaluate_group_split(changed))


def test_group_split_rejects_missing_or_duplicate_ra_in_training_cohort():
    data = _data()
    data.loc[data.ano_referencia.eq(2022), "RA"] = pd.NA
    with pytest.raises(ValueError, match="RA ausente"):
        evaluate_group_split(data)

    data = _data()
    data.loc[len(data)] = data.iloc[0]
    with pytest.raises(ValueError, match="RA duplicado"):
        evaluate_group_split(data)


def test_invalid_validation_size_is_rejected():
    with pytest.raises(ValueError, match="validation_size"):
        evaluate_group_split(_data(), validation_size=1.0)


def test_ra_is_never_a_predictor():
    result = evaluate_group_split(_data())
    assert all("RA" not in variables for variables in result.variaveis)
