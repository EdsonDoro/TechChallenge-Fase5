"""Decomposição da variação anual do IPS: composição versus variação intrafase.

Usa somente PEDE2022, PEDE2023 e PEDE2024. Não carrega PEDE2025,
não altera valores e não exporta identificadores individuais.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

YEARS = {2022: "PEDE2022", 2023: "PEDE2023", 2024: "PEDE2024"}


def numeric(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    return pd.to_numeric(
        series.astype("string").str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )


def phase_group(value: object) -> str:
    if pd.isna(value) or not str(value).strip():
        return "FASE_NAO_INFORMADA"
    raw = re.sub(r"\s+", "", str(value).strip().upper())
    if raw in {"ALFA", "ALPHA"}:
        return "ALFA"
    match = re.fullmatch(r"(?:FASE)?(\d+)[A-Z]?", raw)
    return f"FASE {int(match.group(1))}" if match else raw


def load_data(workbook: Path) -> dict[int, pd.DataFrame]:
    result = {}
    for year, sheet in YEARS.items():
        raw = pd.read_excel(workbook, sheet_name=sheet)
        lookup = {str(c).strip().casefold(): c for c in raw.columns}
        required = {"ips", "fase", "ra"}
        missing = required - set(lookup)
        if missing:
            raise ValueError(f"{sheet}: colunas ausentes: {sorted(missing)}")
        ra = raw[lookup["ra"]].astype("string").str.strip().replace("", pd.NA)
        if ra.isna().any() or ra.duplicated().any():
            raise ValueError(f"{sheet}: RA ausente ou duplicado; pareamento bloqueado.")
        phase = raw[lookup["fase"]].astype("string").str.strip().replace("", pd.NA)
        result[year] = pd.DataFrame({
            "_ra": ra,
            "ano": year,
            "fase_original": phase,
            "fase_sintatica": phase.map(phase_group),
            "IPS": numeric(raw[lookup["ips"]]),
        })
    return result


def annual_phase_stats(data: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for year, frame in data.items():
        total = len(frame)
        for phase, group in frame.groupby("fase_sintatica", dropna=False, sort=True):
            values = group.IPS.dropna()
            rows.append({
                "ano": year, "fase_sintatica": phase,
                "n_registros": len(group), "n_ips": len(values),
                "composicao_pct": len(group) / total * 100 if total else np.nan,
                "cobertura_ips_pct": values.size / len(group) * 100 if len(group) else np.nan,
                "ips_medio": values.mean() if len(values) else np.nan,
                "ips_mediano": values.median() if len(values) else np.nan,
                "ips_desvio_padrao": values.std() if len(values) > 1 else np.nan,
            })
    return pd.DataFrame(rows)


def decompose(left: pd.DataFrame, right: pd.DataFrame, from_year: int, to_year: int):
    """Kitagawa simétrica sobre fases comuns; pesos são participação entre IPS observados."""
    a = left.dropna(subset=["IPS"]).groupby("fase_sintatica").IPS.agg(["mean", "size"])
    b = right.dropna(subset=["IPS"]).groupby("fase_sintatica").IPS.agg(["mean", "size"])
    common = a.index.intersection(b.index).sort_values()
    if len(common) == 0:
        raise ValueError(f"Sem fases comuns entre {from_year} e {to_year}.")
    a, b = a.loc[common], b.loc[common]
    wa, wb = a["size"] / a["size"].sum(), b["size"] / b["size"].sum()
    ma, mb = a["mean"], b["mean"]
    composition = ((wb - wa) * (ma + mb) / 2).sum()
    within = ((mb - ma) * (wa + wb) / 2).sum()
    rows = []
    for phase in common:
        rows.append({
            "ano_origem": from_year, "ano_destino": to_year,
            "fase_sintatica": phase,
            "n_ips_origem": int(a.loc[phase, "size"]),
            "n_ips_destino": int(b.loc[phase, "size"]),
            "peso_origem_pct": wa.loc[phase] * 100,
            "peso_destino_pct": wb.loc[phase] * 100,
            "media_ips_origem": ma.loc[phase],
            "media_ips_destino": mb.loc[phase],
            "delta_media_fase": mb.loc[phase] - ma.loc[phase],
            "contrib_composicao": (wb.loc[phase] - wa.loc[phase]) * (ma.loc[phase] + mb.loc[phase]) / 2,
            "contrib_dentro_fase": (mb.loc[phase] - ma.loc[phase]) * (wa.loc[phase] + wb.loc[phase]) / 2,
        })
    detail = pd.DataFrame(rows)
    summary = {
        "ano_origem": from_year, "ano_destino": to_year,
        "fases_comuns": len(common),
        "ips_observados_origem_fases_comuns": int(a["size"].sum()),
        "ips_observados_destino_fases_comuns": int(b["size"].sum()),
        "media_ponderada_origem_fases_comuns": float((wa * ma).sum()),
        "media_ponderada_destino_fases_comuns": float((wb * mb).sum()),
        "delta_total_fases_comuns": float(composition + within),
        "componente_composicao": float(composition),
        "componente_dentro_fases": float(within),
        "soma_componentes": float(detail[["contrib_composicao", "contrib_dentro_fase"]].sum().sum()),
    }
    return summary, detail


def paired_within_phase(left: pd.DataFrame, right: pd.DataFrame, from_year: int, to_year: int):
    pair = left[["_ra", "fase_sintatica", "IPS"]].merge(
        right[["_ra", "IPS"]], on="_ra", how="inner",
        suffixes=("_origem", "_destino"), validate="one_to_one",
    )
    pair = pair.dropna(subset=["IPS_origem", "IPS_destino"]).copy()
    pair["delta_ips"] = pair["IPS_destino"] - pair["IPS_origem"]
    rows = []
    for phase, group in pair.groupby("fase_sintatica", sort=True):
        d = group.delta_ips
        rows.append({
            "ano_origem": from_year, "ano_destino": to_year,
            "fase_origem_sintatica": phase, "n_pares": len(group),
            "ips_medio_origem": group.IPS_origem.mean(),
            "ips_medio_destino": group.IPS_destino.mean(),
            "delta_medio_pareado": d.mean(), "delta_mediano_pareado": d.median(),
            "pct_aumentou": d.gt(0).mean() * 100,
            "pct_reduziu": d.lt(0).mean() * 100,
            "pct_sem_mudanca": d.eq(0).mean() * 100,
        })
    return pd.DataFrame(rows), len(pair)


def markdown_table(frame: pd.DataFrame, digits: int = 4) -> str:
    view = frame.copy()
    for col in view.select_dtypes(include="number"):
        view[col] = view[col].round(digits)
    headers = [str(c) for c in view.columns]
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join("---" for _ in headers) + " |"]
    for row in view.itertuples(index=False, name=None):
        values = [str(v).replace("|", "\\|").replace("\n", " ") for v in row]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", default="data/raw/BASE DE DADOS PEDE - DATATHON.xlsx")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--report", default="reports/ips_decomposition.md")
    args = parser.parse_args()

    frames = load_data(Path(args.workbook))
    out = Path(args.output_dir)
    report_path = Path(args.report)
    out.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    stats = annual_phase_stats(frames)
    summaries, details, paired_tables = [], [], []
    pair_counts = []
    years = sorted(frames)
    for y0, y1 in zip(years[:-1], years[1:]):
        summary, detail = decompose(frames[y0], frames[y1], y0, y1)
        summaries.append(summary)
        details.append(detail)
        paired, n_pair = paired_within_phase(frames[y0], frames[y1], y0, y1)
        paired_tables.append(paired)
        pair_counts.append({"ano_origem": y0, "ano_destino": y1, "n_pares_ips_completos": n_pair})

    summary_df = pd.DataFrame(summaries)
    detail_df = pd.concat(details, ignore_index=True)
    paired_df = pd.concat(paired_tables, ignore_index=True)
    pair_count_df = pd.DataFrame(pair_counts)

    # Valores mais frequentes; denominador explicitamente limitado aos IPS observados.
    freq = []
    for year, frame in frames.items():
        s = frame.IPS.dropna()
        counts = s.value_counts().head(20)
        for value, n in counts.items():
            freq.append({"ano": year, "valor_ips": value, "n": int(n),
                         "pct_ips_preenchido": n / len(s) * 100,
                         "n_ips_preenchido_ano": len(s)})
    freq_df = pd.DataFrame(freq)

    stats.to_csv(out / "ips_decomposition_phase_stats.csv", index=False)
    summary_df.to_csv(out / "ips_decomposition_summary.csv", index=False)
    detail_df.to_csv(out / "ips_decomposition_detail.csv", index=False)
    paired_df.to_csv(out / "ips_decomposition_paired.csv", index=False)
    pair_count_df.to_csv(out / "ips_decomposition_pair_counts.csv", index=False)
    freq_df.to_csv(out / "ips_decomposition_frequencies.csv", index=False)

    report = f"""# Decomposição da variação do IPS

