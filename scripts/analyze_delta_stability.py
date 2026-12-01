"""Compara a distribuição da variação do INDE entre períodos."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.delta_stability import summarize_delta_shift

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUTPUT = ROOT / "data" / "processed" / "delta_stability_by_period_phase.csv"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    data = pd.read_csv(DATA)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\\n- " + "\\n- ".join(issues))
    result = summarize_delta_shift(data)
    result.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(result.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\\nSalvo em: {OUTPUT}")
    print("O período 2024→2025 permaneceu reservado e não foi analisado.")


if __name__ == "__main__":
    main()
