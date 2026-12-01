"""Audita os rótulos de fase nos períodos de desenvolvimento."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.phase_audit import audit_phase_labels

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUTPUT = ROOT / "data" / "processed" / "phase_labels_by_period.csv"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    data = pd.read_csv(DATA)
    issues = validate_transition_dataset(data)
    if issues:
        raise ValueError("Base inválida: " + "; ".join(issues))

    result = audit_phase_labels(data)
    result.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(result.to_string(index=False, float_format=lambda value: f"{value:.2f}"))
    print(f"\nRelatório salvo em: {OUTPUT}")
    print("Rótulos foram preservados; nenhuma equivalência entre fases foi presumida.")
    print("2024→2025 permaneceu reservado e não foi analisado.")


if __name__ == "__main__":
    main()