## Escopo
- Leitura exclusiva das abas PEDE2022, PEDE2023 e PEDE2024.
- PEDE2025 não foi carregada.
- RA é usado somente em memória para pareamento e nunca aparece nos arquivos exportados.
- Nenhum valor foi imputado, corrigido, normalizado ou removido por ser extremo.
- Fases são agrupadas sintaticamente (por exemplo, 1A/1B em FASE 1); isso não estabelece equivalência curricular.

## 1. Estatísticas por ano e fase
Composição usa todos os registros da fase; média e cobertura do IPS usam somente IPS preenchido.
{markdown_table(stats)}

## 2. Decomposição agregada: composição versus variação dentro das fases
A decomposição de Kitagawa simétrica é calculada sobre as fases sintáticas presentes nos dois anos e usa, como pesos, a participação de cada fase entre os registros com IPS observado. O componente de composição mede a parcela associada à mudança desses pesos; o componente dentro das fases mede a parcela associada à mudança das médias de IPS em cada fase. A soma dos dois componentes reproduz a diferença entre as médias ponderadas restritas às fases comuns. Fases não comuns ficam fora desta decomposição e são reportadas implicitamente pelo número de fases comuns.
{markdown_table(summary_df)}

## 3. Contribuições por fase
Valores positivos elevam a média agregada do ano destino em relação à origem; valores negativos reduzem. São contribuições descritivas, não efeitos causais.
{markdown_table(detail_df)}

