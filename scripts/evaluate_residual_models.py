"""Avalia modelos de previsão da variação do INDE sem usar o teste final."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.residual_modeling import evaluate_residual_models

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUTPUT = ROOT / "data" / "processed" / "residual_model_metrics.csv"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    data = pd.read_csv(DATA)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\n- " + "\n- ".join(issues))
    results = evaluate_residual_models(data)
    results.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print("=== Previsão da variação do INDE ===")
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"\nMétricas salvas em: {OUTPUT}")
    print("\nO período 2024→2025 permaneceu reservado e não foi avaliado.")


if __name__ == "__main__":
    main()
