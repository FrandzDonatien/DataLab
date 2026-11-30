
import pandas as pd
import pytest

from src.ingestion.csv_reader import read_usage_csv


def test_read_valid_csv(tmp_path):
    csv_file = tmp_path / "aaa_usage.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n"
        "228901002,2026-11-25,800\n",
        encoding="utf-8"
    )

    df = read_usage_csv(csv_file)

    assert len(df) == 2
    assert list(df.columns) == [
        "service_id", "usage_date", "volume_mb"
    ]
    assert df["volume_mb"].sum() == 1300


def test_missing_columns(tmp_path):
    csv_file = tmp_path / "invalid.csv"

    csv_file.write_text(
        "service_id,volume_mb\n"
        "228901001,500\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Missing columns"):
        read_usage_csv(csv_file)


def test_empty_service_id(tmp_path):
    csv_file = tmp_path / "empty_service.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        ",2026-11-25,500\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Empty service_id"):
        read_usage_csv(csv_file)


def test_invalid_date(tmp_path):
    csv_file = tmp_path / "invalid_date.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,invalid,500\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid usage_date"):
        read_usage_csv(csv_file)


def test_invalid_volume(tmp_path):
    csv_file = tmp_path / "invalid_volume.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,abc\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid volume_mb"):
        read_usage_csv(csv_file)


def test_negative_volume_is_read_for_later_validation(tmp_path):
    csv_file = tmp_path / "negative_volume.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,-500\n",
        encoding="utf-8"
    )

    df = read_usage_csv(csv_file)

    assert len(df) == 1
    assert df.iloc[0]["volume_mb"] == -500


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        read_usage_csv("data/raw/inexistant.csv")


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "aaa_usage.txt"
    file_path.write_text("test", encoding="utf-8")

    with pytest.raises(ValueError, match="Only CSV"):
        read_usage_csv(file_path)
