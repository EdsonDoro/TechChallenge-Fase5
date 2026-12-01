"""Compara baseline, conjunto completo e conjunto restrito de preditores."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.modeling import RESTRICTED_FEATURES, evaluate_feature_sets, temporal_partitions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/student_year_transitions.csv")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(
            f"Base não encontrada: {source}. Execute scripts/prepare_data.py."
        )
    data = pd.read_csv(source)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))

    train, validation, final_test = temporal_partitions(data)
    print("=== Partições temporais ===")
    print(f"Treino 2022→2023: {len(train)} linhas")
    print(f"Validação 2023→2024: {len(validation)} linhas")
    print(
        f"Teste final 2024→2025: {len(final_test)} linhas "
               "(RESERVADO; não utilizado)"
    )
    print("\n=== Preditores restritos ===")
    print(", ".join(RESTRICTED_FEATURES))

    results = evaluate_feature_sets(data)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "restricted_feature_model_metrics.csv"
    results.to_csv(output, index=False)

    print("\n=== Comparação na validação 2023→2024 ===")
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nMétricas salvas em: {output}")
    print(
        "\nA comparação usa a mesma coorte para todos os métodos. "
        "O holdout 2024→2025 permanece reservado."
    )


if __name__ == "__main__":
    main()
