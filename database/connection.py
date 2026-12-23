import logging

import os
from pathlib import Path
from typing import TypedDict

import psycopg
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

REQUIRED_VARIABLES = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")


class ConnectionParams(TypedDict):
    host: str
    port: int
    dbname: str
    user: str
    password: str
    connect_timeout: int


def get_connection_params() -> ConnectionParams:
    """Read and validate PostgreSQL connection parameters from environment variables."""
    missing = [name for name in REQUIRED_VARIABLES if not os.getenv(name)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    raw_port = os.environ["DB_PORT"].strip()
    try:
        port = int(raw_port)
    except ValueError as exc:
        raise ValueError("Invalid DB_PORT environment variable: must be an integer.") from exc

    if port <= 0:
        raise ValueError("DB_PORT must be greater than 0.")

    return {
        "host": os.environ["DB_HOST"],
        "port": port,
        "dbname": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connect_timeout": 5,
    }


def get_connection() -> psycopg.Connection:
    """Open a new PostgreSQL connection using environment configuration."""
    return psycopg.connect(**get_connection_params())


def test_connection() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_database(), version()")
            row = cur.fetchone()

    if row:
        logger.info("Connected as '%s' to database '%s'", row[0], row[1])
        logger.info("PostgreSQL version: %s", row[2])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    test_connection()
