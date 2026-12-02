"""Executa avaliação complementar com grupos de estudantes disjuntos."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.grouped_modeling import evaluate_group_split


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/student_year_transitions.csv")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--validation-size", type=float, default=0.20)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(
            f"Base não encontrada: {source}. Execute scripts/prepare_data.py."
        )

    data = pd.read_csv(source)

    # Isola os períodos de desenvolvimento antes de qualquer validação.
    development_mask = (
        (data["ano_referencia"].eq(2022) & data["ano_alvo"].eq(2023))
        | (data["ano_referencia"].eq(2023) & data["ano_alvo"].eq(2024))
    )
    development = data.loc[development_mask].copy()

    issues = validate_transition_dataset(development)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))

    results = evaluate_group_split(
        development,
        validation_size=args.validation_size,
        random_state=args.seed,
    )

    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "group_split_model_metrics.csv"
    results.to_csv(output, index=False)

    print("=== Avaliação por grupos de estudantes ===")
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nMétricas salvas em: {output}")
    print(
        "\nRA foi usado apenas para separar grupos e não entrou nos preditores. "
        "A validação temporal principal permanece complementar; "
        "2024→2025 não foi utilizado."
    )


if __name__ == "__main__":
    main()
