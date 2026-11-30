
from datetime import date
from sqlalchemy import text

from src.controls.aaa_billing_control import run_aaa_billing_control
from src.controls.rules import classify_severity

def test_aaa_billing_control_persists_results(test_engine, clean_test_db):
    execution_date = date(2026, 11, 25)

    # Données AAA synthétiques
    aaa_data = [
        {"service_id": "228901001", "usage_date": execution_date, "volume_mb": 500},
        {"service_id": "228901002", "usage_date": execution_date, "volume_mb": 800},
        {"service_id": "228901003", "usage_date": execution_date, "volume_mb": 300},
    ]

    # Données Billing synthétiques
    billing_data = [
        {"service_id": "228901001", "usage_date": execution_date, "volume_mb": 500},
        {"service_id": "228901002", "usage_date": execution_date, "volume_mb": 750},
        {"service_id": "228901004", "usage_date": execution_date, "volume_mb": 250},
    ]

    with test_engine.begin() as connection:
        connection.execute(
            text("""
                INSERT INTO ra_intelligence.stg_aaa_usage
                    (service_id, usage_date, volume_mb)
                VALUES
                    (:service_id, :usage_date, :volume_mb)
            """),
            aaa_data
        )

        connection.execute(
            text("""
                INSERT INTO ra_intelligence.stg_billing_usage
                    (service_id, usage_date, volume_mb)
                VALUES
                    (:service_id, :usage_date, :volume_mb)
            """),
            billing_data
        )

    # Exécution du contrôle sur la base de test
    result = run_aaa_billing_control(
        execution_date=execution_date,
        tolerance_mb=1,
        db_engine=test_engine
    )

    assert result["status"] == "SUCCESS"
    assert result["total"] == 4
    assert result["conform"] == 1
    assert result["anomalies"] == 3

    with test_engine.connect() as connection:
        rows = connection.execute(
            text("""
                SELECT service_id, status, volume_difference_mb
                FROM ra_intelligence.ra_control_result
                WHERE run_id = :run_id
                ORDER BY service_id
            """),
            {"run_id": result["run_id"]}
        ).mappings().all()

        run = connection.execute(
            text("""
                SELECT status, total_records, conform_records, anomaly_records
                FROM ra_intelligence.ra_control_run
                WHERE id = :run_id
            """),
            {"run_id": result["run_id"]}
        ).mappings().one()

        severity_results = connection.execute(
                text("""
                    SELECT service_id, status, severity
                    FROM ra_intelligence.ra_control_result
                    WHERE run_id = :run_id
                    ORDER BY service_id
                """),
                {"run_id": result["run_id"]}
            ).mappings().all()

    statuses = {row["service_id"]: row["status"] for row in rows}

    assert statuses == {
        "228901001": "CONFORM",
        "228901002": "VOLUME_MISMATCH",
        "228901003": "BILLING_ABSENT",
        "228901004": "AAA_ABSENT",
    }

    assert run["status"] == "SUCCESS"
    assert run["total_records"] == 4
    assert run["conform_records"] == 1
    assert run["anomaly_records"] == 3

    mismatch = next(
        row for row in rows
        if row["service_id"] == "228901002"
    )
    assert mismatch["volume_difference_mb"] == 50


    severity_by_service = {
        row["service_id"]: row["severity"]
        for row in severity_results
    }

    assert severity_by_service["228901001"] == "NONE"
    assert severity_by_service["228901002"] == "MEDIUM"
    assert severity_by_service["228901003"] == "CRITICAL"
    assert severity_by_service["228901004"] == "CRITICAL"


def test_conform_severity():
    assert classify_severity("CONFORM", 0) == "NONE"


def test_missing_source_severity():
    assert classify_severity("AAA_ABSENT", 0) == "CRITICAL"
    assert classify_severity("BILLING_ABSENT", 0) == "CRITICAL"


def test_duplicate_severity():
    assert classify_severity("DUPLICATE", 0) == "HIGH"


def test_low_severity():
    assert classify_severity("VOLUME_MISMATCH", 10) == "LOW"


def test_medium_severity():
    assert classify_severity("VOLUME_MISMATCH", 50) == "MEDIUM"


def test_critical_severity():
    assert classify_severity("VOLUME_MISMATCH", 150) == "CRITICAL"