
from sqlalchemy import text

from src.core.database import engine


def get_control_runs():
    """Récupère les dernières exécutions."""
    with engine.connect() as connection:
        runs = connection.execute(text("""
            SELECT
                id,
                execution_date,
                total_records,
                conform_records,
                anomaly_records,
                status,
                started_at
            FROM ra_intelligence.ra_control_run
            ORDER BY started_at DESC
            LIMIT 50
        """)).mappings().all()

    return [dict(row) for row in runs]


def get_dashboard_data(run_id=None, severity=None):
    """Récupère les indicateurs d'une exécution."""

    with engine.connect() as connection:

        if run_id is None:
            latest_run = connection.execute(text("""
                SELECT *
                FROM ra_intelligence.ra_control_run
                ORDER BY started_at DESC
                LIMIT 1
            """)).mappings().first()
        else:
            latest_run = connection.execute(text("""
                SELECT *
                FROM ra_intelligence.ra_control_run
                WHERE id = :run_id
            """), {"run_id": run_id}).mappings().first()

        if not latest_run:
            return None

        run_id = latest_run["id"]

        # Répartition par sévérité
        severity_data = connection.execute(text("""
            SELECT severity, COUNT(*) AS total
            FROM ra_intelligence.ra_control_result
            WHERE run_id = :run_id
            GROUP BY severity
            ORDER BY severity
        """), {"run_id": run_id}).mappings().all()

        # Anomalies avec filtre facultatif
        anomalies = connection.execute(text("""
            SELECT
                service_id,
                aaa_volume_mb,
                billing_volume_mb,
                volume_difference_mb,
                status,
                severity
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
        """), {
            "run_id": run_id,
            "severity": severity
        }).mappings().all()

        history = connection.execute(text("""
            SELECT
                id,
                execution_date,
                total_records,
                conform_records,
                anomaly_records,
                status,
                started_at
            FROM ra_intelligence.ra_control_run
            ORDER BY started_at DESC
            LIMIT 10
        """)).mappings().all()

    return {
        "latest_run": dict(latest_run),
        "severity": [dict(row) for row in severity_data],
        "anomalies": [dict(row) for row in anomalies],
        "history": [dict(row) for row in history]
    }


def get_top_risky_services(limit=10):
    """Classe les services selon leur fréquence d'anomalies."""

    with engine.connect() as connection:
        results = connection.execute(text("""
            SELECT
                service_id,
                COUNT(*) AS anomaly_count,
                COUNT(DISTINCT run_id) AS affected_runs,
                MAX(severity) AS highest_severity
            FROM ra_intelligence.ra_control_result
            WHERE status <> 'CONFORM'
            GROUP BY service_id
            ORDER BY
                anomaly_count DESC,
                affected_runs DESC
            LIMIT :limit
        """), {"limit": limit}).mappings().all()

    return [dict(row) for row in results]


def compare_control_runs(old_run_id, new_run_id):
    """Compare les anomalies entre deux exécutions."""

    if old_run_id == new_run_id:
        raise ValueError("Les deux exécutions doivent être différentes.")

    with engine.connect() as connection:

        # Vérifier que les deux exécutions existent
        runs = connection.execute(text("""
            SELECT id, execution_date, status
            FROM ra_intelligence.ra_control_run
            WHERE id IN (:old_run_id, :new_run_id)
        """), {
            "old_run_id": old_run_id,
            "new_run_id": new_run_id
        }).mappings().all()

        run_map = {run["id"]: dict(run) for run in runs}

        if old_run_id not in run_map or new_run_id not in run_map:
            raise ValueError("Une ou plusieurs exécutions sont introuvables.")

        # Comparaison des services
        results = connection.execute(text("""
            WITH old_data AS (
                SELECT
                    service_id,
                    BOOL_OR(status <> 'CONFORM') AS has_anomaly,
                    COUNT(*) FILTER (
                        WHERE status <> 'CONFORM'
                    ) AS anomaly_count
                FROM ra_intelligence.ra_control_result
                WHERE run_id = :old_run_id
                GROUP BY service_id
            ),
            new_data AS (
                SELECT
                    service_id,
                    BOOL_OR(status <> 'CONFORM') AS has_anomaly,
                    COUNT(*) FILTER (
                        WHERE status <> 'CONFORM'
                    ) AS anomaly_count
                FROM ra_intelligence.ra_control_result
                WHERE run_id = :new_run_id
                GROUP BY service_id
            )
            SELECT
                COALESCE(o.service_id, n.service_id) AS service_id,
                o.has_anomaly AS old_anomaly,
                n.has_anomaly AS new_anomaly,
                COALESCE(o.anomaly_count, 0) AS old_anomaly_count,
                COALESCE(n.anomaly_count, 0) AS new_anomaly_count,
                CASE
                    WHEN o.service_id IS NULL
                        THEN 'NEW_SERVICE'
                    WHEN n.service_id IS NULL
                        THEN 'MISSING_SERVICE'
                    WHEN o.has_anomaly AND NOT n.has_anomaly
                        THEN 'RESOLVED'
                    WHEN NOT o.has_anomaly AND n.has_anomaly
                        THEN 'NEW_ANOMALY'
                    WHEN o.has_anomaly AND n.has_anomaly
                        THEN 'PERSISTENT'
                    ELSE 'CONFORM'
                END AS evolution
            FROM old_data o
            FULL OUTER JOIN new_data n
                ON o.service_id = n.service_id
            ORDER BY evolution, service_id
        """), {
            "old_run_id": old_run_id,
            "new_run_id": new_run_id
        }).mappings().all()

    comparisons = [dict(row) for row in results]

    summary = {}
    for row in comparisons:
        evolution = row["evolution"]
        summary[evolution] = summary.get(evolution, 0) + 1

    return {
        "old_run": run_map[old_run_id],
        "new_run": run_map[new_run_id],
        "summary": summary,
        "comparisons": comparisons
    }