## 4. Pareamento dos mesmos estudantes por fase de origem
O pareamento exige RA único e IPS preenchido nos dois anos. A fase usada para estratificar é a fase sintática do ano de origem. O pareamento é uma análise complementar: não deve ser confundido com a decomposição agregada, pois a amostra pareada é um subconjunto.
{markdown_table(pair_count_df)}

{markdown_table(paired_df)}

## 5. Valores de IPS mais frequentes
O percentual tem como denominador somente os IPS preenchidos no respectivo ano, não o total de registros.
{markdown_table(freq_df)}

## 6. Limitações e interpretação
A decomposição quantifica contabilmente a mudança entre médias observadas, mas não identifica por que a distribuição ou os valores mudaram. Alterações podem decorrer de composição, cálculo, instrumento, codificação, coleta ou consolidação; estes resultados não distinguem tais causas. A análise pareada reduz a influência da troca de indivíduos, mas continua sujeita a mudanças de fase, cobertura e regras de mensuração.

Não concluir mudança de fórmula ou escala sem documentação. Não tratar zero como ausência. Não equiparar fases por código além do agrupamento sintático explicitado. Não usar este diagnóstico para corrigir IPS ou alterar os preditores/modelo sem validação adicional.
"""
    report_path.write_text(report, encoding="utf-8")
    print(f"Registros analisados: {sum(len(x) for x in frames.values())}")
    print(f"IPS preenchidos: {sum(x.IPS.notna().sum() for x in frames.values())}")
    print(f"Relatório: {report_path}")


if __name__ == "__main__":
    main()
