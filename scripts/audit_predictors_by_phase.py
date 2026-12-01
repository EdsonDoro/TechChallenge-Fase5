"""Gera auditoria agregada de preditores por fase, sem acessar o holdout."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.feature_phase_audit import audit_predictors_by_phase

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUTPUT = ROOT / "data" / "processed" / "predictor_coverage_by_phase.csv"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    df = pd.read_csv(DATA)
    report = audit_predictors_by_phase(df)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print("=== Cobertura e distribuição dos preditores por fase ===")
    print(report.to_string(index=False))
    print(f"\nRelatório salvo em: {OUTPUT}")
    print("Análise separada por período; rótulos originais preservados.")
    print("2024→2025 não foi incluído.")


if __name__ == "__main__":
    main()
