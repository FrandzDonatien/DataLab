
from datetime import date
from sqlalchemy import text

from src.services.monitoring_service import (
    get_control_runs,
    get_run_anomalies,
    get_run_summary
)


def test_get_control_runs(test_engine, clean_test_db):
    execution_date = date(2026, 11, 25)

    with test_engine.begin() as connection:
        connection.execute(
           text("""
            INSERT INTO ra_intelligence.ra_control_run (
                control_code,
                execution_date,
                status,
                total_records,
                conform_records,
                anomaly_records
            )
            VALUES (
                'AAA_BILLING',
                :execution_date,
                'SUCCESS',
                4,
                1,
                3
            )
            """),
            {"execution_date": execution_date}
        )

    runs = get_control_runs(
        execution_date=execution_date,
        db_engine=test_engine
    )

    assert len(runs) == 1
    assert runs[0]["control_code"] == "AAA_BILLING"
    assert runs[0]["total_records"] == 4


def test_get_run_anomalies(test_engine, clean_test_db):
    execution_date = date(2026, 11, 25)

    with test_engine.begin() as connection:
        run_id = connection.execute(
            text("""
            INSERT INTO ra_intelligence.ra_control_run (
                control_code, execution_date, status
            )
            VALUES (
                'AAA_BILLING', :execution_date, 'SUCCESS'
            )
            RETURNING id
            """),
            {"execution_date": execution_date}
        ).scalar_one()

        connection.execute(
            text("""
            INSERT INTO ra_intelligence.ra_control_result (
                run_id, service_id, usage_date,
                aaa_volume_mb, billing_volume_mb,
                volume_difference_mb, status, severity
            )
            VALUES (
                :run_id, '228901002', :execution_date,
                800, 750, 50, 'VOLUME_MISMATCH', 'MEDIUM'
            )
            """),
            {
                "run_id": run_id,
                "execution_date": execution_date
            }
        )

    anomalies = get_run_anomalies(
        run_id=run_id,
        severity="MEDIUM",
        db_engine=test_engine
    )

    assert len(anomalies) == 1
    assert anomalies[0]["service_id"] == "228901002"
    assert anomalies[0]["severity"] == "MEDIUM"


def test_get_run_summary(test_engine, clean_test_db):
    execution_date = date(2026, 11, 25)

    with test_engine.begin() as connection:
        run_id = connection.execute(
            text("""
            INSERT INTO ra_intelligence.ra_control_run (
                control_code, execution_date, status
            )
            VALUES (
                'AAA_BILLING', :execution_date, 'SUCCESS'
            )
            RETURNING id
            """),
            {"execution_date": execution_date}
        ).scalar_one()

        connection.execute(
            text("""
            INSERT INTO ra_intelligence.ra_control_result (
                run_id, service_id, usage_date,
                status, severity
            )
            VALUES
                (:run_id, '001', :execution_date, 'CONFORM', 'NONE'),
                (:run_id, '002', :execution_date, 'VOLUME_MISMATCH', 'MEDIUM'),
                (:run_id, '003', :execution_date, 'AAA_ABSENT', 'CRITICAL')
            """),
            {
                "run_id": run_id,
                "execution_date": execution_date
            }
        )

    summary = get_run_summary(
        run_id=run_id,
        db_engine=test_engine
    )

    assert summary["total_records"] == 3
    assert summary["conform_records"] == 1
    assert summary["anomaly_records"] == 2
    assert summary["critical_records"] == 1
    assert summary["medium_records"] == 1
