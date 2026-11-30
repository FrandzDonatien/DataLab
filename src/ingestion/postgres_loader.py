
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.core.database import engine


TABLES = {
    "aaa": "ra_intelligence.stg_aaa_usage",
    "billing": "ra_intelligence.stg_billing_usage",
}


def load_usage_data(
    df,
    source_file,
    source_type,
    db_engine=None,
    connection=None
):
    if source_type not in TABLES:
        raise ValueError("source_type must be 'aaa' or 'billing'")

    if df.empty:
        return 0

    required_columns = {"service_id", "usage_date", "volume_mb"}
    if not required_columns.issubset(df.columns):
        raise ValueError("Invalid dataframe structure")

    table_name = TABLES[source_type]

    records = df[
        ["service_id", "usage_date", "volume_mb"]
    ].copy()

    records["source_file"] = Path(source_file).name
    data = records.to_dict(orient="records")

    query = text(f"""
        INSERT INTO {table_name} (
            service_id,
            usage_date,
            volume_mb,
            source_file
        )
        VALUES (
            :service_id,
            :usage_date,
            :volume_mb,
            :source_file
        )
    """)

    if connection is not None:
        connection.execute(query, data)
    else:
        db_engine = db_engine or engine
        with db_engine.begin() as conn:
            conn.execute(query, data)

    return len(data)
