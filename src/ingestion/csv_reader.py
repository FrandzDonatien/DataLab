
from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = {
    "service_id",
    "usage_date",
    "volume_mb"
}


def read_usage_csv(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    if file_path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported")

    df = pd.read_csv(
        file_path,
        dtype={"service_id": "string"}
    )

    # Normalisation des noms de colonnes
    df.columns = df.columns.str.strip().str.lower()

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    df = df[
        ["service_id", "usage_date", "volume_mb"]
    ].copy()

    # Nettoyage des identifiants
    df["service_id"] = df["service_id"].str.strip()

    if df["service_id"].isna().any() or (
        df["service_id"] == ""
    ).any():
        raise ValueError("Empty service_id detected")

    # Validation des dates
    df["usage_date"] = pd.to_datetime(
        df["usage_date"],
        errors="coerce"
    ).dt.date

    if df["usage_date"].isna().any():
        raise ValueError("Invalid usage_date detected")

    # Validation des volumes
    df["volume_mb"] = pd.to_numeric(
        df["volume_mb"],
        errors="coerce"
    )

    if df["volume_mb"].isna().any():
        raise ValueError("Invalid volume_mb detected")

    #if (df["volume_mb"] < 0).any():
    #    raise ValueError("Negative volume detected")

    return df
