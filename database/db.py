import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "pricing.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection():
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create database tables using the SQL schema."""

    connection = get_connection()

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        connection.executescript(schema)

        connection.commit()

    finally:
        connection.close()