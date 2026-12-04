import pandas as pd

from src.indicator_quality import audit_indicator_quality


def _quality_data():
    rows = []
    for start, end, phase, offset in [
        (2022, 2023, "FASE 1", 0.0),
        (2023, 2024, "FASE 1", 1.0),
        (2024, 2025, "FASE 9", 8.0),
    ]:
        for i in range(4):
            rows.append({
                "RA": f"internal-{start}-{i}",
                "ano_referencia": start,
                "ano_alvo": end,
                "fase": phase,
                "fase_original": phase,
                "IAA": [0.0, 5.0, 10.0, 11.0][i] + offset,
                "IPS": [None, 4.0, 5.0, 6.0][i],
                "INDE_atual": 6.0,
                "INDE_futuro": 7.0,
            })
    return pd.DataFrame(rows)


def test_indicator_audit_counts_zeros_missing_and_out_of_range_without_repair():
    profiles, anomalies = audit_indicator_quality(_quality_data())
    row = anomalies.loc[
        anomalies["periodo"].eq("treino_2022_2023")
        & anomalies["fase_original"].eq("FASE 1")
        & anomalies["indicador"].eq("IAA")
    ].iloc[0]
    assert row["n_zeros"] == 1
    assert row["n_acima_de_10"] == 1
    assert row["n_fora_de_0_a_10"] == 1
    ips = profiles.loc[
        profiles["periodo"].eq("treino_2022_2023")
        & profiles["indicador"].eq("IPS")
    ].iloc[0]
    assert ips["n_ausentes"] == 1
    assert ips["n_preenchidos"] == 3


def test_indicator_audit_excludes_holdout_and_preserves_original_phase():
    profiles, anomalies = audit_indicator_quality(_quality_data())
    assert set(profiles["periodo"]) == {"treino_2022_2023", "validacao_2023_2024"}
    assert set(profiles["fase_original"]) == {"FASE 1"}
    assert "FASE 9" not in set(anomalies["fase_original"])
    assert "RA" not in profiles.columns
    assert "RA" not in anomalies.columns
