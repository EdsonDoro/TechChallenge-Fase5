"""Executa avaliação longitudinal sem carregar a aba PEDE2025."""
from __future__ import annotations

import argparse
from pathlib import Path

from src.data import build_transition_dataset, load_sheets, validate_transition_dataset
from src.modeling import train_and_evaluate, evaluate_feature_sets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", required=True, help="Caminho local da planilha PEDE.")
    parser.add_argument("--output", default="reports/longitudinal", help="Diretório de relatórios.")
    args = parser.parse_args()

    # Importante: 2025 não é lido nesta etapa.
    sheets = load_sheets(args.workbook, years=[2022, 2023, 2024])
    transitions = build_transition_dataset(sheets)
    issues = validate_transition_dataset(transitions)
    if issues:
        raise SystemExit("Quality gate bloqueou a execução:\n- " + "\n- ".join(issues))

    metrics = train_and_evaluate(transitions)
    restricted = evaluate_feature_sets(transitions)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    transitions.drop(columns=["RA"], errors="ignore").to_csv(
        output / "transicoes_agregaveis.csv", index=False
    )
    metrics.to_csv(output / "metricas_modelos.csv", index=False)
    restricted.to_csv(output / "experimentos_restritos.csv", index=False)

    print("\nMétricas — validação 2023→2024")
    print(metrics.to_string(index=False))
    print("\nExperimentos restritos")
    print(restricted.to_string(index=False))
    print(f"\nRelatórios gravados em: {output.resolve()}")
    print("A aba PEDE2025 não foi carregada.")


if __name__ == "__main__":
    main()
