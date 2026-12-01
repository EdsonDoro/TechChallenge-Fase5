"""Gera a matriz de elegibilidade sem consultar o holdout 2024→2025."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.feature_phase_audit import audit_predictors_by_phase
from src.predictor_eligibility import build_predictor_eligibility

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
SUMMARY = ROOT / "data" / "processed" / "predictor_eligibility_summary.csv"
DETAIL = ROOT / "data" / "processed" / "predictor_eligibility_by_phase.csv"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    transitions = pd.read_csv(DATA)
    phase_report = audit_predictors_by_phase(transitions)
    summary, detail = build_predictor_eligibility(phase_report)
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(SUMMARY, index=False, encoding="utf-8-sig")
    detail.to_csv(DETAIL, index=False, encoding="utf-8-sig")
    print("=== Matriz de elegibilidade dos preditores ===")
    print(summary.to_string(index=False))
    print(f"\nResumo: {SUMMARY}")
    print(f"Detalhe por fase: {DETAIL}")
    print("\nClassificação descritiva; não representa aprovação metodológica.")
    print("Fases pequenas são sinalizadas, não excluídas.")
    print("2024→2025 não foi incluído.")


if __name__ == "__main__":
    main()
