"""Executa avaliação longitudinal sem carregar a aba PEDE2025."""
from __future__ import annotations

import argparse
from pathlib import Path

from src.data import (
    build_transition_dataset,
    load_sheets,
    validate_transition_dataset,
    longitudinal_phase_diagnostics,
    raw_phase_code_diagnostics,
    paired_inde_diagnostics,
    indicator_coverage_diagnostics,
)
from src.modeling import train_and_evaluate, evaluate_feature_sets, evaluate_phase_errors, evaluate_error_by_inde_band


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
        raise SystemExit("Quality gate bloqueou a execução:\\n- " + "\\n- ".join(issues))

    metrics = train_and_evaluate(transitions)
    restricted = evaluate_feature_sets(transitions)
    phase_metrics, error_distribution = evaluate_phase_errors(transitions)
    error_by_inde_band = evaluate_error_by_inde_band(transitions)
    phase_transitions, inde_distributions = longitudinal_phase_diagnostics(transitions)
    raw_phase_codes = raw_phase_code_diagnostics(transitions)
    paired_inde = paired_inde_diagnostics(transitions)
    indicator_coverage = indicator_coverage_diagnostics(transitions)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    # Somente resultados agregados são exportados; nenhum registro individual.
    metrics.to_csv(output / "metricas_modelos.csv", index=False)
    restricted.to_csv(output / "experimentos_restritos.csv", index=False)
    phase_metrics.to_csv(output / "metricas_por_fase.csv", index=False)
    error_distribution.to_csv(output / "distribuicao_erros.csv", index=False)
    error_by_inde_band.to_csv(output / "erros_por_faixa_inde.csv", index=False)
    phase_transitions.to_csv(output / "transicoes_fase.csv", index=False)
    inde_distributions.to_csv(output / "distribuicao_inde_por_fase.csv", index=False)
    raw_phase_codes.to_csv(output / "auditoria_codigos_fase.csv", index=False)
    paired_inde.to_csv(output / "inde_pareado_por_fase.csv", index=False)
    indicator_coverage.to_csv(output / "cobertura_indicadores_por_ano_fase.csv", index=False)

    print("\\nMétricas — validação 2023→2024")
    print(metrics.to_string(index=False))
    print("\\nExperimentos restritos")
    print(restricted.to_string(index=False))
    print("\\nMétricas por fase de origem")
    print(phase_metrics.to_string(index=False))
    print("\\nErros por faixa de INDE inicial (validação 2023→2024)")
    print(error_by_inde_band.to_string(index=False))
    print("\\nDistribuição agregada dos erros")
    print(error_distribution.to_string(index=False))
    print("\\nTransições entre fases")
    print(phase_transitions.to_string(index=False))
    print("\\nINDE pareado — mesmos registros com valores inicial e final")
    print(paired_inde.to_string(index=False))
    print("\\nCobertura de indicadores por ano e fase de origem")
    print(indicator_coverage.to_string(index=False))
    print("\\nAuditoria dos códigos brutos de fase")
    print(raw_phase_codes.to_string(index=False))
    print("\\nDistribuição do INDE por fase canônica (origem/destino)")
    print(inde_distributions.to_string(index=False))
    print(f"\\nRelatórios agregados gravados em: {output.resolve()}")
    print("A aba PEDE2025 não foi carregada.")


if __name__ == "__main__":
    main()
