"""Audita colunas INDE nas abas de desenvolvimento sem abrir 2025."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.inde_audit import audit_inde_columns, compare_inde_columns

WORKBOOK = ROOT / "data" / "raw" / "BASE DE DADOS PEDE - DATATHON.xlsx"
OUTPUT_DIR = ROOT / "data" / "processed"


def main() -> None:
    if not WORKBOOK.exists():
        raise FileNotFoundError(f"Planilha original não encontrada: {WORKBOOK}")

    # Importante: abrir somente as três abas de desenvolvimento.
    # A aba PEDE2025/holdout não é lida por esta rotina.
    sheets = {
        year: pd.read_excel(WORKBOOK, sheet_name=f"PEDE{year}")
        for year in (2022, 2023, 2024)
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    audit = audit_inde_columns(sheets)
    comparisons = compare_inde_columns(sheets)

    audit_path = OUTPUT_DIR / "inde_columns_audit.csv"
    comparison_path = OUTPUT_DIR / "inde_semantics_comparison.csv"
    audit.to_csv(audit_path, index=False, encoding="utf-8-sig")
    comparisons.to_csv(comparison_path, index=False, encoding="utf-8-sig")

    print("=== Colunas INDE por aba ===")
    print(audit.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print("\n=== Comparações entre colunas INDE da mesma aba ===")
    if comparisons.empty:
        print("Nenhuma aba possui duas ou mais colunas INDE para comparação.")
    else:
        print(comparisons.to_string(index=False, float_format=lambda value: f"{value:.4f}"))

    print(f"\nAuditoria salva em: {audit_path}")
    print(f"Comparações salvas em: {comparison_path}")
    print("A regra de seleção atual é reportada, não alterada.")
    print("A rotina abriu somente as abas PEDE2022, PEDE2023 e PEDE2024.")
    print("Nenhum RA ou nome é exportado.")
    print("2024→2025 permaneceu reservado e não foi analisado.")


if __name__ == "__main__":
    main()
