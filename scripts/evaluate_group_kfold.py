"""Executa validação cruzada agrupada por estudante."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.grouped_kfold_modeling import evaluate_group_kfold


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
        (data["ano_referencia"].eq(2022) & data["ano_alvo"].eq(2023))
        | (data["ano_referencia"].eq(2023) & data["ano_alvo"].eq(2024))
    )
    development = data.loc[development_mask].copy()

    issues = validate_transition_dataset(development)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))

    results = evaluate_group_kfold(development, n_splits=args.n_splits)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "group_kfold_model_metrics.csv"
    results.to_csv(output, index=False)

    print("=== Validação cruzada agrupada por estudante ===")
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nMétricas salvas em: {output}")
    print(
        "\nCada estudante compartilhado foi validado uma única vez. "
        "RA foi usado somente para formar grupos, nunca como preditor ou saída. "
        "A validação usa somente 2022→2023 e 2023→2024; "
        "2024→2025 permaneceu excluído."
    )


if __name__ == "__main__":
    main()
