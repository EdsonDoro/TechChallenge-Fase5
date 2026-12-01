"""Avalia o baseline de persistência do INDE por transição temporal.

Executar após scripts/prepare_data.py. O baseline não ajusta parâmetros:
usa o INDE do ano de referência como estimativa do INDE do ano seguinte.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import persistence_baseline_report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default="data/processed/student_year_transitions.csv",
        help="CSV local gerado por scripts/prepare_data.py",
    )
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(
            f"Base não encontrada: {source}. Execute primeiro scripts/prepare_data.py."
        )

    transitions = pd.read_csv(source)
    report = persistence_baseline_report(transitions)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "persistence_baseline.csv"
    report.to_csv(output, index=False)

    print("\n=== Baseline de persistência: INDE futuro estimado pelo INDE atual ===")
    print(report.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nRelatório salvo em: {output}")
    print(
        "\nNOTA: 2024→2025 é o teste temporal final. O baseline é uma referência "
        "sem treinamento; não use esse período para selecionar features ou ajustar modelos."
    )


if __name__ == "__main__":
    main()
