
from sqlalchemy import text

from src.services.ingestion_service import run_ingestion


def test_same_file_is_not_imported_twice(
    tmp_path, test_engine, clean_test_db
):
    csv_file = tmp_path / "aaa_usage.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n"
        "228901002,2026-11-25,800\n",
        encoding="utf-8"
    )

    first_run = run_ingestion(csv_file, "aaa", test_engine)
    second_run = run_ingestion(csv_file, "aaa", test_engine)

    assert first_run["status"] == "SUCCESS"
    assert first_run["inserted_records"] == 2

    assert second_run["status"] == "ALREADY_IMPORTED"
    assert second_run["inserted_records"] == 0

    with test_engine.connect() as connection:
        data_count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.stg_aaa_usage
        """)).scalar_one()

        file_count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.ingestion_file
        """)).scalar_one()

    assert data_count == 2
    assert file_count == 1


def test_modified_file_can_be_imported_again(
    tmp_path, test_engine, clean_test_db
):
    csv_file = tmp_path / "aaa_usage.csv"

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n",
        encoding="utf-8"
    )

    first_run = run_ingestion(csv_file, "aaa", test_engine)

    csv_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,700\n",
        encoding="utf-8"
    )

    second_run = run_ingestion(csv_file, "aaa", test_engine)

    assert first_run["status"] == "SUCCESS"
    assert second_run["status"] == "SUCCESS"
    assert second_run["inserted_records"] == 1

    with test_engine.connect() as connection:
        count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.stg_aaa_usage
        """)).scalar_one()

    assert count == 2
