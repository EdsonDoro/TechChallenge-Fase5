"""Executa auditoria de candidatos preditores sem acessar o teste final."""
from pathlib import Path
import sys

# Permite executar tanto "python -m scripts.audit_features" quanto
# "python scripts/audit_features.py" a partir de qualquer diretório.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import validate_transition_dataset
from src.feature_audit import audit_feature_candidates

DATA = ROOT / "data" / "processed" / "student_year_transitions.csv"
OUT = ROOT / "data" / "processed"


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Base processada não encontrada: {DATA}")
    df = pd.read_csv(DATA)
    issues = validate_transition_dataset(df)
    if issues:
        raise ValueError("Base inválida: " + "; ".join(issues))
    coverage, correlations, ablation = audit_feature_candidates(df)
    outputs = {
        "feature_coverage.csv": coverage,
        "feature_correlations.csv": correlations,
        "feature_ablation.csv": ablation,
    }
    for filename, frame in outputs.items():
        path = OUT / filename
        frame.to_csv(path, index=False, encoding="utf-8-sig")
        print(f"\n=== {filename} ===")
        print(frame.to_string(index=False))
        print(f"\nSalvo em: {path}")


if __name__ == "__main__":
    main()
