
import argparse
import json
from datetime import date

from src.controls.aaa_billing_control import run_aaa_billing_control
from src.services.control_pipeline_service import run_control_pipeline

from sqlalchemy.exc import OperationalError, SQLAlchemyError
from pandas.errors import ParserError

from src.core.logger import logger

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="RA Intelligence - Revenue Assurance Control Platform"
    )

    parser.add_argument(
        "--date",
        required=True,
        type=date.fromisoformat,
        help="Execution date (YYYY-MM-DD)"
    )

    parser.add_argument(
        "--pipeline",
        action="store_true",
        help="Execute the complete ingestion and control pipeline"
    )

    parser.add_argument(
        "--aaa-file",
        help="Path to AAA CSV file"
    )

    parser.add_argument(
        "--billing-file",
        help="Path to Billing CSV file"
    )

    parser.add_argument(
        "--tolerance",
        type=float,
        default=1,
        help="Allowed volume difference in MB (default: 1)"
    )

    return parser.parse_args()

def display_result(result):
    print("\n========== RA INTELLIGENCE ==========")

    print(f"Execution Date : {result['execution_date']}")

    print("\nINGESTION")

    for source, details in result["ingestion"].items():
        print(
            f"{source.upper():<8}: "
            f"{details['status']} "
            f"({details['inserted_records']} inserted)"
        )

    control = result["control"]

    print("\nAAA vs BILLING CONTROL")
    print(f"Run ID          : {control['run_id']}")
    print(f"Total Records   : {control['total_records']}")
    print(f"Conform         : {control['conform_records']}")
    print(f"Anomalies       : {control['anomaly_records']}")

    total = control["total_records"]
    anomalies = control["anomaly_records"]

    anomaly_rate = (anomalies / total * 100) if total else 0

    print(f"Anomaly Rate    : {anomaly_rate:.2f}%")
    print(f"\nPipeline Status : {result['status']}")
    print("=====================================")

def display_error(error):
    print("\n========== RA INTELLIGENCE ==========")
    print("Execution Status : FAILED")

    if isinstance(error, FileNotFoundError):
        print(f"File Error      : {error}")

    elif isinstance(error, OperationalError):
        print("Database Error  : Unable to connect to PostgreSQL.")
        print("Check your database configuration and connection.")

    elif isinstance(error, ParserError):
        print("CSV Error       : Invalid CSV file format.")

    elif isinstance(error, UnicodeDecodeError):
        print("CSV Error       : Unsupported file encoding.")

    elif isinstance(error, ValueError):
        print(f"Validation Error: {error}")

    elif isinstance(error, SQLAlchemyError):
        print("Database Error  : A database operation failed.")

    else:
        print("Unexpected Error: An unexpected error occurred.")
        print(f"Details         : {error}")

    print("=====================================")


def main():
    args = parse_arguments()

    if args.tolerance < 0:
        print("Error: tolerance must be greater than or equal to zero")
        return 1

    if args.pipeline and (not args.aaa_file or not args.billing_file):
        print("Error: --aaa-file and --billing-file are required with --pipeline")
        return 1

    if not args.pipeline and (args.aaa_file or args.billing_file):
        print("Error: CSV files require the --pipeline option")
        return 1

    logger.info(
        "Execution started | Date: %s | Pipeline: %s",
        args.date,
        args.pipeline
    )

    try:
        if args.pipeline:
            result = run_control_pipeline(
                aaa_file=args.aaa_file,
                billing_file=args.billing_file,
                execution_date=args.date,
                tolerance_mb=args.tolerance
            )
            display_result(result)
            logger.info("AAA ingestion: %s", result["ingestion"]["aaa"]["status"])
            logger.info("Billing ingestion: %s", result["ingestion"]["billing"]["status"])

            logger.info(
                "Control completed | Run ID: %s | Total: %s | Conform: %s | Anomalies: %s",
                result["control"]["run_id"],
                result["control"]["total_records"],
                result["control"]["conform_records"],
                result["control"]["anomaly_records"]
            )

        else:
            result = run_aaa_billing_control(
                execution_date=args.date,
                tolerance_mb=args.tolerance
            )
            logger.info("Control completed: %s", result)
            print("\n========== RA INTELLIGENCE ==========")
            print(json.dumps(
                result,
                indent=4,
                default=str,
                ensure_ascii=False
            ))
            print("=====================================")
        logger.info("Execution completed successfully")
        return 0

    except Exception as error:
        logger.exception("Execution failed: %s", error)
        display_error(error)
        logger.info("Execution completed successfully")
        return 1


if __name__ == "__main__":
    main()
