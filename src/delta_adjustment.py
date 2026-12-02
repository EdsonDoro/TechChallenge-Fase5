"""Baselines de persistência e correção histórica da variação do INDE."""
from __future__ import annotations

import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

TRAIN_PERIOD = (2022, 2023)
VALIDATION_PERIOD = (2023, 2024)
FINAL_TEST_PERIOD = (2024, 2025)


def _eligible(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.copy()
    for column in ("INDE_atual", "INDE_futuro"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    return data.dropna(subset=["INDE_atual", "INDE_futuro"])


def _metrics(y_true: pd.Series, prediction: pd.Series) -> dict[str, float | int]:
    return {
        "n_avaliado": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, prediction)),
        "rmse": float(mean_squared_error(y_true, prediction) ** 0.5),
    }


def evaluate_delta_adjustments(df: pd.DataFrame) -> pd.DataFrame:
    """Estima correções no treino 2022→23 e avalia em 2023→24.

    Linhas 2024→25 são descartadas antes de qualquer cálculo. A correção
    média/mediana é global e não usa fase, RA ou atributos individuais.
    """
    required = {"ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes: {missing}")

    train_mask = df.ano_referencia.eq(TRAIN_PERIOD[0]) & df.ano_alvo.eq(TRAIN_PERIOD[1])
    valid_mask = df.ano_referencia.eq(VALIDATION_PERIOD[0]) & df.ano_alvo.eq(VALIDATION_PERIOD[1])
    train = _eligible(df.loc[train_mask])
    validation = _eligible(df.loc[valid_mask])
    if train.empty or validation.empty:
        raise ValueError("Treino 2022→2023 e validação 2023→2024 precisam ter pares completos.")

    historical_delta = train.INDE_futuro - train.INDE_atual
    y_valid = validation.INDE_futuro
    current = validation.INDE_atual
    adjustments = {
        "baseline_persistencia": 0.0,
        "correcao_media_historica": float(historical_delta.mean()),
        "correcao_mediana_historica": float(historical_delta.median()),
    }
    rows = []
    for name, delta in adjustments.items():
        prediction = current + delta
        rows.append({
            "experimento": name,
            "correcao_delta_treino": delta,
            "n_treino": len(train),
            "n_validacao": len(validation),
            **_metrics(y_valid, prediction),
            "origem_treino": "2022_2023",
            "origem_validacao": "2023_2024",
        })
    return pd.DataFrame(rows)


def evaluate_grouped_delta_adjustments(
    df: pd.DataFrame,
    n_splits: int = 5,
) -> pd.DataFrame:
    """Avalia correções globais recalculadas dentro de cada fold por RA.

    Cada estudante compartilhado é validado uma vez. A correção média ou
    mediana é estimada somente nos estudantes de treino daquele fold,
    incluindo estudantes exclusivos de 2022→23. RA serve apenas ao split.
    """
    required = {
        "RA", "ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro"
    }
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes: {missing}")
    if n_splits < 2:
        raise ValueError("n_splits deve ser maior ou igual a 2.")

    train_mask = df.ano_referencia.eq(2022) & df.ano_alvo.eq(2023)
    valid_mask = df.ano_referencia.eq(2023) & df.ano_alvo.eq(2024)
    train = df.loc[train_mask].copy()
    validation = df.loc[valid_mask].copy()
    for frame, label in ((train, "treino"), (validation, "validação")):
        frame["RA"] = frame.RA.astype("string").str.strip().replace("", pd.NA)
        if frame.RA.isna().any() or frame.RA.duplicated().any():
            raise ValueError(f"RA ausente ou duplicado na coorte de {label}.")

    train = _eligible(train)
    validation = _eligible(validation)
    train_ids = set(train.RA.astype(str))
    valid_ids = set(validation.RA.astype(str))
    shared = sorted(train_ids & valid_ids)
    if len(shared) < n_splits:
        raise ValueError(
            f"São necessários ao menos {n_splits} estudantes compartilhados; encontrados {len(shared)}."
        )

    # Importação local mantém a dependência simples e não toca outras partições.
    from sklearn.model_selection import GroupKFold

    groups = pd.DataFrame({"RA": shared})
    splitter = GroupKFold(n_splits=n_splits)
    rows = []
    oof: dict[str, list[tuple[pd.Series, pd.Series]]] = {
        "baseline_persistencia": [],
        "correcao_media_historica": [],
        "correcao_mediana_historica": [],
    }
    for fold, (fit_idx, valid_idx) in enumerate(
        splitter.split(groups, groups=groups.RA), start=1
    ):
        fit_ids = set(groups.iloc[fit_idx].RA.astype(str))
        fold_valid_ids = set(groups.iloc[valid_idx].RA.astype(str))
        fold_train = train[
            train.RA.astype(str).isin((train_ids - valid_ids) | fit_ids)
        ].copy()
        fold_valid = validation[
            validation.RA.astype(str).isin(fold_valid_ids)
        ].copy()
        if set(fold_train.RA.astype(str)) & set(fold_valid.RA.astype(str)):
            raise RuntimeError(f"Sobreposição de estudantes no fold {fold}.")
        delta = fold_train.INDE_futuro - fold_train.INDE_atual
        corrections = {
            "baseline_persistencia": 0.0,
            "correcao_media_historica": float(delta.mean()),
            "correcao_mediana_historica": float(delta.median()),
        }
        y = fold_valid.INDE_futuro
        for name, correction in corrections.items():
            pred = fold_valid.INDE_atual + correction
            oof[name].append((y.copy(), pred.copy()))
            rows.append({
                "tipo_resultado": "fold",
                "fold": fold,
                "experimento": name,
                "correcao_delta_treino": correction,
                "n_treino": len(fold_train),
                "n_validacao": len(fold_valid),
                **_metrics(y, pred),
            })

    for name, pairs in oof.items():
        y_all = pd.concat([p[0] for p in pairs]).sort_index()
        pred_all = pd.concat([p[1] for p in pairs]).sort_index()
        if y_all.index.duplicated().any():
            raise RuntimeError("Registro validado em mais de um fold.")
        rows.append({
            "tipo_resultado": "oof_agregado",
            "fold": "TODOS",
            "experimento": name,
            "correcao_delta_treino": pd.NA,
            "n_treino": pd.NA,
            "n_validacao": len(y_all),
            **_metrics(y_all, pred_all),
        })
    return pd.DataFrame(rows)
