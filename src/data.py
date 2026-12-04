"""Leitura, padronização, diagnóstico e construção de transições PEDE.

RA é usado exclusivamente para parear registros entre anos. Nome e RA nunca
são variáveis preditoras. A fase é preservada como categoria textual.
"""
from __future__ import annotations

from pathlib import Path
import re
from typing import Iterable

import pandas as pd

SHEETS = {2022: "PEDE2022", 2023: "PEDE2023", 2024: "PEDE2024", 2025: "PEDE2025"}
INDICATORS = ["IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE"]
NUMERIC_FEATURES = INDICATORS + [
    "INDE_atual", "idade", "ano_ingresso", "matematica", "portugues", "ingles"
]
CATEGORICAL_FEATURES = ["fase"]
ALIASES = {
    "idade": ["Idade", "Idade 22"],
    "fase": ["Fase"],
    "ano_ingresso": ["Ano ingresso"],
    "matematica": ["Matem", "Mat"],
    "portugues": ["Portug", "Por"],
    "ingles": ["Inglês", "Ing"],
}


def _norm(value: object) -> str:
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def normalize_phase(value: object):
    """Converte códigos de turma em fase canônica; mantém códigos desconhecidos."""
    if pd.isna(value):
        return pd.NA
    raw = re.sub(r"\s+", " ", str(value).strip()).upper()
    if not raw:
        return pd.NA
    if raw in {"ALFA", "ALPHA"}:
        return "ALFA"
    match = re.fullmatch(r"(?:FASE\s*)?(\d+)\s*[A-Z]?", raw)
    if match:
        return f"FASE {int(match.group(1))}"
    return raw


def _numeric(series: pd.Series) -> pd.Series:
    """Converte números e datas Excel anômalas sem imputar valores."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    if pd.api.types.is_datetime64_any_dtype(series):
        return series.dt.day.where(series.dt.year.eq(1900)).astype("float64")
    cleaned = series.astype("string").str.strip().str.replace(",", ".", regex=False)
    numeric = pd.to_numeric(cleaned, errors="coerce")
    text = series.astype("string").str.strip()
    day = text.str.extract(
        r"^(?:1900[-/]0?1[-/](\d{1,2})|0?1[-/](\d{1,2})[-/]1900)(?:\s.*)?$",
        expand=True,
    )
    excel_day = pd.to_numeric(day[0].fillna(day[1]), errors="coerce")
    return numeric.fillna(excel_day).astype("float64")


def _find_ind_e_column(df: pd.DataFrame, year: int) -> str | None:
    candidates = [c for c in df.columns if "inde" in _norm(c)]
    preferred = [
        c for c in candidates
        if str(year)[-2:] in _norm(c) or str(year) in _norm(c)
    ]
    for col in preferred + candidates:
        if _numeric(df[col]).notna().any():
            return col
    return None


def _find_column(df: pd.DataFrame, names: Iterable[str]) -> str | None:
    lookup = {_norm(c): c for c in df.columns}
    for name in names:
        if _norm(name) in lookup:
            return lookup[_norm(name)]
    return None


def load_sheets(workbook: str | Path, years: Iterable[int] | None = None) -> dict[int, pd.DataFrame]:
    """Carrega somente os anos solicitados; por padrão, todas as abas."""
    workbook = Path(workbook)
    if not workbook.exists():
        raise FileNotFoundError(f"Planilha não encontrada: {workbook}")
    selected_years = list(SHEETS) if years is None else list(years)
    unknown = sorted(set(selected_years) - set(SHEETS))
    if unknown:
        raise ValueError(f"Anos sem aba configurada: {unknown}")
    result = {}
    for year in selected_years:
        sheet = SHEETS[year]
        df = pd.read_excel(workbook, sheet_name=sheet).copy()
        if "RA" not in df.columns:
            raise ValueError(f"A aba {sheet} não possui a coluna RA.")
        df["RA"] = df["RA"].astype("string").str.strip().replace("", pd.NA)
        result[year] = df
    return result


def quality_report(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Gera diagnóstico por aba/coluna: preenchimento, duplicidade e domínio."""
    rows = []
    for year, df in sheets.items():
        for col in df.columns:
            s = df[col]
            row = {
                "ano": year, "coluna": col, "registros": len(df),
                "ausentes": int(s.isna().sum()),
                "ausentes_pct": round(float(s.isna().mean() * 100), 2),
                "valores_unicos": int(s.nunique(dropna=True)),
                "tipo": str(s.dtype),
            }
            numeric = _numeric(s)
            if numeric.notna().sum() and numeric.notna().sum() >= max(3, int(len(df) * .5)):
                row["min"] = numeric.min()
                row["max"] = numeric.max()
                row["media"] = numeric.mean()
            rows.append(row)
    return pd.DataFrame(rows)


