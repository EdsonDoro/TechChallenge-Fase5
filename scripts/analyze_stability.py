"""Gera diagnóstico de distribuição e estabilidade entre treino e validação."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.stability import (
    analyze_indicators_by_original_phase,
    analyze_temporal_stability,
)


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
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))

    distributions, shifts, phases = analyze_temporal_stability(data)
    by_phase = analyze_indicators_by_original_phase(data)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "distributions": output_dir / "temporal_distributions.csv",
        "shifts": output_dir / "temporal_feature_shift.csv",
        "phases": output_dir / "temporal_phase_distribution.csv",
        "indicators_by_phase": output_dir / "temporal_indicators_by_original_phase.csv",
    }
    distributions.to_csv(paths["distributions"], index=False)
    shifts.to_csv(paths["shifts"], index=False)
    phases.to_csv(paths["phases"], index=False)
    by_phase.to_csv(paths["indicators_by_phase"], index=False)

    print("=== Distribuições numéricas: treino x validação ===")
    print(distributions.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\n=== Mudança padronizada entre períodos (SMD) ===")
    print(shifts.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\n=== Distribuição das fases ===")
    print(phases.to_string(index=False, float_format=lambda value: f"{value:.2f}"))
    print("\n=== Indicadores por período e fase original ===")
    print(by_phase.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\nArquivos gerados:")
    for path in paths.values():
        print(path)
    print("\nAnálise descritiva; não implica causalidade nem utiliza 2024→2025.")


if __name__ == "__main__":
    main()
