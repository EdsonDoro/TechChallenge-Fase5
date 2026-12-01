"""Gera importância por permutação e diagnóstico de erro por fase."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.diagnostics import analyze_validation_errors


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

    importance, by_phase = analyze_validation_errors(data)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    importance_path = output_dir / "feature_importance_validation.csv"
    phase_path = output_dir / "errors_by_phase_validation.csv"
    importance.to_csv(importance_path, index=False)
    by_phase.to_csv(phase_path, index=False)

    print("=== Importância por permutação (validação 2023→2024) ===")
    print(importance.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\n=== Erros por fase (validação 2023→2024) ===")
    print(by_phase.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nArquivos: {importance_path} | {phase_path}")
    print("Diagnóstico exploratório: não usar para inferir causalidade nem consultar 2024→2025.")


if __name__ == "__main__":
    main()
