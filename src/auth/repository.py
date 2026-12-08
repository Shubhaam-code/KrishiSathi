"""Database repository for user authentication."""

import sqlite3
from contextlib import contextmanager
from uuid import uuid4

from src.auth.schemas import UserRole
from src.core.config import get_settings


class UserAlreadyExistsError(Exception):
    """Raised when a username already exists."""


@contextmanager
def get_connection():
    """Open and safely close a database connection."""
    connection = sqlite3.connect(
        get_settings().data_store_path
    )
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_users_table() -> None:
    """Create the users table if it does not exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'farmer'
                    CHECK (role IN ('farmer', 'admin')),
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def create_user(
    username: str,
    password_hash: str,
) -> dict:
    """Create a new user with the default farmer role."""
    initialize_users_table()

    user_id = str(uuid4())

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO users
                (id, username, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    username,
                    password_hash,
                    UserRole.FARMER.value,
                ),
            )
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise UserAlreadyExistsError(
                "Username already exists."
            ) from exc
        raise

    return {
        "id": user_id,
        "username": username,
        "role": UserRole.FARMER.value,
    }


def get_user_by_username(username: str) -> dict | None:
    """Find a user by username."""
    initialize_users_table()

    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

    return dict(user) if user else None


def get_user_by_id(user_id: str) -> dict | None:
    """Find a user by unique ID."""
    initialize_users_table()

    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

    return dict(user) if user else None