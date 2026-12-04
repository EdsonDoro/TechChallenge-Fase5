"""Gera auditoria agregada de zeros, ausências, faixas e distribuições."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.indicator_quality import audit_indicator_quality


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/student_year_transitions.csv")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(f"Base não encontrada: {source}. Execute scripts/prepare_data.py.")
    data = pd.read_csv(source)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\\n- " + "\\n- ".join(issues))

    profiles, anomalies = audit_indicator_quality(data)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    profile_path = output_dir / "indicator_quality_profile.csv"
    anomaly_path = output_dir / "indicator_anomalies.csv"
    profiles.to_csv(profile_path, index=False, encoding="utf-8-sig")
    anomalies.to_csv(anomaly_path, index=False, encoding="utf-8-sig")

    print("=== Perfil agregado por período, fase original e indicador ===")
    print(profiles.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print("\\n=== Zeros e valores fora de [0, 10] ===")
    print(anomalies.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"\\nArquivos gerados:\\n{profile_path}\\n{anomaly_path}")
    print("Auditoria descritiva; valores não foram corrigidos. Holdout 2024→2025 excluído.")


if __name__ == "__main__":
    main()
