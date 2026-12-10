"""Treina candidatos e compara com baseline em validação temporal 2023→2024.

O fluxo utiliza exclusivamente treino 2022→2023 e validação 2023→2024. Não exige nem consulta o holdout 2024→2025.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.modeling import development_partitions, train_and_evaluate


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

    train, validation = development_partitions(data)
    print("=== Partições de desenvolvimento ===")
    print(f"Treino 2022→2023: {len(train)} linhas")
    print(f"Validação 2023→2024: {len(validation)} linhas")
    print("Holdout 2024→2025: reservado; não utilizado nem avaliado neste fluxo.")

    results = train_and_evaluate(data)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "model_validation_metrics.csv"
    results.to_csv(output, index=False)

    print("\n=== Comparação na validação 2023→2024 ===")
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nMétricas salvas em: {output}")
    print(
        "\nA seleção de candidato deve considerar MAE/RMSE de validação. "
        "Não execute avaliação nem ajuste no período 2024→2025 nesta etapa."
    )


if __name__ == "__main__":
    main()
