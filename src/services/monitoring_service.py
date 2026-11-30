
from sqlalchemy import text

from src.core.database import engine
from src.core.logger import logger


def get_control_runs(execution_date=None, db_engine=None):
    db_engine = db_engine or engine

    logger.info(
        "Monitoring history requested | Execution date: %s",
        execution_date
    )

    query = text("""
        SELECT
            id,
            control_code,
            execution_date,
            status,
            total_records,
            conform_records,
            anomaly_records,
            started_at,
            finished_at
        FROM ra_intelligence.ra_control_run
        WHERE (:execution_date IS NULL
               OR execution_date = :execution_date)
        ORDER BY started_at DESC
    """)

    try:
        with db_engine.connect() as connection:
            rows = connection.execute(
                query,
                {"execution_date": execution_date}
            ).mappings().all()

        logger.info(
            "Monitoring history retrieved | Records: %s",
            len(rows)
        )

        return [dict(row) for row in rows]

    except Exception:
        logger.exception(
            "Failed to retrieve control history | Date: %s",
            execution_date
        )
        raise


def get_run_anomalies(run_id, severity=None, db_engine=None):
    db_engine = db_engine or engine

    logger.info(
        "Anomaly consultation requested | Run ID: %s | Severity: %s",
        run_id,
        severity or "ALL"
    )

    query = text("""
        SELECT
            id,
            run_id,
            service_id,
            usage_date,
            aaa_volume_mb,
            billing_volume_mb,
            volume_difference_mb,
            aaa_record_count,
            billing_record_count,
            status,
            severity,
            created_at
        FROM ra_intelligence.ra_control_result
        WHERE run_id = :run_id
          AND status <> 'CONFORM'
          AND (
                CAST(:severity AS VARCHAR) IS NULL
                OR severity = CAST(:severity AS VARCHAR)
            )
        ORDER BY
            CASE severity
                WHEN 'CRITICAL' THEN 1
                WHEN 'HIGH' THEN 2
                WHEN 'MEDIUM' THEN 3
                WHEN 'LOW' THEN 4
                ELSE 5
            END,
            ABS(volume_difference_mb) DESC NULLS LAST
    """)

    try:
        with db_engine.connect() as connection:
            rows = connection.execute(
                query,
                {
                    "run_id": run_id,
                    "severity": severity
                }
            ).mappings().all()

        logger.info(
            "Anomalies retrieved | Run ID: %s | Severity: %s | Count: %s",
            run_id,
            severity or "ALL",
            len(rows)
        )

        return [dict(row) for row in rows]

    except Exception:
        logger.exception(
            "Failed to retrieve anomalies | Run ID: %s | Severity: %s",
            run_id,
            severity
        )
        raise


def get_run_summary(run_id, db_engine=None):
    db_engine = db_engine or engine

    logger.info(
        "Control summary requested | Run ID: %s",
        run_id
    )

    query = text("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(*) FILTER (
                WHERE status = 'CONFORM'
            ) AS conform_records,
            COUNT(*) FILTER (
                WHERE status <> 'CONFORM'
            ) AS anomaly_records,
            COUNT(*) FILTER (
                WHERE severity = 'CRITICAL'
            ) AS critical_records,
            COUNT(*) FILTER (
                WHERE severity = 'HIGH'
            ) AS high_records,
            COUNT(*) FILTER (
                WHERE severity = 'MEDIUM'
            ) AS medium_records,
            COUNT(*) FILTER (
                WHERE severity = 'LOW'
            ) AS low_records
        FROM ra_intelligence.ra_control_result
        WHERE run_id = :run_id
    """)

    try:
        with db_engine.connect() as connection:
            row = connection.execute(
                query,
                {"run_id": run_id}
            ).mappings().one()

        summary = dict(row)

        logger.info(
            "Control summary retrieved | Run ID: %s | Total: %s | Anomalies: %s | Critical: %s",
            run_id,
            summary["total_records"],
            summary["anomaly_records"],
            summary["critical_records"]
        )

        return summary

    except Exception:
        logger.exception(
            "Failed to retrieve control summary | Run ID: %s",
            run_id
        )
        raise
