
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:

    APP_NAME = os.getenv("APP_NAME", "RA Intelligence")
    APP_ENV = os.getenv("APP_ENV", "development")

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "ra_intelligence")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

settings = Settings()