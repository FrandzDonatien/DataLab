
from pathlib import Path

from src.services.ingestion_service import run_ingestion
from src.controls.aaa_billing_control import run_aaa_billing_control


def run_control_pipeline(
    aaa_file,
    billing_file,
    execution_date,
    tolerance_mb=1,
    db_engine=None
):
    results = {
        "execution_date": str(execution_date),
        "ingestion": {},
        "control": None,
        "status": "FAILED"
    }

    # 1. Ingestion AAA
    aaa_result = run_ingestion(
        file_path=Path(aaa_file),
        source_type="aaa",
        db_engine=db_engine
    )
    results["ingestion"]["aaa"] = aaa_result

    # 2. Ingestion Billing
    billing_result = run_ingestion(
        file_path=Path(billing_file),
        source_type="billing",
        db_engine=db_engine
    )
    results["ingestion"]["billing"] = billing_result

    # 3. Vérification des ingestions
    allowed_statuses = {"SUCCESS", "ALREADY_IMPORTED"}

    if (
        aaa_result["status"] not in allowed_statuses
        or billing_result["status"] not in allowed_statuses
    ):
        raise RuntimeError("Data ingestion failed")

    # 4. Exécution du contrôle
    control_result = run_aaa_billing_control(
        execution_date=execution_date,
        tolerance_mb=tolerance_mb,
        db_engine=db_engine
    )

    results["control"] = {
    "run_id": control_result["run_id"],
    "total_records": control_result["total"],
    "conform_records": control_result["conform"],
    "anomaly_records": control_result["anomalies"],
    "status": control_result["status"]
}

    results["status"] = "SUCCESS"

    return results
