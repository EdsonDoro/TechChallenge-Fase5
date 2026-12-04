"""Executa diagnóstico e gera a base longitudinal padronizada."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import (build_transition_dataset, dataset_integrity_report,
                      load_sheets, quality_report, validate_transition_dataset)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", default="data/raw/BASE DE DADOS PEDE - DATATHON.xlsx")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    output = ROOT / args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    sheets = load_sheets(ROOT / args.workbook, years=[2022, 2023, 2024])

    quality_report(sheets).to_csv(output / "quality_report.csv", index=False)
    integrity = dataset_integrity_report(sheets)
    integrity.to_csv(output / "integrity_report.csv", index=False)

    transitions = build_transition_dataset(sheets)
    issues = validate_transition_dataset(transitions)
    transitions.to_csv(output / "student_year_transitions.csv", index=False)

    print("\n=== Integridade por ano ===")
    print(integrity.to_string(index=False))
    print(f"\nBase longitudinal: {len(transitions)} transições")
    print(transitions.groupby(["ano_referencia", "ano_alvo"]).size().to_string())
    if issues:
        print("\nQUALITY GATE: REPROVADO")
        for issue in issues:
            print(f"- {issue}")
        raise SystemExit(1)
    print("\nQUALITY GATE: APROVADO — validações estruturais básicas concluídas.")


if __name__ == "__main__":
    main()
