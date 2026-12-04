"""Auditoria agregada do IPS: somente PEDE2022, PEDE2023 e PEDE2024."""
from __future__ import annotations
import argparse
import re
from pathlib import Path
import numpy as np
import pandas as pd

SHEETS = {2022: "PEDE2022", 2023: "PEDE2023", 2024: "PEDE2024"}


def norm(x):
    return re.sub(r"\s+", " ", str(x).strip()).casefold()


def number(s):
    if pd.api.types.is_numeric_dtype(s):
        return pd.to_numeric(s, errors="coerce")
    return pd.to_numeric(s.astype("string").str.strip().str.replace(",", ".", regex=False), errors="coerce")


def column(df, name):
    found = {norm(c): c for c in df.columns}
    if norm(name) not in found:
        raise ValueError(f"Coluna obrigatória não encontrada: {name}")
    return found[norm(name)]


def phase_group(value):
    if pd.isna(value) or not str(value).strip():
        return "FASE_NAO_INFORMADA"
    raw = re.sub(r"\s+", "", str(value).strip().upper())
    if raw in {"ALFA", "ALPHA"}:
        return "ALFA"
    m = re.fullmatch(r"(?:FASE)?(\d+)[A-Z]?", raw)
    return f"FASE {int(m.group(1))}" if m else raw


def load(path):
    frames = []
    for year, sheet in SHEETS.items():
        df = pd.read_excel(path, sheet_name=sheet)
        part = pd.DataFrame({
            "ano": year,
            "RA": df[column(df, "RA")].astype("string").str.strip().replace("", pd.NA),
            "fase_original": df[column(df, "Fase")].astype("string").str.strip(),
            "IPS": number(df[column(df, "IPS")]),
        })
        if part.RA.isna().any() or part.RA.duplicated().any():
            raise ValueError(f"RA ausente/duplicado em {sheet}; pareamento inseguro.")
        part["fase_sintatica"] = part.fase_original.map(phase_group)
        frames.append(part)
    return pd.concat(frames, ignore_index=True)


