"""I/O utilities for loading and saving datasets."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from src import config


def load_raw_transactions(path: Path | None = None) -> pd.DataFrame:
    """Load raw Online Retail II data with a friendly error if missing."""
    raw_path = path or config.RAW_DATA_PATH
    if path is None and not raw_path.exists():
        raw_path = config.RAW_XLSX_PATH
    if raw_path.exists():
        sheets = (pd.read_excel(raw_path, sheet_name=None) if raw_path.suffix.lower() == ".xlsx"
                  else {"CSV": pd.read_csv(raw_path)})
        frames = []
        for name, frame in sheets.items():
            if frame.empty:
                continue
            frame = frame.rename(columns={"Price": "UnitPrice", "Customer ID": "CustomerID", "InvoiceNo": "Invoice"})
            required = {"Invoice", "InvoiceDate", "CustomerID", "UnitPrice", "Quantity"}
            if frame.columns.has_duplicates or not required.issubset(frame.columns):
                raise ValueError(f"Check transaction columns in {name}")
            frames.append(frame)
        if not frames:
            raise ValueError("No transactions found")
        return pd.concat(frames, ignore_index=True)

    missing_hint = (
        f"Raw data not found at {raw_path}. "
        "Place 'online_retail_ii.csv' or 'online_retail_II.xlsx' into data/raw/ before running."
    )
    raise FileNotFoundError(missing_hint)


def save_dataframe(df: pd.DataFrame, path: Path) -> None:
    """Save a DataFrame to CSV, ensuring parent directories exist."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
