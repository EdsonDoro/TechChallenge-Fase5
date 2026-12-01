"""Matriz conservadora de elegibilidade dos preditores por período e fase."""
from __future__ import annotations

import pandas as pd

DEVELOPMENT_PERIODS = ((2022, 2023), (2023, 2024))
SMALL_PHASE_N = 15


def build_predictor_eligibility(phase_report: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna resumo por variável e detalhe por variável/período/fase.

    A classificação é descritiva: não aprova validade conceitual nem decide
    imputação. Fases são mantidas dentro de seus períodos originais.
    """
    required = {
        "ano_referencia", "ano_alvo", "rotulo_fase_original", "variavel",
        "n_fase", "n_preenchidos", "n_ausentes", "cobertura_pct",
    }
    missing = sorted(required - set(phase_report.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")
    data = phase_report.copy()
    data = data[
        data.apply(
            lambda r: (int(r["ano_referencia"]), int(r["ano_alvo"])) in DEVELOPMENT_PERIODS,
            axis=1,
        )
    ].copy()
    if data.empty:
        raise ValueError("Nenhum dado dos períodos de desenvolvimento disponível.")

    data["status_fase"] = data["cobertura_pct"].map(
        lambda x: "COMPLETA" if x == 100 else ("NULA" if x == 0 else "PARCIAL")
    )
    data["amostra_fase"] = data["n_fase"].map(
        lambda n: "PEQUENA" if n < SMALL_PHASE_N else "ADEQUADA"
    )
    data["observacao"] = data.apply(
        lambda r: "Interpretar com cautela: grupo com menos de 15 registros"
        if r["n_fase"] < SMALL_PHASE_N else "",
        axis=1,
    )

    detail_columns = [
        "ano_referencia", "ano_alvo", "rotulo_fase_original", "variavel",
        "n_fase", "n_preenchidos", "n_ausentes", "cobertura_pct",
        "status_fase", "amostra_fase", "observacao",
    ]
    detail = data[detail_columns].sort_values(
        ["ano_referencia", "ano_alvo", "variavel", "rotulo_fase_original"],
        ignore_index=True,
    )

    summary_rows = []
    for variable, group in detail.groupby("variavel", sort=True):
        period_stats = {}
        for start, end in DEVELOPMENT_PERIODS:
            p = group[group.ano_referencia.eq(start) & group.ano_alvo.eq(end)]
            total = int(p.n_fase.sum())
            filled = int(p.n_preenchidos.sum())
            missing_n = int(p.n_ausentes.sum())
            period_stats[(start, end)] = {
                "n_registros": total,
                "n_preenchidos": filled,
                "n_ausentes": missing_n,
                "cobertura_pct": (filled / total * 100) if total else float("nan"),
                "fases_com_cobertura_nula": int(p.status_fase.eq("NULA").sum()),
                "fases_com_cobertura_parcial": int(p.status_fase.eq("PARCIAL").sum()),
                "menor_cobertura_fase_pct": float(p.cobertura_pct.min()) if not p.empty else float("nan"),
            }
        first, second = (period_stats[x] for x in DEVELOPMENT_PERIODS)
        if not first["n_registros"] or not second["n_registros"]:
            status = "INVESTIGAR"
            reason = "Período de desenvolvimento sem registros para a variável"
        elif first["n_preenchidos"] == 0 or second["n_preenchidos"] == 0:
            status = "INDISPONIVEL_NO_PERIODO"
            reason = "Cobertura nula em pelo menos um período"
        elif all(
            period_stats[x]["n_ausentes"] == 0
            and period_stats[x]["fases_com_cobertura_parcial"] == 0
            and period_stats[x]["fases_com_cobertura_nula"] == 0
            for x in DEVELOPMENT_PERIODS
        ):
            status = "DISPONIVEL_GERAL"
            reason = "Cobertura completa em todos os grupos dos dois períodos"
        else:
            status = "DISPONIVEL_COM_RESTRICOES"
            reason = "Há ausência total ou parcial em pelo menos um grupo"
        row = {"variavel": variable, "status_elegibilidade": status, "criterio": reason}
        for (start, end), stats in period_stats.items():
            prefix = f"{start}_{end}"
            row.update({f"{prefix}_{key}": value for key, value in stats.items()})
        summary_rows.append(row)

    return pd.DataFrame(summary_rows), detail
