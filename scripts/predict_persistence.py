"""Demonstra inferência de referência pelo baseline de persistência.

Não carrega dados PEDE, não treina modelos e não acessa o holdout.
Entrada: CSV agregado contendo INDE_atual.
Saída: CSV com índice da linha e INDE_futuro_estimado.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def predict_persistence(frame: pd.DataFrame) -> pd.DataFrame:
    """Replica INDE_atual como estimativa do próximo período, sem imputação."""
    if "INDE_atual" not in frame.columns:
        raise ValueError("O arquivo de entrada precisa conter a coluna INDE_atual.")

    current = pd.to_numeric(frame["INDE_atual"], errors="coerce")
    if current.isna().any():
        missing = int(current.isna().sum())
        raise ValueError(
            f"Há {missing} valor(es) ausente(s) ou não numérico(s) em INDE_atual. "
            "A demonstração não imputa nem substitui ausências."
        )

    return pd.DataFrame({
        "linha": range(1, len(frame) + 1),
        "INDE_futuro_estimado": current.astype(float),
        "metodo": "baseline_persistencia",
    })


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Demonstra inferência pelo baseline de persistência."
    )
    parser.add_argument("--input", required=True, help="CSV com a coluna INDE_atual.")
    parser.add_argument("--output", required=True, help="Caminho do CSV de saída.")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    if not input_path.is_file():
        raise FileNotFoundError(f"Arquivo de entrada não encontrado: {input_path}")

    source = pd.read_csv(input_path)
    predictions = predict_persistence(source)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(output_path, index=False)
    print(f"Inferências geradas: {len(predictions)}")
    print(f"Arquivo de saída: {output_path}")
    print("Método: baseline de persistência (não é modelo supervisionado promovido).")


if __name__ == "__main__":
    main()
