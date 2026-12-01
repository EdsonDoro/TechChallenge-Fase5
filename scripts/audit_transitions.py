"""Audita pareamento e cobertura de INDE sem abrir o holdout 2025."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.transition_audit import audit_transitions

WORKBOOK = ROOT / "data" / "raw" / "BASE DE DADOS PEDE - DATATHON.xlsx"
OUTPUT = ROOT / "data" / "processed" / "transition_integrity_audit.csv"


def main() -> None:
    if not WORKBOOK.exists():
        raise FileNotFoundError(f"Planilha original não encontrada: {WORKBOOK}")
    # Não carregar PEDE2025: o holdout fica fora desta auditoria.
    sheets = {
        year: pd.read_excel(WORKBOOK, sheet_name=f"PEDE{year}")
        for year in (2022, 2023, 2024)
    }
    report = audit_transitions(sheets)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print("=== Auditoria agregada das transições ===")
    print(report.to_string(index=False))
    print(f"\nRelatório salvo em: {OUTPUT}")
    print("Nenhum RA ou nome foi exportado.")
    print("Somente 2022→2023 e 2023→2024 foram analisados.")


if __name__ == "__main__":
    main()