def markdown_table(frame):
    """Renderiza tabela Markdown sem depender do pacote opcional tabulate."""
    table = frame.copy()
    headers = [str(col) for col in table.columns]
    rows = [[str(value) for value in row] for row in table.itertuples(index=False, name=None)]
    def clean(value):
        return value.replace("|", "\\\\|").replace("\\n", " ")
    lines = [
        "| " + " | ".join(clean(value) for value in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(clean(value) for value in row) + " |" for row in rows)
    return "\\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workbook", default="data/raw/BASE DE DADOS PEDE - DATATHON.xlsx")
    p.add_argument("--output-dir", default="data/processed")
    p.add_argument("--report", default="reports/ips_investigation.md")
    a = p.parse_args()
    out, report = Path(a.output_dir), Path(a.report)
    out.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    data = load(Path(a.workbook))
    valid = data.dropna(subset=["IPS"]).copy()

    grouped = valid.groupby(["ano", "fase_sintatica"])["IPS"]
    summary = grouped.agg(n="count", media="mean", mediana="median",
        desvio_padrao="std", minimo="min", maximo="max").reset_index()
    q = grouped.quantile([.10, .25, .50, .75, .90]).unstack()
    q.columns = ["p10", "p25", "p50", "p75", "p90"]
    summary = summary.merge(q.reset_index(), on=["ano", "fase_sintatica"])
    summary["intervalo_interquartil"] = summary.p75 - summary.p25

    frequencies = valid.groupby(["ano", "fase_sintatica", "IPS"]).size().rename("n").reset_index()
    frequencies["percentual_no_grupo"] = frequencies.n / frequencies.groupby(
        ["ano", "fase_sintatica"]).n.transform("sum") * 100

    bins = [-np.inf, 2.5, 5, 7.5, 10, np.inf]
    labels = ["<=2.5", "(2.5,5]", "(5,7.5]", "(7.5,10]", ">10"]
    valid["faixa_ips"] = pd.cut(valid.IPS, bins=bins, labels=labels)
    # observed=True evita combinações artificiais de fases/faixas sem registros.
    bands = valid.groupby(["ano", "fase_sintatica", "faixa_ips"], observed=True).size().rename("n").reset_index()
    bands["percentual_no_grupo"] = bands.n / bands.groupby(
        ["ano", "fase_sintatica"], observed=True).n.transform("sum") * 100

    paired_rows = []
    for y0, y1 in ((2022, 2023), (2023, 2024)):
        left = data[data.ano.eq(y0)][["RA", "fase_sintatica", "IPS"]]
        right = data[data.ano.eq(y1)][["RA", "IPS"]].rename(columns={"IPS": "IPS_seguinte"})
        pair = left.merge(right, on="RA", how="inner", validate="one_to_one").dropna(
            subset=["IPS", "IPS_seguinte"]).copy()
        pair["delta"] = pair.IPS_seguinte - pair.IPS
        groups = [("TODAS_AS_FASES", pair)] + list(pair.groupby("fase_sintatica", sort=True))
        for phase, g in groups:
            d = g.delta
            paired_rows.append({
                "ano_origem": y0, "ano_destino": y1, "fase_origem_sintatica": phase,
                "n_pares_ips_completo": len(g), "delta_medio": d.mean(),
                "delta_mediano": d.median(), "desvio_padrao_delta": d.std(),
                "p25_delta": d.quantile(.25), "p75_delta": d.quantile(.75),
                "n_aumentou": int((d > 0).sum()), "n_reduziu": int((d < 0).sum()),
                "n_sem_variacao": int((d == 0).sum()),
                "pct_aumentou": float((d > 0).mean() * 100),
                "pct_reduziu": float((d < 0).mean() * 100),
            })
    paired = pd.DataFrame(paired_rows)

    summary.to_csv(out / "ips_summary_by_phase_syntax.csv", index=False)
    frequencies.to_csv(out / "ips_value_frequencies.csv", index=False)
    bands.to_csv(out / "ips_bands_by_phase.csv", index=False)
    paired.to_csv(out / "ips_paired_evolution_syntax.csv", index=False)

    def summary_row(year, phase):
        rows = summary[(summary.ano == year) & (summary.fase_sintatica == phase)]
        return rows.iloc[0] if not rows.empty else None

    def paired_row(y0, y1, phase):
        rows = paired[(paired.ano_origem == y0) & (paired.ano_destino == y1) &
                      (paired.fase_origem_sintatica == phase)]
        return rows.iloc[0] if not rows.empty else None

    phase_rows = []
    for phase in ("FASE 2", "FASE 3", "FASE 4", "FASE 5"):
        values = [summary_row(year, phase) for year in (2022, 2023, 2024)]
        if all(row is not None for row in values):
            phase_rows.append({"fase": phase, "media_2022": values[0].media,
                "media_2023": values[1].media, "media_2024": values[2].media,
                "mediana_2022": values[0].mediana, "mediana_2023": values[1].mediana,
                "mediana_2024": values[2].mediana})
    phase_trend = pd.DataFrame(phase_rows)

    band_focus = bands[bands.fase_sintatica.isin(["ALFA", "FASE 1", "FASE 2", "FASE 3", "FASE 4", "FASE 5"])
        & bands.faixa_ips.eq("(2.5,5]")].pivot(index="fase_sintatica", columns="ano", values="percentual_no_grupo")
    band_focus = band_focus.reindex(columns=[2023, 2024]).rename_axis("fase").reset_index().rename(columns={2023: "pct_2023", 2024: "pct_2024"})

    f3 = summary_row(2024, "FASE 3")
    f3_bands = bands[(bands.ano == 2024) & (bands.fase_sintatica == "FASE 3")].copy()
    overall = paired[paired.fase_origem_sintatica == "TODAS_AS_FASES"]
    overall_table = overall[["ano_origem", "ano_destino", "n_pares_ips_completo", "delta_medio",
        "delta_mediano", "pct_aumentou", "pct_reduziu"]]
    phase_paired = paired[(paired.ano_origem == 2023) & (paired.ano_destino == 2024) &
        paired.fase_origem_sintatica.isin(["ALFA", "FASE 1", "FASE 2", "FASE 3", "FASE 4", "FASE 5", "FASE 6", "FASE 7"])]
    phase_paired = phase_paired[["fase_origem_sintatica", "n_pares_ips_completo", "delta_medio",
        "delta_mediano", "pct_aumentou", "pct_reduziu"]]

    report_text = f"""# Investigação da distribuição e evolução do IPS

## Escopo e salvaguardas
- Foram carregadas exclusivamente PEDE2022, PEDE2023 e PEDE2024; PEDE2025 não foi carregada.
- RA foi usado apenas para pareamento e não aparece nos arquivos de saída.
- Códigos como 1A/1B foram agrupados pelo prefixo numérico apenas para resumo sintático; isso não demonstra equivalência curricular.
- Casas decimais aparentes de valores float não foram usadas como evidência de precisão original ou mudança de escala.

## Cobertura
- Registros carregados: {len(data)}.
- IPS preenchido: {int(data.IPS.notna().sum())}.
- IPS ausente: {int(data.IPS.isna().sum())}.

## Síntese dos achados
A distribuição observada do IPS varia substancialmente entre os três anos e não de forma uniforme entre fases. Nas fases 2 a 5, as médias caem em 2023 e voltam a subir em 2024. A tabela abaixo resume esse padrão; os códigos são agrupamentos sintáticos e não equivalências curriculares.

{markdown_table(phase_trend.round(4))}

A comparação pareada reforça a mudança temporal: em 2022→2023 a variação média foi {overall.iloc[0].delta_medio:.3f} em {int(overall.iloc[0].n_pares_ips_completo)} pares; em 2023→2024 foi {overall.iloc[1].delta_medio:.3f} em {int(overall.iloc[1].n_pares_ips_completo)} pares. Na segunda transição, {overall.iloc[1].pct_aumentou:.2f}% dos pares aumentaram e {overall.iloc[1].pct_reduziu:.2f}% reduziram.

## Evolução pareada por fase de origem (2023→2024)
As diferenças entre fases são relevantes. ALFA e FASE 1 têm mediana de variação próxima de zero e maioria de reduções, embora a média seja positiva. Fases 2 a 5 apresentam maioria de aumentos. Fases 6 e 7 têm amostras pequenas.

{markdown_table(phase_paired.round(4))}

## Distribuição por faixa (2023→2024)
Percentual de IPS no intervalo (2.5, 5], calculado somente sobre IPS preenchido em cada grupo. A tabela contém apenas grupos com observações nessa faixa.

{markdown_table(band_focus.round(2))}

## Destaque: FASE 3 em 2024
- n = {int(f3.n)}; média = {f3.media:.3f}; mediana = {f3.mediana:.3f}; desvio-padrão = {f3.desvio_padrao:.3f}; mínimo = {f3.minimo:.3f}; máximo = {f3.maximo:.3f}.
- A mediana elevada convive com dispersão e valores baixos; portanto, a média/mediana isoladamente não descreve toda a distribuição.

{markdown_table(f3_bands[["faixa_ips", "n", "percentual_no_grupo"]].round(2))}

## Distribuição completa por ano e fase sintática
{markdown_table(summary.round(4))}

## Evolução pareada completa
Os pares exigem RA e IPS preenchidos nos dois anos; os tamanhos podem diferir das coortes dos experimentos de INDE.
{markdown_table(paired.round(4))}

## Limites de interpretação
As diferenças podem refletir distribuição, composição das turmas, coleta, codificação ou outros fatores não identificáveis nesta auditoria. Os resultados não confirmam mudança de fórmula, escala ou significado do IPS. Não aplicar clipping, normalização corretiva ou imputação sem documentação da fonte. Não inferir progressão/retenção ou equivalência curricular pelos códigos. A mudança de distribuição também recomenda cautela antes de usar IPS como preditor temporal; sua inclusão deve depender de avaliação específica de estabilidade e desempenho fora do período de treino.

## Arquivos gerados
- ips_summary_by_phase_syntax.csv
- ips_value_frequencies.csv
- ips_bands_by_phase.csv (somente combinações observadas)
- ips_paired_evolution_syntax.csv
"""
    report.write_text(report_text, encoding="utf-8")
    print(f"Registros: {len(data)} | IPS preenchido: {int(data.IPS.notna().sum())}")
    print(f"Relatório: {report}")


if __name__ == "__main__":
    main()
