"""Diagnostica onde a correção residual ajuda ou prejudica."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.residual_modeling import diagnose_residual_predictions

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUT = ROOT / "data" / "processed"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    data = pd.read_csv(DATA)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\\n- " + "\\n- ".join(issues))
    overall, by_phase = diagnose_residual_predictions(data)
    outputs = {
        "residual_diagnostic_overall.csv": overall,
        "residual_diagnostic_by_phase.csv": by_phase,
    }
    for filename, frame in outputs.items():
        path = OUT / filename
        frame.to_csv(path, index=False, encoding="utf-8-sig")
        print(f"\\n=== {filename} ===")
        print(frame.to_string(index=False, float_format=lambda value: f"{value:.6f}"))
        print(f"\\nSalvo em: {path}")
    print("\\nSomente treino 2022→2023 e validação 2023→2024 foram utilizados.")


if __name__ == "__main__":
    main()
