"""Investigação da origem da mudança do IPS nas abas PEDE2022-PEDE2024.

Gera diagnósticos agregados, sem exportar RA, nomes ou linhas individuais.
Não carrega PEDE2025 e não altera/imputa valores.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

SHEETS = {2022: "PEDE2022", 2023: "PEDE2023", 2024: "PEDE2024"}
INDICATORS = ["IAN", "IDA", "IEG", "IAA", "IPP", "IPV"]


def norm(value):
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def numeric(series):
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    return pd.to_numeric(
        series.astype("string").str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )


def find_column(frame, name, required=True):
    lookup = {norm(col): col for col in frame.columns}
    result = lookup.get(norm(name))
    if result is None and required:
        raise ValueError(f"Coluna obrigatória não encontrada: {name}")
    return result


def phase_group(value):
    if pd.isna(value) or not str(value).strip():
        return "FASE_NAO_INFORMADA"
    raw = re.sub(r"\s+", "", str(value).strip().upper())
    if raw in {"ALFA", "ALPHA"}:
        return "ALFA"
    match = re.fullmatch(r"(?:FASE)?(\d+)[A-Z]?", raw)
    return f"FASE {int(match.group(1))}" if match else raw


def load_years(workbook):
    parts = []
    for year, sheet in SHEETS.items():
        raw = pd.read_excel(workbook, sheet_name=sheet)
        ips_col = find_column(raw, "IPS")
        phase_col = find_column(raw, "Fase", required=False)
        ra_col = find_column(raw, "RA", required=False)
        frame = pd.DataFrame({
            "ano": year,
            "IPS": numeric(raw[ips_col]),
            "fase_original": raw[phase_col].astype("string").str.strip()
                if phase_col else pd.NA,
        })
        frame["fase_sintatica"] = frame["fase_original"].map(phase_group)
        # RA fica apenas em memória para pareamento; nunca é exportado.
        if ra_col:
            frame["_ra"] = raw[ra_col].astype("string").str.strip()
            if frame["_ra"].isna().any() or frame["_ra"].duplicated().any():
                raise ValueError(f"RA ausente/duplicado em {sheet}; pareamento bloqueado.")
        for indicator in INDICATORS:
            col = find_column(raw, indicator, required=False)
            frame[indicator] = numeric(raw[col]) if col else np.nan
        for candidate in ["Idade", "Ano ingresso", "Matem", "Portug", "Inglês"]:
            col = find_column(raw, candidate, required=False)
            if col:
                frame[candidate] = numeric(raw[col])
        parts.append(frame)
    return parts


def describe(values):
    s = numeric(values).dropna()
    if s.empty:
        return {"n": 0}
    return {
        "n": int(s.size), "media": s.mean(), "mediana": s.median(),
        "desvio_padrao": s.std(), "minimo": s.min(), "p01": s.quantile(.01),
        "p10": s.quantile(.10), "p25": s.quantile(.25),
        "p75": s.quantile(.75), "p90": s.quantile(.90),
        "p99": s.quantile(.99), "maximo": s.max(),
        "zeros": int(s.eq(0).sum()), "negativos": int(s.lt(0).sum()),
        "acima_de_10": int(s.gt(10).sum()),
        "valores_unicos": int(s.nunique()),
    }


def safe_corr(frame, indicator):
    pair = frame[["IPS", indicator]].apply(numeric).dropna()
    if len(pair) < 3 or pair.IPS.nunique() < 2 or pair[indicator].nunique() < 2:
        return {"n_pares": len(pair), "pearson": np.nan, "spearman": np.nan}
    return {
        "n_pares": len(pair),
        "pearson": pair.IPS.corr(pair[indicator], method="pearson"),
        "spearman": pair.IPS.corr(pair[indicator], method="spearman"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", default="data/raw/BASE DE DADOS PEDE - DATATHON.xlsx")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--report", default="reports/ips_origin_investigation.md")
    args = parser.parse_args()

    output = Path(args.output_dir)
    report_path = Path(args.report)
    output.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    years = load_years(Path(args.workbook))
    data = pd.concat(years, ignore_index=True, sort=False)

    annual = pd.DataFrame([
        {"ano": year, "registros": len(frame),
         "ips_preenchido": int(frame.IPS.notna().sum()),
         "ips_ausente": int(frame.IPS.isna().sum()),
         "cobertura_pct": frame.IPS.notna().mean() * 100,
         **describe(frame.IPS)}
        for year, frame in zip(SHEETS, years)
    ])
    by_phase = []
    for (year, phase), group in data.groupby(["ano", "fase_sintatica"], dropna=False):
        by_phase.append({"ano": year, "fase_sintatica": phase,
                         "fase_codigos_originais": int(group.fase_original.nunique(dropna=True)),
                         **describe(group.IPS)})
    phase_summary = pd.DataFrame(by_phase)

    frequencies = (data.dropna(subset=["IPS"])
        .groupby(["ano", "IPS"]).size().rename("n").reset_index())
    frequencies["pct_ano"] = frequencies.n / frequencies.groupby("ano").n.transform("sum") * 100
    frequencies = frequencies.sort_values(["ano", "n"], ascending=[True, False])
    top_values = frequencies.groupby("ano", sort=True).head(15)

    correlations = []
    for year, frame in zip(SHEETS, years):
        for indicator in INDICATORS:
            correlations.append({"ano": year, "indicador": indicator,
                                 **safe_corr(frame, indicator)})
    corr = pd.DataFrame(correlations)

    paired_rows = []
    for i in range(len(years) - 1):
        left, right = years[i], years[i + 1]
        if "_ra" not in left or "_ra" not in right:
            continue
        pair = left[["_ra", "IPS", "fase_sintatica"]].merge(
            right[["_ra", "IPS"]], on="_ra", how="inner",
            suffixes=("_origem", "_destino"), validate="one_to_one")
        complete = pair.dropna(subset=["IPS_origem", "IPS_destino"]).copy()
        complete["delta"] = complete.IPS_destino - complete.IPS_origem
        for phase, group in [("TODAS_AS_FASES", complete)] + list(
            complete.groupby("fase_sintatica", sort=True)
        ):
            delta = group.delta
            paired_rows.append({
                "ano_origem": int(left.ano.iloc[0]),
                "ano_destino": int(right.ano.iloc[0]),
                "fase_origem_sintatica": phase, "n_pares": len(group),
                "ips_origem_medio": group.IPS_origem.mean(),
                "ips_destino_medio": group.IPS_destino.mean(),
                "delta_medio": delta.mean(), "delta_mediano": delta.median(),
                "pct_aumentou": delta.gt(0).mean() * 100,
                "pct_reduziu": delta.lt(0).mean() * 100,
            })
    paired = pd.DataFrame(paired_rows)

    # Mudança de composição: distribuição das fases no total, sem alegar equivalência curricular.
    phase_composition = (data.groupby(["ano", "fase_sintatica"]).size()
        .rename("n").reset_index())
    phase_composition["pct_ano"] = phase_composition.n / phase_composition.groupby(
        "ano").n.transform("sum") * 100

    annual.to_csv(output / "ips_origin_annual.csv", index=False)
    phase_summary.to_csv(output / "ips_origin_by_phase.csv", index=False)
    top_values.to_csv(output / "ips_origin_top_values.csv", index=False)
    corr.to_csv(output / "ips_origin_correlations.csv", index=False)
    paired.to_csv(output / "ips_origin_paired.csv", index=False)
    phase_composition.to_csv(output / "ips_origin_phase_composition.csv", index=False)

    def md(frame, digits=4):
        table = frame.copy()
        for col in table.select_dtypes(include="number"):
            table[col] = table[col].round(digits)
        headers = list(map(str, table.columns))
        rows = [[str(v).replace("|", "\\|").replace("\n", " ") for v in row]
                for row in table.itertuples(index=False, name=None)]
        lines = ["| " + " | ".join(headers) + " |",
                 "| " + " | ".join("---" for _ in headers) + " |"]
        lines += ["| " + " | ".join(row) + " |" for row in rows]
        return "\n".join(lines)

    report = f"""# Investigação da origem da mudança do IPS

