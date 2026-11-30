
from datetime import date
from sqlalchemy import text

from src.services.control_pipeline_service import run_control_pipeline


def test_complete_control_pipeline(
    tmp_path, test_engine, clean_test_db
):
    aaa_file = tmp_path / "aaa_usage.csv"
    billing_file = tmp_path / "billing_usage.csv"

    aaa_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n"
        "228901002,2026-11-25,800\n"
        "228901003,2026-11-25,300\n",
        encoding="utf-8"
    )

    billing_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n"
        "228901002,2026-11-25,750\n"
        "228901004,2026-11-25,200\n",
        encoding="utf-8"
    )

    result = run_control_pipeline(
        aaa_file=aaa_file,
        billing_file=billing_file,
        execution_date=date(2026, 11, 25),
        db_engine=test_engine
    )

    assert result["status"] == "SUCCESS"
    assert result["ingestion"]["aaa"]["inserted_records"] == 3
    assert result["ingestion"]["billing"]["inserted_records"] == 3

    assert result["control"]["total_records"] == 4
    assert result["control"]["conform_records"] == 1
    assert result["control"]["anomaly_records"] == 3

    with test_engine.connect() as connection:
        run_count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.ra_control_run
        """)).scalar_one()

        result_count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.ra_control_result
        """)).scalar_one()

    assert run_count == 1
    assert result_count == 4


def test_pipeline_with_already_imported_files(
    tmp_path, test_engine, clean_test_db
):
    aaa_file = tmp_path / "aaa_usage.csv"
    billing_file = tmp_path / "billing_usage.csv"

    aaa_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n",
        encoding="utf-8"
    )

    billing_file.write_text(
        "service_id,usage_date,volume_mb\n"
        "228901001,2026-11-25,500\n",
        encoding="utf-8"
    )

    kwargs = {
        "aaa_file": aaa_file,
        "billing_file": billing_file,
        "execution_date": date(2026, 11, 25),
        "db_engine": test_engine
    }

    first_run = run_control_pipeline(**kwargs)
    second_run = run_control_pipeline(**kwargs)

    assert first_run["status"] == "SUCCESS"
    assert second_run["status"] == "SUCCESS"

    assert second_run["ingestion"]["aaa"]["status"] == "ALREADY_IMPORTED"
    assert second_run["ingestion"]["billing"]["status"] == "ALREADY_IMPORTED"

    with test_engine.connect() as connection:
        run_count = connection.execute(text("""
            SELECT COUNT(*)
            FROM ra_intelligence.ra_control_run
        """)).scalar_one()

    assert run_count == 2
