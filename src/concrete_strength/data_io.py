"""Read, validate and save tables (Excel or CSV)."""
import io
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

EXCEL = (".xlsx", ".xlsm")


def read_bytes(name, content):
    """Read an uploaded file from its name and raw bytes."""
    ext = Path(name).suffix.lower()
    if ext in EXCEL:
        return pd.read_excel(io.BytesIO(content))
    if ext == ".csv":
        text = content.decode("utf-8-sig", errors="replace")
        if ";" in text.split("\n", 1)[0]:  # CSV from a French-language Excel
            return pd.read_csv(io.StringIO(text), sep=";", decimal=",")
        return pd.read_csv(io.StringIO(text))
    raise ValueError("Unsupported format: use .xlsx or .csv")


def read_table(path):
    path = Path(path)
    return read_bytes(path.name, path.read_bytes())


def validate(df, require_target=False):
    """Normalise column names and reject unusable values."""
    names = {c.lower(): c for c in config.FEATURES + [config.TARGET]}
    df = df.rename(columns=lambda c: names.get(str(c).strip().lower(), c)).dropna(how="all")
    needed = config.FEATURES + ([config.TARGET] if require_target else [])
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if df.empty:
        raise ValueError("The file has no data rows")
    df = df.reset_index(drop=True)
    values = df[needed].apply(pd.to_numeric, errors="coerce")
    bad = ~np.isfinite(values).all(axis=1) | (values < 0).any(axis=1) | (values["age"] <= 0)
    bad |= values[["cement", "slag", "flyash"]].sum(axis=1) <= 0
    bad |= values[["coarseaggregate", "fineaggregate"]].sum(axis=1) <= 0
    if bad.any():
        rows = [int(i) + 2 for i in df.index[bad][:10]]
        raise ValueError(f"Empty, non-numeric or impossible values at data rows {rows}")
    df[needed] = values
    return df


def save_table(df, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".csv":
        df.to_csv(path, index=False)
    elif path.suffix.lower() in EXCEL:
        df.to_excel(path, index=False)
    else:
        raise ValueError("Unsupported format: use .xlsx or .csv")
    return path
