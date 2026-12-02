"""Executa auditoria agregada de sobreposição entre treino e validação."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.data import build_transition_dataset
from src.student_overlap_audit import audit_student_overlap

WORKBOOK = ROOT / "data" / "raw" / "BASE DE DADOS PEDE - DATATHON.xlsx"
OUTPUT = ROOT / "data" / "processed" / "student_overlap_audit.csv"


def main() -> None:
    if not WORKBOOK.exists():
        raise FileNotFoundError(f"Planilha original não encontrada: {WORKBOOK}")

    # Carrega somente as abas necessárias ao desenvolvimento; 2025 não é aberto.
    sheets = {
        year: pd.read_excel(WORKBOOK, sheet_name=f"PEDE{year}")
        for year in (2022, 2023, 2024)
    }
    transitions = build_transition_dataset(sheets)
    report = audit_student_overlap(transitions)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print("=== Sobreposição de estudantes: treino × validação ===")
    print(report.to_string(index=False))
    print(f"\nRelatório salvo em: {OUTPUT}")
    print("Nenhum RA ou nome foi exportado.")
    print("A aba PEDE2025 não foi carregada nem analisada.")


if __name__ == "__main__":
    main()
