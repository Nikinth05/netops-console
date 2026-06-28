import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    POSTGRES_USER = os.getenv("POSTGRES_USER", "netops")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "netops")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "netops")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    DEVICE_HOST = os.getenv("DEVICE_HOST", "")
    DEVICE_USERNAME = os.getenv("DEVICE_USERNAME", "")
    DEVICE_PASSWORD = os.getenv("DEVICE_PASSWORD", "")
    DEVICE_PORT = int(os.getenv("DEVICE_PORT", "22"))

    POLL_INTERVAL_MINUTES = int(os.getenv("POLL_INTERVAL_MINUTES", "5"))
    BACKUP_INTERVAL_HOURS = int(os.getenv("BACKUP_INTERVAL_HOURS", "24"))
