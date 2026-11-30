
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {"service_id", "usage_date", "volume_mb"}


def prepare_usage_data(df):
    if not REQUIRED_COLUMNS.issubset(df.columns):
        missing = REQUIRED_COLUMNS - set(df.columns)
        raise ValueError(f"Missing columns: {sorted(missing)}")

    data = df[["service_id", "usage_date", "volume_mb"]].copy()

    # Normalisation
    data["service_id"] = data["service_id"].astype("string").str.strip()
    data["usage_date"] = pd.to_datetime(
        data["usage_date"], errors="coerce"
    ).dt.date
    data["volume_mb"] = pd.to_numeric(
        data["volume_mb"], errors="coerce"
    )

    # Identification des lignes rejetées
    reasons = pd.Series("", index=data.index, dtype="string")

    invalid_service = (
        data["service_id"].isna() | (data["service_id"] == "")
    )
    invalid_date = data["usage_date"].isna()
    invalid_volume = (
        data["volume_mb"].isna()
        | ~np.isfinite(data["volume_mb"])
        | (data["volume_mb"] < 0)
    )

    reasons.loc[invalid_service] += "Invalid service_id; "
    reasons.loc[invalid_date] += "Invalid usage_date; "
    reasons.loc[invalid_volume] += "Invalid volume_mb; "

    rejected_mask = reasons != ""

    rejected = data.loc[rejected_mask].copy()
    rejected["rejection_reason"] = reasons.loc[rejected_mask]

    valid = data.loc[~rejected_mask].copy()

    # Suppression des doublons strictement identiques
    duplicate_mask = valid.duplicated(
        subset=["service_id", "usage_date", "volume_mb"],
        keep="first"
    )

    duplicates = valid.loc[duplicate_mask].copy()
    duplicates["rejection_reason"] = "Exact duplicate"

    if not duplicates.empty:
        rejected = pd.concat(
            [rejected, duplicates],
            ignore_index=True
        )

    prepared = valid.loc[~duplicate_mask].reset_index(drop=True)

    summary = {
        "total_input": len(data),
        "accepted_records": len(prepared),
        "rejected_records": len(rejected),
        "duplicate_records": len(duplicates)
    }

    return prepared, rejected, summary