## Escopo e proteção contra vazamento
- Foram lidas exclusivamente as abas PEDE2022, PEDE2023 e PEDE2024.
- PEDE2025 não foi carregada.
- RA foi usado somente em memória para pareamento; não é exportado.
- Não houve imputação, clipping, normalização corretiva ou exclusão de valores extremos.
- Agrupamentos de fase são sintáticos; não demonstram equivalência curricular.

## 1. Cobertura e perfil anual
{md(annual)}

## 2. Distribuição por fase
A tabela apresenta estatísticas do IPS e quantidade de códigos originais por agrupamento sintático.
{md(phase_summary)}

## 3. Composição das fases
As proporções ajudam a verificar se mudanças na composição anual podem contribuir para a variação agregada.
{md(phase_composition)}

## 4. Valores mais frequentes
A frequência dos 15 valores mais comuns em cada ano pode revelar concentração, arredondamento ou codificação recorrente. Isso não prova alteração de escala.
{md(top_values)}

## 5. Relação com outros indicadores
Correlação é apenas associação descritiva; não identifica fórmula nem causalidade. Os tamanhos variam conforme disponibilidade de cada indicador.
{md(corr)}

## 6. Evolução pareada dos mesmos estudantes
Somente registros com RA e IPS preenchidos nos dois anos entram no pareamento.
{md(paired)}

## 7. Interpretação e limites
Esta auditoria pode identificar mudanças de cobertura, distribuição, concentração, composição e associação. Ela não consegue determinar, sozinha, se houve mudança de fórmula, instrumento, regra de coleta ou significado institucional do IPS. Para confirmar a origem, será necessária documentação do processo de cálculo/coleta ou validação com os responsáveis pelos dados.

Não tratar zeros como ausentes automaticamente. Não equiparar fases de anos diferentes apenas pelo código. Não usar os resultados para corrigir os valores ou alterar o modelo sem evidência adicional.

## Arquivos gerados
- ips_origin_annual.csv
- ips_origin_by_phase.csv
- ips_origin_top_values.csv
- ips_origin_correlations.csv
- ips_origin_paired.csv
- ips_origin_phase_composition.csv
"""
    report_path.write_text(report, encoding="utf-8")
    print(f"Registros: {len(data)}")
    print(f"IPS preenchido: {int(data.IPS.notna().sum())}")
    print(f"Relatório: {report_path}")


if __name__ == "__main__":
    main()
