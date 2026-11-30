
import pandas as pd

from src.ingestion.data_preparation import prepare_usage_data


def test_prepare_usage_data_removes_exact_duplicates():
    df = pd.DataFrame([
        {"service_id": " 228901001 ", "usage_date": "2026-11-25", "volume_mb": 500},
        {"service_id": "228901001", "usage_date": "2026-11-25", "volume_mb": 500},
        {"service_id": "228901001", "usage_date": "2026-11-25", "volume_mb": 800},
    ])

    prepared, rejected, summary = prepare_usage_data(df)

    assert len(prepared) == 2
    assert len(rejected) == 1
    assert summary["duplicate_records"] == 1
    assert prepared.iloc[0]["service_id"] == "228901001"


def test_prepare_usage_data_rejects_invalid_rows():
    df = pd.DataFrame([
        {"service_id": "", "usage_date": "2026-11-25", "volume_mb": 500},
        {"service_id": "228901002", "usage_date": "invalid", "volume_mb": 500},
        {"service_id": "228901003", "usage_date": "2026-11-25", "volume_mb": -100},
    ])

    prepared, rejected, summary = prepare_usage_data(df)

    assert len(prepared) == 0
    assert len(rejected) == 3
    assert summary["rejected_records"] == 3


def test_same_service_date_with_different_volumes_are_preserved():
    df = pd.DataFrame([
        {"service_id": "228901001", "usage_date": "2026-11-25", "volume_mb": 500},
        {"service_id": "228901001", "usage_date": "2026-11-25", "volume_mb": 800},
    ])

    prepared, rejected, summary = prepare_usage_data(df)

    assert len(prepared) == 2
    assert len(rejected) == 0


def test_prepare_usage_data_returns_summary():
    df = pd.DataFrame([
        {"service_id": "228901001", "usage_date": "2026-11-25", "volume_mb": 500}
    ])

    prepared, rejected, summary = prepare_usage_data(df)

    assert summary == {
        "total_input": 1,
        "accepted_records": 1,
        "rejected_records": 0,
        "duplicate_records": 0
    }