def dataset_integrity_report(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Resume integridade de RA e disponibilidade de INDE por ano."""
    rows = []
    for year, df in sheets.items():
        inde_col = _find_ind_e_column(df, year)
        ra = df["RA"].astype("string").str.strip().replace("", pd.NA)
        rows.append({
            "ano": year, "registros": len(df),
            "ra_ausentes": int(ra.isna().sum()),
            "ra_duplicados": int(ra.duplicated().sum()),
            "ra_unicos": int(ra.nunique(dropna=True)),
            "coluna_inde": inde_col,
            "inde_preenchidos": int(_numeric(df[inde_col]).notna().sum()) if inde_col else 0,
        })
    return pd.DataFrame(rows)


def build_transition_dataset(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Cria pares consecutivos apenas entre os anos fornecidos; features vêm de t."""
    transitions = []
    years = sorted(sheets)
    for current_year, next_year in zip(years[:-1], years[1:]):
        current = sheets[current_year].copy()
        future = sheets[next_year].copy()
        for year, frame in ((current_year, current), (next_year, future)):
            if "RA" not in frame:
                raise ValueError(f"A aba de {year} não possui a coluna RA.")
            frame["RA"] = frame["RA"].astype("string").str.strip().replace("", pd.NA)
            if frame["RA"].isna().any():
                raise ValueError(f"A aba de {year} contém RA ausente ou vazio.")
            if frame["RA"].duplicated().any():
                raise ValueError(f"A aba de {year} contém RA duplicado; pareamento ambíguo.")

        current_inde = _find_ind_e_column(current, current_year)
        target_inde = _find_ind_e_column(future, next_year)
        if target_inde is None:
            raise ValueError(f"INDE do ano {next_year} não encontrado/preenchido.")

        features = pd.DataFrame(index=current.index)
        features["RA"] = current["RA"]
        features["ano_referencia"] = current_year
        features["ano_alvo"] = next_year

        for indicator in INDICATORS:
            col = _find_column(current, [indicator])
            features[indicator] = _numeric(current[col]) if col else float("nan")

        features["INDE_atual"] = _numeric(current[current_inde]) if current_inde else float("nan")
        for canonical, aliases in ALIASES.items():
            col = _find_column(current, aliases)
            if not col:
                features[canonical] = pd.NA
            elif canonical == "fase":
                raw_phase = current[col].astype("string").str.strip().replace("", pd.NA)
                features["fase_original"] = raw_phase
                features[canonical] = raw_phase.map(normalize_phase).astype("string")
            else:
                features[canonical] = _numeric(current[col])

        target = future[["RA"]].copy()
        target["INDE_futuro"] = _numeric(future[target_inde])
        future_phase_col = _find_column(future, ALIASES["fase"])
        target["fase_futura_original"] = (
            future[future_phase_col].astype("string").str.strip().replace("", pd.NA)
            if future_phase_col else pd.NA
        )
        target["fase_futura"] = target["fase_futura_original"].map(normalize_phase).astype("string")
        merged = features.merge(target, on="RA", how="inner", validate="one_to_one")
        merged = merged.dropna(subset=["INDE_futuro"]).copy()
        merged["variacao_INDE"] = merged["INDE_futuro"] - merged["INDE_atual"]
        transitions.append(merged)

    if not transitions:
        return pd.DataFrame()
    compact = [frame.dropna(axis=1, how="all") for frame in transitions]
    return pd.concat(compact, ignore_index=True, sort=False)


def validate_transition_dataset(df: pd.DataFrame) -> list[str]:
    """Retorna problemas estruturais que devem bloquear o treino."""
    issues = []
    required = {"RA", "ano_referencia", "ano_alvo", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        issues.append(f"Colunas obrigatórias ausentes: {missing}")
        return issues
    if df.empty:
        issues.append("A base de transições está vazia.")
        return issues
    if df["RA"].isna().any() or df["RA"].astype("string").str.strip().eq("").any():
        issues.append("Há RA ausente ou vazio na base de transições.")
    if df.duplicated(["RA", "ano_referencia", "ano_alvo"]).any():
        issues.append("Há mais de uma transição para o mesmo RA e período.")
    target = _numeric(df["INDE_futuro"])
    if target.isna().any():
        issues.append("Há alvo INDE_futuro ausente ou não numérico.")
    if ((target.dropna() < 0) | (target.dropna() > 10)).any():
        issues.append("INDE_futuro contém valores fora do intervalo esperado [0, 10].")
    if (df["ano_alvo"] <= df["ano_referencia"]).any():
        issues.append("Há transição com ano-alvo não posterior ao ano de referência.")
    if "Nome" in df.columns:
        issues.append("A base de transições contém Nome; remover dados identificáveis.")
    return issues


def feature_columns(df: pd.DataFrame) -> list[str]:
    """Retorna features numéricas; exclui RA, anos, alvo e identificadores."""
    return [
        c for c in NUMERIC_FEATURES
        if c in df.columns and pd.to_numeric(df[c], errors="coerce").notna().any()
    ]


def categorical_feature_columns(df: pd.DataFrame) -> list[str]:
    """Retorna features categóricas, preservando a fase como rótulo."""
    return [c for c in CATEGORICAL_FEATURES if c in df.columns and df[c].notna().any()]


def persistence_baseline_report(df: pd.DataFrame) -> pd.DataFrame:
    """Avalia INDE_atual como previsão do INDE futuro por transição e no total."""
    required = {"ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ao baseline ausentes: {missing}")

    data = df.copy()
    data["INDE_atual"] = _numeric(data["INDE_atual"])
    data["INDE_futuro"] = _numeric(data["INDE_futuro"])
    data = data.dropna(subset=["INDE_atual", "INDE_futuro"])
    if data.empty:
        raise ValueError("Não há pares com INDE atual e futuro para avaliar o baseline.")

    data["erro"] = data["INDE_futuro"] - data["INDE_atual"]
    data["erro_absoluto"] = data["erro"].abs()
    data["erro_quadratico"] = data["erro"] ** 2

    groups = list(data.groupby(["ano_referencia", "ano_alvo"], sort=True))
    groups.append((("TODOS", "TODOS"), data))
    rows = []
    for (year_from, year_to), group in groups:
        rows.append({
            "ano_referencia": year_from,
            "ano_alvo": year_to,
            "n_avaliado": len(group),
            "mae": group["erro_absoluto"].mean(),
            "rmse": (group["erro_quadratico"].mean()) ** 0.5,
            "cobertura_baseline_pct": round(
                len(group) / int((df["ano_referencia"].eq(year_from) & df["ano_alvo"].eq(year_to)).sum()) * 100, 2
            ) if year_from != "TODOS" else round(len(group) / len(df) * 100, 2),
        })
    return pd.DataFrame(rows)



def longitudinal_phase_diagnostics(df: pd.DataFrame):
    """Retorna transições de fase e distribuição do INDE apenas em nível agregado."""
    required = {
        "ano_referencia", "ano_alvo", "fase", "fase_futura",
        "INDE_atual", "INDE_futuro",
    }
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ao diagnóstico ausentes: {missing}")

    data = df.copy()
    data["INDE_atual"] = _numeric(data["INDE_atual"])
    data["INDE_futuro"] = _numeric(data["INDE_futuro"])
    data["fase"] = data["fase"].astype("string").str.strip().replace("", pd.NA)
    data["fase_futura"] = data["fase_futura"].astype("string").str.strip().replace("", pd.NA)

    transitions = data.dropna(subset=["fase", "fase_futura"]).groupby(
        ["ano_referencia", "ano_alvo", "fase", "fase_futura"], dropna=False
    ).size().rename("n_estudantes").reset_index()
    totals = transitions.groupby(
        ["ano_referencia", "ano_alvo", "fase"]
    )["n_estudantes"].transform("sum")
    transitions["percentual_origem_pct"] = (
        transitions["n_estudantes"] / totals * 100
    ).round(2)

    distribution_rows = []
    for phase_col, phase_label in [
        ("fase", "origem"), ("fase_futura", "destino")
    ]:
        valid = data.dropna(subset=[phase_col])
        for (year_from, year_to, phase), group in valid.groupby(
            ["ano_referencia", "ano_alvo", phase_col], sort=True
        ):
            for inde_col, inde_label in [
                ("INDE_atual", "INDE_inicio"),
                ("INDE_futuro", "INDE_fim"),
            ]:
                values = group[inde_col].dropna()
                distribution_rows.append({
                    "ano_referencia": year_from,
                    "ano_alvo": year_to,
                    "papel_fase": phase_label,
                    "fase": str(phase),
                    "medida": inde_label,
                    "n": int(values.size),
                    "media": float(values.mean()) if len(values) else float("nan"),
                    "mediana": float(values.median()) if len(values) else float("nan"),
                    "desvio_padrao": float(values.std()) if len(values) > 1 else float("nan"),
                    "p25": float(values.quantile(.25)) if len(values) else float("nan"),
                    "p75": float(values.quantile(.75)) if len(values) else float("nan"),
                })
    return transitions, pd.DataFrame(distribution_rows)




def paired_inde_diagnostics(df: pd.DataFrame) -> pd.DataFrame:
    """Compara INDE inicial/final somente nos mesmos registros completos, em agregado."""
    required = {"ano_referencia", "ano_alvo", "fase", "INDE_atual", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ao diagnóstico pareado ausentes: {missing}")

    data = df.copy()
    data["INDE_atual"] = _numeric(data["INDE_atual"])
    data["INDE_futuro"] = _numeric(data["INDE_futuro"])
    data = data.dropna(subset=["fase", "INDE_atual", "INDE_futuro"]).copy()
    data["variacao_pareada"] = data["INDE_futuro"] - data["INDE_atual"]
    rows = []
    for (year_from, year_to, phase), group in data.groupby(
        ["ano_referencia", "ano_alvo", "fase"], sort=True
    ):
        delta = group["variacao_pareada"]
        rows.append({
            "ano_referencia": year_from,
            "ano_alvo": year_to,
            "fase_origem": str(phase),
            "n_pares_completos": int(len(group)),
            "inde_inicial_medio": float(group["INDE_atual"].mean()),
            "inde_final_medio": float(group["INDE_futuro"].mean()),
            "variacao_media_pareada": float(delta.mean()),
            "variacao_mediana_pareada": float(delta.median()),
            "desvio_padrao_variacao": float(delta.std()) if len(delta) > 1 else float("nan"),
            "p25_variacao": float(delta.quantile(.25)),
            "p75_variacao": float(delta.quantile(.75)),
        })
    return pd.DataFrame(rows)


def indicator_coverage_diagnostics(df: pd.DataFrame) -> pd.DataFrame:
    """Mede preenchimento por ano e fase de origem; não infere motivo da ausência."""
    required = {"ano_referencia", "ano_alvo", "fase"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias à cobertura ausentes: {missing}")

    measures = [c for c in INDICATORS + ["INDE_atual", "INDE_futuro"] if c in df.columns]
    data = df.copy()
    data["fase"] = data["fase"].astype("string").str.strip().replace("", pd.NA)
    rows = []
    for (year_from, year_to, phase), group in data.groupby(
        ["ano_referencia", "ano_alvo", "fase"], dropna=False, sort=True
    ):
        for column in measures:
            values = _numeric(group[column])
            filled = int(values.notna().sum())
            total = int(len(group))
            rows.append({
                "ano_referencia": year_from,
                "ano_alvo": year_to,
                "fase_origem": str(phase) if pd.notna(phase) else "FASE_NAO_INFORMADA",
                "variavel": column,
                "n_coorte": total,
                "n_preenchidos": filled,
                "n_ausentes": total - filled,
                "cobertura_pct": round(filled / total * 100, 2) if total else float("nan"),
            })
    return pd.DataFrame(rows)

def raw_phase_code_diagnostics(df: pd.DataFrame) -> pd.DataFrame:
    """Auditoria agregada dos códigos brutos e sua fase canônica; sem identificadores."""
    rows = []
    for raw_col, canonical_col, role in [
        ("fase_original", "fase", "origem"),
        ("fase_futura_original", "fase_futura", "destino"),
    ]:
        if raw_col not in df.columns or canonical_col not in df.columns:
            continue
        subset = df[["ano_referencia", "ano_alvo", raw_col, canonical_col]].copy()
        subset = subset.dropna(subset=[raw_col])
        grouped = subset.groupby(
            ["ano_referencia", "ano_alvo", raw_col, canonical_col], dropna=False
        ).size().reset_index(name="n_estudantes")
        grouped["papel_fase"] = role
        grouped = grouped.rename(columns={
            raw_col: "codigo_original", canonical_col: "fase_canonica"
        })
        rows.append(grouped)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
