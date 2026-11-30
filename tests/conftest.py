
import os
import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()


@pytest.fixture(scope="session")
def test_engine():
    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("TEST_DB_USER"),
        password=os.getenv("TEST_DB_PASSWORD"),
        host=os.getenv("TEST_DB_HOST", "localhost"),
        port=int(os.getenv("TEST_DB_PORT", "5432")),
        database=os.getenv("TEST_DB_NAME", "ra_intelligence_test")
    )

    engine = create_engine(database_url, pool_pre_ping=True)

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    yield engine

    engine.dispose()


@pytest.fixture
def db_connection(test_engine):
    with test_engine.begin() as connection:
        yield connection

@pytest.fixture
def clean_test_db(test_engine):
    with test_engine.begin() as connection:
        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if database_name != "ra_intelligence_test":
            raise RuntimeError(
                f"Database interdite pour les tests : {database_name}"
            )

        connection.execute(text("""
            TRUNCATE TABLE
                ra_intelligence.ingestion_file,
                ra_intelligence.ra_control_result,
                ra_intelligence.ra_control_run,
                ra_intelligence.stg_aaa_usage,
                ra_intelligence.stg_billing_usage
            RESTART IDENTITY CASCADE
        """))

    yield