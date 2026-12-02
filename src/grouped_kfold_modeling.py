"""Validação cruzada agrupada por estudante, sem sobreposição entre folds."""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupKFold

from src.data import categorical_feature_columns, feature_columns
from src.modeling import FORBIDDEN_MODEL_FEATURES, RESTRICTED_FEATURES, _build_pipeline

DEFAULT_N_SPLITS = 5


def evaluate_group_kfold(
    df: pd.DataFrame,
    n_splits: int = DEFAULT_N_SPLITS,
) -> pd.DataFrame:
    """Avalia quatro métodos em folds disjuntos por RA e agrega previsões OOF.

    Usa somente 2022→2023 e 2023→2024. Cada estudante compartilhado é
    validado exatamente uma vez; sua observação de treino é excluída do
    ajuste no fold correspondente. Estudantes exclusivos de 2022→2023
    permanecem disponíveis no treino. RA nunca é preditor ou saída.
    """
    required = {
        "RA", "ano_referencia", "ano_alvo", "INDE_atual", "INDE_futuro",
        *RESTRICTED_FEATURES,
    }
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes: {missing}")
    if n_splits < 2:
        raise ValueError("n_splits deve ser maior ou igual a 2.")

    train = df[
        df.ano_referencia.eq(2022) & df.ano_alvo.eq(2023)
    ].copy()
    validation = df[
        df.ano_referencia.eq(2023) & df.ano_alvo.eq(2024)
    ].copy()

    train["RA"] = train.RA.astype("string").str.strip().replace("", pd.NA)
    validation["RA"] = validation.RA.astype("string").str.strip().replace("", pd.NA)
    if train.RA.isna().any():
        raise ValueError("Há RA ausente na coorte de treino.")
    if validation.RA.isna().any():
        raise ValueError("Há RA ausente na coorte de validação.")
    if train.RA.duplicated().any() or validation.RA.duplicated().any():
        raise ValueError("Há RA duplicado em uma coorte; divisão ambígua.")

    train = train[pd.to_numeric(train.INDE_futuro, errors="coerce").notna()].copy()
    validation = validation[
        pd.to_numeric(validation.INDE_futuro, errors="coerce").notna()
        & pd.to_numeric(validation.INDE_atual, errors="coerce").notna()
    ].copy()
    train_ids = set(train.RA.astype(str))
    validation_ids = set(validation.RA.astype(str))
    shared_ids = sorted(train_ids & validation_ids)
    if len(shared_ids) < n_splits:
        raise ValueError(
            f"São necessários ao menos {n_splits} estudantes compartilhados; "
            f"encontrados {len(shared_ids)}."
        )

    # Uma linha por estudante; GroupKFold distribui grupos sem repeti-los.
    groups_frame = pd.DataFrame({"RA": shared_ids})
    splitter = GroupKFold(n_splits=n_splits)
    fold_predictions: dict[str, list[tuple[pd.Series, pd.Series]]] = {
        "baseline_persistencia": [],
        "random_forest_completo": [],
        "random_forest_restrito": [],
        "ridge_restrito": [],
    }
    fold_rows: list[dict] = []
    rf_params = dict(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=1)

    for fold, (fit_pos, valid_pos) in enumerate(
        splitter.split(groups_frame, groups=groups_frame.RA), start=1
    ):
        fold_train_ids = set(groups_frame.iloc[fit_pos].RA.astype(str))
        fold_valid_ids = set(groups_frame.iloc[valid_pos].RA.astype(str))
        training_ids = (train_ids - validation_ids) | fold_train_ids

        fold_train = train[train.RA.astype(str).isin(training_ids)].copy()
        fold_valid = validation[validation.RA.astype(str).isin(fold_valid_ids)].copy()
        if fold_train.empty or fold_valid.empty:
            raise ValueError(f"Fold {fold} produziu treino ou validação vazios.")
        if set(fold_train.RA.astype(str)) & set(fold_valid.RA.astype(str)):
            raise RuntimeError(f"Sobreposição de estudantes detectada no fold {fold}.")

        y_train = pd.to_numeric(fold_train.INDE_futuro, errors="coerce")
        valid_mask = y_train.notna()
        fold_train = fold_train.loc[valid_mask].copy()
        y_train = y_train.loc[valid_mask]
        y_valid = pd.to_numeric(fold_valid.INDE_futuro, errors="coerce")
        baseline = pd.to_numeric(fold_valid.INDE_atual, errors="coerce")

        numeric = [
            c for c in feature_columns(fold_train)
            if c not in FORBIDDEN_MODEL_FEATURES
        ]
        categorical = [
            c for c in categorical_feature_columns(fold_train)
            if c not in FORBIDDEN_MODEL_FEATURES
        ]
        full_features = numeric + categorical
        if not full_features:
            raise ValueError(f"Nenhum preditor completo disponível no fold {fold}.")
        restricted_numeric = [c for c in RESTRICTED_FEATURES if c in numeric]
        restricted_categorical = [c for c in RESTRICTED_FEATURES if c in categorical]
        if len(restricted_numeric) + len(restricted_categorical) != len(RESTRICTED_FEATURES):
            raise ValueError(f"Conjunto restrito indisponível no fold {fold}.")

        predictions = {
            "baseline_persistencia": baseline,
        }
        full = _build_pipeline(
            numeric, categorical, RandomForestRegressor(**rf_params)
        )
        full.fit(fold_train[full_features], y_train)
        predictions["random_forest_completo"] = pd.Series(
            full.predict(fold_valid[full_features]), index=fold_valid.index
        )

        for name, estimator in [
            ("random_forest_restrito", RandomForestRegressor(**rf_params)),
            ("ridge_restrito", Ridge(alpha=1.0)),
        ]:
            pipeline = _build_pipeline(
                restricted_numeric, restricted_categorical, estimator
            )
            pipeline.fit(fold_train[RESTRICTED_FEATURES], y_train)
            predictions[name] = pd.Series(
                pipeline.predict(fold_valid[RESTRICTED_FEATURES]),
                index=fold_valid.index,
            )

        for name, pred in predictions.items():
            fold_predictions[name].append((y_valid.copy(), pred.copy()))
            fold_rows.append({
                "tipo_resultado": "fold",
                "fold": fold,
                "experimento": name,
                "n_treino": len(fold_train),
                "n_validacao": len(fold_valid),
                "grupos_treino": fold_train.RA.nunique(),
                "grupos_validacao": fold_valid.RA.nunique(),
                "grupos_compartilhados_total": len(shared_ids),
                "mae": float(mean_absolute_error(y_valid, pred)),
                "rmse": float(mean_squared_error(y_valid, pred) ** 0.5),
                "n_splits": n_splits,
                "origem_treino": "2022_2023",
                "origem_validacao": "2023_2024_grupos_disjuntos",
            })

    # Métricas OOF calculadas sobre todas as previsões de validação reunidas.
    summary_rows = []
    for name, pairs in fold_predictions.items():
        y_all = pd.concat([pair[0] for pair in pairs]).sort_index()
        pred_all = pd.concat([pair[1] for pair in pairs]).sort_index()
        if y_all.index.duplicated().any():
            raise RuntimeError("Um registro foi previsto em mais de um fold.")
        summary_rows.append({
            "tipo_resultado": "oof_agregado",
            "fold": "TODOS",
            "experimento": name,
            "n_treino": pd.NA,
            "n_validacao": len(y_all),
            "grupos_treino": pd.NA,
            "grupos_validacao": len(shared_ids),
            "grupos_compartilhados_total": len(shared_ids),
            "mae": float(mean_absolute_error(y_all, pred_all)),
            "rmse": float(mean_squared_error(y_all, pred_all) ** 0.5),
            "n_splits": n_splits,
            "origem_treino": "2022_2023",
            "origem_validacao": "2023_2024_grupos_disjuntos",
        })

    return pd.DataFrame(fold_rows + summary_rows)
