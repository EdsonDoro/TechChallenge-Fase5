"""Gera auditoria de ausências e valores extremos."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.data import validate_transition_dataset
from src.missingness_outliers import analyze_missingness_and_outliers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/student_year_transitions.csv")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--iqr-factor", type=float, default=1.5)
    args = parser.parse_args()

    source = ROOT / args.input
    if not source.exists():
        raise FileNotFoundError(f"Base não encontrada: {source}. Execute scripts/prepare_data.py.")
    data = pd.read_csv(source)
    issues = validate_transition_dataset(data)
    if issues:
        raise SystemExit("QUALITY GATE REPROVADO:\\n- " + "\\n- ".join(issues))

    missing, limits, occurrences = analyze_missingness_and_outliers(data, args.iqr_factor)
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "missingness": output_dir / "missingness_audit.csv",
        "limits": output_dir / "outlier_iqr_limits.csv",
        "occurrences": output_dir / "outlier_occurrences.csv",
    }
    for key, frame in (("missingness", missing), ("limits", limits), ("occurrences", occurrences)):
        frame.to_csv(outputs[key], index=False)

    for title, frame in (("AUSÊNCIAS POR PERÍODO E FASE", missing),
                         ("LIMITES IQR CALCULADOS NO TREINO", limits),
                         ("OCORRÊNCIAS DE EXTREMOS", occurrences)):
        print(f"=== {title} ===")
        print(frame.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\\nArquivos gerados:")
    for path in outputs.values():
        print(path)
    print("\\nDiagnóstico sem imputação, remoção ou winsorização; teste 2024→2025 isolado.")


if __name__ == "__main__":
    main()
