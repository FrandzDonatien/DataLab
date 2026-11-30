
from datetime import date
import pandas as pd
import pytest
from sqlalchemy import text

from src.ingestion.postgres_loader import load_usage_data


def test_load_aaa_usage(test_engine, clean_test_db):
    df = pd.DataFrame([
        {
            "service_id": "228901001",
            "usage_date": date(2026, 11, 25),
            "volume_mb": 500
        },
        {
            "service_id": "228901002",
            "usage_date": date(2026, 11, 25),
            "volume_mb": 800
        }
    ])

    inserted = load_usage_data(
        df, "aaa_usage.csv", "aaa", test_engine
    )

    assert inserted == 2

    with test_engine.connect() as connection:
        count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.stg_aaa_usage
        """)).scalar_one()

    assert count == 2


def test_load_billing_usage(test_engine, clean_test_db):
    df = pd.DataFrame([
        {
            "service_id": "228901001",
            "usage_date": date(2026, 11, 25),
            "volume_mb": 450
        }
    ])

    inserted = load_usage_data(
        df, "billing_usage.csv", "billing", test_engine
    )

    assert inserted == 1


def test_invalid_source_type(test_engine):
    with pytest.raises(ValueError, match="source_type"):
        load_usage_data(
            pd.DataFrame(), "test.csv", "unknown", test_engine
        )


def test_empty_dataframe(test_engine, clean_test_db):
    inserted = load_usage_data(
        pd.DataFrame(
            columns=["service_id", "usage_date", "volume_mb"]
        ),
        "empty.csv",
        "aaa",
        test_engine
    )

    assert inserted == 0


def test_source_file_is_saved(test_engine, clean_test_db):
    df = pd.DataFrame([{
        "service_id": "228901003",
        "usage_date": date(2026, 11, 25),
        "volume_mb": 300
    }])

    load_usage_data(
        df, "aaa_usage.csv", "aaa", test_engine
    )

    with test_engine.connect() as connection:
        source = connection.execute(text("""
            SELECT source_file
            FROM ra_intelligence.stg_aaa_usage
        """)).scalar_one()

    assert source == "aaa_usage.csv"
