
from sqlalchemy import text

from src.services.ingestion_service import run_ingestion


def test_run_aaa_ingestion(tmp_path, test_engine, clean_test_db):
    csv_file = tmp_path / "aaa_usage.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n"
        "228901002,2026-11-25,800\n"
        "228901002,2026-11-25,800\n"
        "228901003,2026-11-25,-100\n",
        encoding="utf-8"
    )

    result = run_ingestion(csv_file, "aaa", test_engine)

    assert result["total_input"] == 4
    assert result["accepted_records"] == 2
    assert result["rejected_records"] == 2
    assert result["duplicate_records"] == 1
    assert result["inserted_records"] == 2
    assert result["status"] == "SUCCESS"

    with test_engine.connect() as connection:
        count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.stg_aaa_usage
        """)).scalar_one()

    assert count == 2


def test_run_billing_ingestion(tmp_path, test_engine, clean_test_db):
    csv_file = tmp_path / "billing_usage.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,450\n",
        encoding="utf-8"
    )

    result = run_ingestion(csv_file, "billing", test_engine)

    assert result["inserted_records"] == 1
    assert result["source_type"] == "billing"
    assert result["status"] == "SUCCESS"
