
import hashlib
from pathlib import Path

from sqlalchemy import text

from src.core.database import engine
from src.ingestion.csv_reader import read_usage_csv
from src.ingestion.data_preparation import prepare_usage_data
from src.ingestion.postgres_loader import load_usage_data
from src.core.logger import logger


def run_ingestion(file_path, source_type, db_engine=None):
    file_path = Path(file_path)

    if source_type not in ("aaa", "billing"):
        raise ValueError("source_type must be 'aaa' or 'billing'")

    logger.info(
        "Ingestion started | Source: %s | File: %s",
        source_type.upper(),
        file_path.name
    )

    if not file_path.is_file():
        logger.error("File not found | Path: %s", file_path)
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        # Identification du fichier par son contenu
        file_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()

        logger.info(
            "File identified | Source: %s | SHA256: %s",
            source_type.upper(),
            file_hash
        )

        # Lecture et préparation
        raw_data = read_usage_csv(file_path)
        prepared_data, rejected_data, summary = prepare_usage_data(raw_data)

        logger.info(
            "Data preparation completed | Source: %s | Total: %s | Accepted: %s | Rejected: %s | Duplicates: %s",
            source_type.upper(),
            summary["total_input"],
            summary["accepted_records"],
            summary["rejected_records"],
            summary["duplicate_records"]
        )

        db_engine = db_engine or engine

        # Enregistrement et chargement dans une transaction unique
        with db_engine.begin() as connection:

            registration = connection.execute(text("""
                INSERT INTO ra_intelligence.ingestion_file (
                    source_type,
                    source_file,
                    file_hash,
                    total_records,
                    accepted_records,
                    rejected_records,
                    status
                )
                VALUES (
                    :source_type,
                    :source_file,
                    :file_hash,
                    :total_records,
                    :accepted_records,
                    :rejected_records,
                    'PROCESSING'
                )
                ON CONFLICT (source_type, file_hash)
                DO NOTHING
                RETURNING id
            """), {
                "source_type": source_type,
                "source_file": file_path.name,
                "file_hash": file_hash,
                "total_records": summary["total_input"],
                "accepted_records": summary["accepted_records"],
                "rejected_records": summary["rejected_records"]
            })

            registration_id = registration.scalar_one_or_none()

            # Fichier déjà importé
            if registration_id is None:
                logger.warning(
                    "Duplicate import prevented | Source: %s | File: %s",
                    source_type.upper(),
                    file_path.name
                )

                return {
                    "source_type": source_type,
                    "source_file": file_path.name,
                    "status": "ALREADY_IMPORTED",
                    "inserted_records": 0
                }

            logger.info(
                "File registration created | Registration ID: %s",
                registration_id
            )

            # Chargement dans la même transaction
            inserted_records = load_usage_data(
                df=prepared_data,
                source_file=file_path.name,
                source_type=source_type,
                connection=connection
            )

            connection.execute(text("""
                UPDATE ra_intelligence.ingestion_file
                SET inserted_records = :inserted_records,
                    status = 'SUCCESS'
                WHERE id = :registration_id
            """), {
                "inserted_records": inserted_records,
                "registration_id": registration_id
            })

        logger.info(
            "Ingestion completed | Source: %s | Inserted: %s",
            source_type.upper(),
            inserted_records
        )

        return {
            "source_type": source_type,
            "source_file": file_path.name,
            "total_input": summary["total_input"],
            "accepted_records": summary["accepted_records"],
            "rejected_records": summary["rejected_records"],
            "duplicate_records": summary["duplicate_records"],
            "inserted_records": inserted_records,
            "status": "SUCCESS"
        }

    except Exception:
        logger.exception(
            "Ingestion failed | Source: %s | File: %s",
            source_type.upper(),
            file_path.name
        )
        raise

