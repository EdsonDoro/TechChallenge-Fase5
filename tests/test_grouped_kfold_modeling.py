import pandas as pd
import pytest

from src.grouped_kfold_modeling import evaluate_group_kfold


def _data():
    rows = []
    shared = [f"S{i:02d}" for i in range(30)]
    for start, end, ids, offset in [
        (2022, 2023, shared + [f"T{i}" for i in range(4)], .2),
        (2023, 2024, shared + [f"V{i}" for i in range(3)], .3),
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


def test_group_kfold_validates_each_shared_student_once_and_reports_oof():
    result = evaluate_group_kfold(_data(), n_splits=5)
    folds = result[result.tipo_resultado.eq("fold")]
    summary = result[result.tipo_resultado.eq("oof_agregado")]
    assert len(folds) == 5 * 4
    assert len(summary) == 4
    assert summary.n_validacao.eq(30).all()
    assert summary.grupos_validacao.eq(30).all()
    assert folds.grupos_validacao.sum() == 30 * 4
    assert summary.experimento.tolist() == [
        "baseline_persistencia", "random_forest_completo",
        "random_forest_restrito", "ridge_restrito",
    ]


def test_group_kfold_is_invariant_to_holdout_values():
    data = _data()
    original = evaluate_group_kfold(data)
    changed = data.copy()
    mask = changed.ano_referencia.eq(2024) & changed.ano_alvo.eq(2025)
    changed.loc[mask, ["RA", "INDE_atual", "INDE_futuro", "IAA"]] = [
        "CHANGED", -999999, 999999, -999999
    ]
    pd.testing.assert_frame_equal(original, evaluate_group_kfold(changed))


def test_group_kfold_rejects_missing_or_duplicate_ra():
    data = _data()
    data.loc[data.ano_referencia.eq(2022), "RA"] = pd.NA
    with pytest.raises(ValueError, match="RA ausente"):
        evaluate_group_kfold(data)

    data = _data()
    data.loc[len(data)] = data.iloc[0]
    with pytest.raises(ValueError, match="RA duplicado"):
        evaluate_group_kfold(data)


def test_group_kfold_requires_enough_shared_students():
    with pytest.raises(ValueError, match="ao menos 31"):
        evaluate_group_kfold(_data(), n_splits=31)


def test_group_kfold_never_reports_ra_as_feature():
    result = evaluate_group_kfold(_data())
    assert "RA" not in result.columns
