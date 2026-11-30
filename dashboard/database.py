
from sqlalchemy import create_engine
from src.core.database import DATABASE_URL

dashboard_engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=3,
    max_overflow=5,
    echo=False
)


def get_dashboard_connection():
    return dashboard_engine.connect()
