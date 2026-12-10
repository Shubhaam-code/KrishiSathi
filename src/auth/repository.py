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
    """Create or safely migrate the SQLite auth table to include buyer accounts."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'farmer'
                    CHECK (role IN ('farmer', 'buyer', 'admin')),
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        table = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'users'"
        ).fetchone()
        if table and "'buyer'" not in (table["sql"] or "").casefold():
            # The old CHECK constraint cannot be altered in place in SQLite.
            # Rebuild transactionally and copy every existing auth record unchanged.
            connection.execute(
                """
                CREATE TABLE users_with_buyer (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'farmer'
                        CHECK (role IN ('farmer', 'buyer', 'admin')),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """INSERT INTO users_with_buyer (id, username, password_hash, role, created_at)
                   SELECT id, username, password_hash, role, created_at FROM users"""
            )
            connection.execute("DROP TABLE users")
            connection.execute("ALTER TABLE users_with_buyer RENAME TO users")


def create_user(
    username: str,
    password_hash: str,
    role: UserRole = UserRole.FARMER,
) -> dict:
    """Create a user through the shared authentication store."""
    if role not in (UserRole.FARMER, UserRole.BUYER, UserRole.ADMIN):
        raise ValueError("Unsupported user role.")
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
                    role.value,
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
        "role": role.value,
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


def delete_user_by_id(user_id: str) -> None:
    """Remove an auth record when provisioning its domain account fails."""
    initialize_users_table()
    with get_connection() as connection:
        connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
