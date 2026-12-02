import pandas as pd
import pytest

from src.student_overlap_audit import audit_student_overlap


def _data():
    rows = []
    for year_from, year_to, ids in [
        (2022, 2023, ["A", "B", "C", "D"]),
        (2023, 2024, ["B", "C", "E"]),
        # Holdout sintético: não deve influenciar a auditoria.
        (2024, 2025, ["Z"]),
    ]:
        for i, ra in enumerate(ids):
            rows.append({
                "RA": ra,
                "ano_referencia": year_from,
                "ano_alvo": year_to,
                "INDE_atual": 5.0 + i if ra != "E" else 6.0,
                "INDE_futuro": 5.5 + i,
            })
    return pd.DataFrame(rows)


def test_audit_reports_overlap_without_exposing_student_identifiers():
    result = audit_student_overlap(_data())
    row = result.iloc[0]
    assert row["estudantes_treino_unicos"] == 4
    assert row["estudantes_validacao_unicos"] == 3
    assert row["estudantes_presentes_em_ambos"] == 2
    assert row["sobreposicao_pct_treino"] == 50.0
    assert row["sobreposicao_pct_validacao"] == pytest.approx(200 / 3)
    assert row["estudantes_unicos_uniao"] == 5
    assert not bool(row["validacao_completamente_independente"])
    assert "RA" not in result.columns
    assert not any(value in str(result.to_dict()) for value in ["A", "B", "C", "D", "E", "Z"])


def test_holdout_changes_do_not_change_overlap_audit():
    data = _data()
    original = audit_student_overlap(data)
    changed = data.copy()
    mask = changed["ano_referencia"].eq(2024)
    changed.loc[mask, "RA"] = "OTHER"
    changed.loc[mask, "INDE_atual"] = -999999
    changed.loc[mask, "INDE_futuro"] = 999999
    pd.testing.assert_frame_equal(original, audit_student_overlap(changed))


def test_missing_or_duplicate_ra_blocks_ambiguous_cohort():
    data = _data()
    data.loc[data["ano_referencia"].eq(2022), "RA"] = pd.NA
    with pytest.raises(ValueError, match="RA ausente"):
        audit_student_overlap(data)

    data = _data()
    data.loc[len(data)] = data.iloc[0]
    with pytest.raises(ValueError, match="RA duplicado"):
        audit_student_overlap(data)


def test_missing_required_column_fails_clearly():
    with pytest.raises(ValueError, match="Colunas necessárias ausentes"):
        audit_student_overlap(_data().drop(columns=["RA"]))
