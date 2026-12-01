"""Gera matriz agregada de cobertura e disponibilidade por fase."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.methodology_matrix import build_methodology_matrix

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUTPUT = ROOT / "data" / "processed" / "methodology_matrix_by_phase.csv"


def main() -> None:
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    data = pd.read_csv(DATA)
    issues = validate_transition_dataset(data)
    if issues:
        raise ValueError("Base inválida: " + "; ".join(issues))

    result = build_methodology_matrix(data)
    result.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(result.to_string(index=False))
    print(f"\nMatriz salva em: {OUTPUT}")
    print("A matriz é descritiva; não confirma equivalência entre fases nem a semântica do INDE.")
    print("2024→2025 permaneceu reservado e não foi analisado.")
    print("Nenhum RA ou nome é exportado.")


if __name__ == "__main__":
    main()
