"""Compara persistência com correções globais da variação histórica do INDE."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.delta_adjustment import (
    evaluate_delta_adjustments,
    evaluate_grouped_delta_adjustments,
)
from src.data import validate_transition_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/student_year_transitions.csv")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--n-splits", type=int, default=5)
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(
            f"Base não encontrada: {source}. Execute scripts/prepare_data.py."
        )
    data = pd.read_csv(source)
    development_mask = (
        (data.ano_referencia.eq(2022) & data.ano_alvo.eq(2023))
        | (data.ano_referencia.eq(2023) & data.ano_alvo.eq(2024))
    )
    development = data.loc[development_mask].copy()
    issues = validate_transition_dataset(development)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))

    temporal = evaluate_delta_adjustments(development)
    grouped = evaluate_grouped_delta_adjustments(
        development, n_splits=args.n_splits
    )
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    temporal_path = output_dir / "delta_adjustment_temporal_metrics.csv"
    grouped_path = output_dir / "delta_adjustment_group_kfold_metrics.csv"
    temporal.to_csv(temporal_path, index=False)
    grouped.to_csv(grouped_path, index=False)

    print("=== Correções históricas: validação temporal ===")
    print(temporal.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\n=== Correções históricas: Group K-Fold por estudante ===")
    print(grouped.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nRelatórios salvos em:\n- {temporal_path}\n- {grouped_path}")
    print(
        "\nSomente 2022→2023 e 2023→2024 foram usados. "
        "A correção é global, sem fase ou atributos individuais. "
        "O holdout 2024→2025 permaneceu excluído."
    )


if __name__ == "__main__":
    main()
