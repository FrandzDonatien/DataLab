
from sqlalchemy import text


def test_database_connection(test_engine):
    with test_engine.connect() as connection:
        result = connection.execute(
            text("SELECT CURRENT_DATABASE()")
        ).scalar_one()

    assert result == "ra_intelligence_test"


def test_required_tables_exist(test_engine):
    required_tables = {
        "stg_aaa_usage",
        "stg_billing_usage",
        "ra_control_run",
        "ra_control_result"
    }

    with test_engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'ra_intelligence'
            """)
        )

        existing_tables = {row[0] for row in result}

    assert required_tables.issubset(existing_tables)
