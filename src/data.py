"""Leitura, padronização, diagnóstico e construção de transições PEDE.

Os identificadores RA são usados exclusivamente para parear registros entre anos.
Nome e RA nunca são usados como variáveis preditoras.
"""
from __future__ import annotations

from pathlib import Path
import re
from typing import Iterable

import pandas as pd

SHEETS = {2022: "PEDE2022", 2023: "PEDE2023", 2024: "PEDE2024", 2025: "PEDE2025"}
INDICATORS = ["IAN", "IDA", "IEG", "IAA", "IPS", "IPP", "IPV", "ITP", "OE"]
NUMERIC_FEATURES = INDICATORS + ["INDE_atual", "idade", "fase", "ano_ingresso",
                                 "matematica", "portugues", "ingles"]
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


def _numeric(series: pd.Series) -> pd.Series:
    """Converte números e datas Excel anômalas sem imputar valores."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    if pd.api.types.is_datetime64_any_dtype(series):
        # Algumas idades foram armazenadas no Excel como datas de janeiro/1900.
        return series.dt.day.where(series.dt.year.eq(1900)).astype("float64")
    cleaned = series.astype("string").str.strip().str.replace(",", ".", regex=False)
    numeric = pd.to_numeric(cleaned, errors="coerce")
    # Recupera somente datas serializadas pelo Excel como janeiro de 1900,
    # sem converter datas reais de nascimento em idade.
    # Evita tentar interpretar textos arbitrários como datas. Só recupera
    # representações explícitas de datas-seriais de janeiro/1900.
    text = series.astype("string").str.strip()
    day = text.str.extract(
        r"^(?:1900[-/]0?1[-/](\\d{1,2})|0?1[-/](\\d{1,2})[-/]1900)(?:\\s.*)?$",
        expand=True,
    )
    excel_day = pd.to_numeric(day[0].fillna(day[1]), errors="coerce")
    return numeric.fillna(excel_day).astype("float64")


def _phase_numeric(series: pd.Series) -> pd.Series:
    """Codifica ALFA como fase 0 e extrai o número das demais fases."""
    text = series.astype("string").str.strip().str.upper()
    extracted = text.str.extract(r"(\d+)", expand=False)
    numeric = pd.to_numeric(extracted, errors="coerce")
    return numeric.where(numeric.notna(), text.eq("ALFA").astype(float).where(text.notna()))


def _find_ind_e_column(df: pd.DataFrame, year: int) -> str | None:
    candidates = [c for c in df.columns if "inde" in _norm(c)]
    # Preferência pela coluna do ano da própria aba; descarta colunas vazias.
    preferred = [c for c in candidates if str(year)[-2:] in _norm(c) or str(year) in _norm(c)]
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


def load_sheets(workbook: str | Path) -> dict[int, pd.DataFrame]:
    """Carrega as quatro abas anuais, preservando colunas originais."""
    workbook = Path(workbook)
    if not workbook.exists():
        raise FileNotFoundError(f"Planilha não encontrada: {workbook}")
    result = {}
    for year, sheet in SHEETS.items():
        df = pd.read_excel(workbook, sheet_name=sheet)
        if "RA" not in df.columns:
            raise ValueError(f"A aba {sheet} não possui a coluna RA.")
        df = df.copy()
        df["RA"] = df["RA"].astype("string").str.strip()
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
            if numeric.notna().sum() and numeric.notna().sum() >= max(3, int(len(s) * .5)):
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
        rows.append({
            "ano": year, "registros": len(df),
            "ra_ausentes": int(df["RA"].isna().sum()),
            "ra_duplicados": int(df["RA"].duplicated().sum()),
            "ra_unicos": int(df["RA"].nunique(dropna=True)),
            "coluna_inde": inde_col,
            "inde_preenchidos": int(_numeric(df[inde_col]).notna().sum()) if inde_col else 0,
        })
    return pd.DataFrame(rows)


def build_transition_dataset(sheets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Cria pares t -> t+1. Features vêm apenas da aba t; alvo é INDE de t+1.

    Não inclui nomes, recomendações, pedras, destaques, avaliadores, nem variáveis
    derivadas do ano futuro. RA é mantido como chave técnica, nunca como feature.
    """
    transitions = []
    years = sorted(sheets)
    for current_year, next_year in zip(years[:-1], years[1:]):
        current = sheets[current_year].copy()
        future = sheets[next_year].copy()
        current_inde = _find_ind_e_column(current, current_year)
        target_inde = _find_ind_e_column(future, next_year)
        if target_inde is None:
            raise ValueError(f"INDE do ano {next_year} não encontrado/preenchido.")

        feature_frame = pd.DataFrame(index=current.index)
        feature_frame["RA"] = current["RA"]
        feature_frame["ano_referencia"] = current_year
        feature_frame["ano_alvo"] = next_year

        for indicator in INDICATORS:
            col = _find_column(current, [indicator])
            feature_frame[indicator] = _numeric(current[col]) if col else pd.NA

        feature_frame["INDE_atual"] = _numeric(current[current_inde]) if current_inde else pd.NA
        for canonical, aliases in ALIASES.items():
            col = _find_column(current, aliases)
            feature_frame[canonical] = (
                _phase_numeric(current[col]) if canonical == "fase" and col
                else _numeric(current[col]) if col else pd.NA
            )

        target = future[["RA"]].copy()
        target["INDE_futuro"] = _numeric(future[target_inde])
        merged = feature_frame.merge(target, on="RA", how="inner", validate="one_to_one")
        merged = merged.dropna(subset=["INDE_futuro"])
        merged["variacao_INDE"] = merged["INDE_futuro"] - merged["INDE_atual"]
        transitions.append(merged)

    if not transitions:
        return pd.DataFrame()
    # Remove temporariamente colunas inteiramente vazias em cada transição;
    # o concat recompõe a união das colunas sem o FutureWarning do pandas.
    compact = [frame.dropna(axis=1, how="all") for frame in transitions]
    return pd.concat(compact, ignore_index=True, sort=False)


def validate_transition_dataset(df: pd.DataFrame) -> list[str]:
    """Retorna problemas de qualidade que devem bloquear o treino."""
    issues = []
    required = {"RA", "ano_referencia", "ano_alvo", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        issues.append(f"Colunas obrigatórias ausentes: {missing}")
        return issues
    if df["RA"].isna().any():
        issues.append("Há RA ausente na base de transições.")
    if df.duplicated(["RA", "ano_referencia", "ano_alvo"]).any():
        issues.append("Há mais de uma transição para o mesmo RA e período.")
    target = _numeric(df["INDE_futuro"])
    if target.isna().any():
        issues.append("Há alvo INDE_futuro ausente ou não numérico.")
    if ((target.dropna() < 0) | (target.dropna() > 10)).any():
        issues.append("INDE_futuro contém valores fora do intervalo esperado [0, 10].")
    return issues


def feature_columns(df: pd.DataFrame) -> list[str]:
    """Seleciona apenas preditores numéricos conhecidos, nunca chaves/alvo."""
    return [c for c in NUMERIC_FEATURES if c in df.columns and df[c].notna().any()]
