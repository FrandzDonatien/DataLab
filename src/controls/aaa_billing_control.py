
from sqlalchemy import text

from src.core.database import engine
from src.controls.rules import classify_status, classify_severity
from src.core.logger import logger


def run_aaa_billing_control(execution_date, tolerance_mb=1, db_engine=None):
    """
    Exécute le contrôle de réconciliation AAA vs Billing.
    """

    db_engine = db_engine or engine
    run_id = None

    logger.info(
        "AAA_BILLING control started | Date: %s | Tolerance: %s MB",
        execution_date,
        tolerance_mb
    )

    try:
        # 1. Création de l'exécution
        with db_engine.begin() as connection:
            run_id = connection.execute(
                text("""
                    INSERT INTO ra_intelligence.ra_control_run (
                        control_code,
                        execution_date,
                        status
                    )
                    VALUES (
                        'AAA_BILLING',
                        :execution_date,
                        'RUNNING'
                    )
                    RETURNING id
                """),
                {"execution_date": execution_date}
            ).scalar_one()

        logger.info("Control run created | Run ID: %s", run_id)

        # 2. Récupération et comparaison des données AAA / Billing
        with db_engine.begin() as connection:

            results = connection.execute(
                text("""
                    WITH aaa AS (
                        SELECT
                            service_id,
                            usage_date,
                            SUM(volume_mb) AS aaa_volume_mb,
                            COUNT(*) AS aaa_record_count
                        FROM ra_intelligence.stg_aaa_usage
                        WHERE usage_date = :execution_date
                        GROUP BY service_id, usage_date
                    ),

                    billing AS (
                        SELECT
                            service_id,
                            usage_date,
                            SUM(volume_mb) AS billing_volume_mb,
                            COUNT(*) AS billing_record_count
                        FROM ra_intelligence.stg_billing_usage
                        WHERE usage_date = :execution_date
                        GROUP BY service_id, usage_date
                    )

                    SELECT
                        COALESCE(a.service_id, b.service_id) AS service_id,
                        COALESCE(a.usage_date, b.usage_date) AS usage_date,
                        a.aaa_volume_mb,
                        b.billing_volume_mb,

                        COALESCE(a.aaa_volume_mb, 0)
                            - COALESCE(b.billing_volume_mb, 0)
                            AS volume_difference_mb,

                        COALESCE(a.aaa_record_count, 0)
                            AS aaa_record_count,

                        COALESCE(b.billing_record_count, 0)
                            AS billing_record_count

                    FROM aaa a

                    FULL OUTER JOIN billing b
                        ON a.service_id = b.service_id
                        AND a.usage_date = b.usage_date
                """),
                {"execution_date": execution_date}
            ).mappings().all()

            logger.info(
                "Data comparison completed | Run ID: %s | Services: %s",
                run_id,
                len(results)
            )

            # 3. Classification des statuts
            results = [
                {
                    **dict(row),
                    "status": classify_status(
                        aaa_volume=row["aaa_volume_mb"],
                        billing_volume=row["billing_volume_mb"],
                        aaa_record_count=row["aaa_record_count"],
                        billing_record_count=row["billing_record_count"],
                        tolerance_mb=tolerance_mb
                    )
                }
                for row in results
            ]

            # 4. Classification de la criticité
            for row in results:
                row["severity"] = classify_severity(
                    status=row["status"],
                    volume_difference_mb=row["volume_difference_mb"]
                )

            # 5. Agrégation des statuts et criticités
            status_counts = {}
            severity_counts = {}

            for row in results:
                status_counts[row["status"]] = (
                    status_counts.get(row["status"], 0) + 1
                )
                severity_counts[row["severity"]] = (
                    severity_counts.get(row["severity"], 0) + 1
                )

            logger.info(
                "Classification completed | Run ID: %s | Statuses: %s | Severities: %s",
                run_id,
                status_counts,
                severity_counts
            )

            # 6. Enregistrement des résultats
            for row in results:
                connection.execute(
                    text("""
                        INSERT INTO ra_intelligence.ra_control_result (
                            run_id,
                            service_id,
                            usage_date,
                            aaa_volume_mb,
                            billing_volume_mb,
                            volume_difference_mb,
                            status,
                            aaa_record_count,
                            billing_record_count,
                            severity
                        )
                        VALUES (
                            :run_id,
                            :service_id,
                            :usage_date,
                            :aaa_volume_mb,
                            :billing_volume_mb,
                            :volume_difference_mb,
                            :status,
                            :aaa_record_count,
                            :billing_record_count,
                            :severity
                        )
                    """),
                    {
                        "run_id": run_id,
                        **row
                    }
                )

            # 7. Calcul des indicateurs
            total = len(results)

            anomalies = sum(
                1 for row in results
                if row["status"] != "CONFORM"
            )

            conform = total - anomalies

            # 8. Mise à jour de l'exécution
            connection.execute(
                text("""
                    UPDATE ra_intelligence.ra_control_run
                    SET
                        status = 'SUCCESS',
                        total_records = :total,
                        conform_records = :conform,
                        anomaly_records = :anomalies,
                        finished_at = CURRENT_TIMESTAMP
                    WHERE id = :run_id
                """),
                {
                    "total": total,
                    "conform": conform,
                    "anomalies": anomalies,
                    "run_id": run_id
                }
            )

        logger.info(
            "AAA_BILLING control completed | Run ID: %s | Total: %s | Conform: %s | Anomalies: %s",
            run_id,
            total,
            conform,
            anomalies
        )

        return {
            "run_id": run_id,
            "total": total,
            "conform": conform,
            "anomalies": anomalies,
            "status": "SUCCESS"
        }

    except Exception as error:

        logger.exception(
            "AAA_BILLING control failed | Run ID: %s | Date: %s",
            run_id,
            execution_date
        )

        # Enregistrement de l'échec
        if run_id is not None:
            try:
                with db_engine.begin() as connection:
                    connection.execute(
                        text("""
                            UPDATE ra_intelligence.ra_control_run
                            SET
                                status = 'FAILED',
                                error_message = :error,
                                finished_at = CURRENT_TIMESTAMP
                            WHERE id = :run_id
                        """),
                        {
                            "run_id": run_id,
                            "error": str(error)
                        }
                    )
            except Exception:
                logger.exception(
                    "Failed to update control run status | Run ID: %s",
                    run_id
                )

        raise

