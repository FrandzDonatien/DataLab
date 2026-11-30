
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.core.config import settings

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False
)

def get_connection():
    return engine.connect()

def test_connection():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT version(), CURRENT_DATABASE()")
        )

        return result.fetchone()