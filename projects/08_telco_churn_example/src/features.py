from __future__ import annotations

from typing import List, Tuple

import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import CONFIG


def split_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    if CONFIG.label_column not in df.columns:
        raise ValueError(f"Label column {CONFIG.label_column} not found")
    # IDs identify customers and must never become model features.
    identifiers = [col for col in df if col.lower().replace("_", "") == "customerid"]
    X = df.drop(columns=[CONFIG.label_column, *identifiers]).copy()
    for column in X.columns:
        if column.lower().replace("_", "") in {"totalcharges", "monthlycharges"}:
            X[column] = pd.to_numeric(X[column].replace(r"^\s*$", np.nan, regex=True), errors="raise")
    y_raw = df[CONFIG.label_column]
    y = y_raw.replace({"Yes": 1, "No": 0})
    if not y.isin([0, 1]).all():
        raise ValueError("Expected binary churn labels")
    y = y.astype(int)
    return X, y


def build_preprocess_pipeline(X: pd.DataFrame) -> Tuple[Pipeline, List[str]]:
    numeric_features = X.select_dtypes(include=["number"]).columns.tolist()
    categorical_features = [col for col in X.columns if col not in numeric_features]

    numeric_transformer = Pipeline(
        steps=[("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )
    feature_names = numeric_features + categorical_features
    return preprocessor, feature_names
