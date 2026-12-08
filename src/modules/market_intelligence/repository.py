"""SQLite persistence for market price observations."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Iterator

from src.core.config import get_settings
from src.modules.market_intelligence.schemas import MarketPriceCreate, MarketPriceRecord


class MarketPriceRepository:
    """Store and query historical mandi prices in SQLite."""

    def __init__(self, database_path: str | None = None) -> None:
        self.database_path = database_path or get_settings().data_store_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        path = Path(self.database_path)
        if path.parent != Path("."):
            path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("BEGIN")
            self._ensure_schema(connection)
            connection.commit()
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _create_market_prices_table(db: sqlite3.Connection) -> None:
        db.execute(
            """CREATE TABLE IF NOT EXISTS market_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop TEXT NOT NULL COLLATE NOCASE,
                mandi TEXT NOT NULL,
                district TEXT NOT NULL COLLATE NOCASE,
                state TEXT NOT NULL COLLATE NOCASE,
                market_date TEXT NOT NULL,
                min_price REAL CHECK(min_price IS NULL OR min_price >= 0),
                max_price REAL CHECK(max_price IS NULL OR max_price >= 0),
                modal_price REAL NOT NULL CHECK(modal_price >= 0),
                unit TEXT NOT NULL,
                source TEXT NOT NULL,
                imported_at TEXT NOT NULL,
                CHECK(min_price IS NULL OR max_price IS NULL OR min_price <= max_price),
                CHECK(min_price IS NULL OR modal_price >= min_price),
                CHECK(max_price IS NULL OR modal_price <= max_price)
            )"""
        )

    @classmethod
    def _ensure_schema(cls, db: sqlite3.Connection) -> None:
        exists = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_prices'"
        ).fetchone()
        if exists:
            columns = {
                row["name"]: row["notnull"]
                for row in db.execute("PRAGMA table_info(market_prices)").fetchall()
            }
            if (
                "market_date" not in columns
                or "imported_at" not in columns
                or columns.get("min_price")
                or columns.get("max_price")
            ):
                # Upgrade old schemas in place, keeping old observation dates and
                # deriving their first imported_at from the prior created_at value.
                db.execute("DROP INDEX IF EXISTS idx_market_prices_crop_date")
                db.execute("DROP INDEX IF EXISTS uq_market_prices_observation")
                db.execute("ALTER TABLE market_prices RENAME TO market_prices_legacy")
                cls._create_market_prices_table(db)
                date_column = "market_date" if "market_date" in columns else "observation_date"
                import_column = "imported_at" if "imported_at" in columns else "created_at"
                db.execute(
                    f"""INSERT INTO market_prices
                    (id,crop,mandi,district,state,market_date,min_price,max_price,
                     modal_price,unit,source,imported_at)
                    SELECT id,crop,mandi,district,state,{date_column},min_price,max_price,
                     modal_price,unit,source,{import_column} FROM market_prices_legacy"""
                )
                db.execute("DROP TABLE market_prices_legacy")
        else:
            cls._create_market_prices_table(db)

        # Keep the newest copy if a previous retry stored the same source row twice.
        db.execute(
            """DELETE FROM market_prices WHERE id NOT IN (
                SELECT MAX(id) FROM market_prices
                GROUP BY crop,mandi,state,district,market_date,source
            )"""
        )
        db.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS uq_market_prices_observation "
            "ON market_prices(crop,mandi,state,district,market_date,source)"
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_market_prices_crop_date "
            "ON market_prices(crop, market_date)"
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS market_imports (
                crop TEXT NOT NULL COLLATE NOCASE,
                state TEXT NOT NULL COLLATE NOCASE,
                market_date TEXT NOT NULL,
                last_success_at TEXT,
                last_attempt_at TEXT NOT NULL,
                record_count INTEGER NOT NULL DEFAULT 0,
                last_error TEXT,
                PRIMARY KEY(crop,state,market_date)
            )"""
        )

    @staticmethod
    def _record(row: sqlite3.Row) -> MarketPriceRecord:
        return MarketPriceRecord(
            id=row["id"], crop=row["crop"], mandi=row["mandi"], district=row["district"],
            state=row["state"], market_date=row["market_date"], min_price=row["min_price"],
            max_price=row["max_price"], modal_price=row["modal_price"], unit=row["unit"],
            source=row["source"], imported_at=row["imported_at"],
        )

    @staticmethod
    def _upsert(
        db: sqlite3.Connection, price: MarketPriceCreate, imported_at: datetime
    ) -> MarketPriceRecord:
        values = (
            price.crop.strip(), price.mandi.strip(), price.district.strip(), price.state.strip(),
            price.market_date.isoformat(), price.min_price, price.max_price, price.modal_price,
            price.unit, price.source, imported_at.isoformat(),
        )
        db.execute(
                """INSERT INTO market_prices
                (crop,mandi,district,state,market_date,min_price,max_price,modal_price,unit,source,imported_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(crop,mandi,state,district,market_date,source) DO UPDATE SET
                min_price=excluded.min_price,max_price=excluded.max_price,
                modal_price=excluded.modal_price,unit=excluded.unit,imported_at=excluded.imported_at""",
                values,
            )
        row = db.execute(
            """SELECT * FROM market_prices WHERE crop=? AND mandi=? AND state=?
            AND district=? AND market_date=? AND source=?""",
            (values[0], values[1], values[3], values[2], values[4], values[9]),
        ).fetchone()
        return MarketPriceRepository._record(row)

    def create(
        self, price: MarketPriceCreate, imported_at: datetime | None = None
    ) -> MarketPriceRecord:
        timestamp = imported_at or datetime.now(timezone.utc)
        with self._connect() as db:
            return self._upsert(db, price, timestamp)

    def save_import(
        self, crop: str, state: str, market_date: date, prices: list[MarketPriceCreate],
        imported_at: datetime,
    ) -> list[MarketPriceRecord]:
        with self._connect() as db:
            records = [self._upsert(db, price, imported_at) for price in prices]
            db.execute(
                """INSERT INTO market_imports
                (crop,state,market_date,last_success_at,last_attempt_at,record_count,last_error)
                VALUES (?,?,?,?,?,?,NULL)
                ON CONFLICT(crop,state,market_date) DO UPDATE SET
                last_success_at=excluded.last_success_at,last_attempt_at=excluded.last_attempt_at,
                record_count=excluded.record_count,last_error=NULL""",
                (crop.strip(), state.strip(), market_date.isoformat(), imported_at.isoformat(),
                 imported_at.isoformat(), len(records)),
            )
        return records

    def record_import_failure(
        self, crop: str, state: str, market_date: date, attempted_at: datetime, error: str
    ) -> None:
        with self._connect() as db:
            db.execute(
                """INSERT INTO market_imports
                (crop,state,market_date,last_success_at,last_attempt_at,record_count,last_error)
                VALUES (?,?,?,NULL,?,0,?)
                ON CONFLICT(crop,state,market_date) DO UPDATE SET
                last_attempt_at=excluded.last_attempt_at,last_error=excluded.last_error""",
                (crop.strip(), state.strip(), market_date.isoformat(), attempted_at.isoformat(), error),
            )

    def get_import_run(self, crop: str, state: str, market_date: date) -> dict | None:
        with self._connect() as db:
            row = db.execute(
                """SELECT * FROM market_imports
                WHERE crop=? AND state=? AND market_date=?""",
                (crop.strip(), state.strip(), market_date.isoformat()),
            ).fetchone()
        return dict(row) if row else None

    def latest_market_date(
        self, crop: str, state: str, district: str | None = None
    ) -> date | None:
        clauses = ["crop=?", "state=?"]
        values = [crop.strip(), state.strip()]
        if district:
            clauses.append("district=?")
            values.append(district.strip())
        with self._connect() as db:
            row = db.execute(
                "SELECT MAX(market_date) AS latest FROM market_prices WHERE " + " AND ".join(clauses),
                values,
            ).fetchone()
        return date.fromisoformat(row["latest"]) if row and row["latest"] else None

    def list_prices(
        self,
        crop: str,
        district: str | None = None,
        state: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
    ) -> list[MarketPriceRecord]:
        clauses = ["crop = ?"]
        values: list[str] = [crop.strip()]
        for column, value in (("district", district), ("state", state)):
            if value:
                clauses.append(f"{column} = ?")
                values.append(value.strip())
        if from_date:
            clauses.append("market_date >= ?")
            values.append(from_date)
        if to_date:
            clauses.append("market_date <= ?")
            values.append(to_date)
        query = "SELECT * FROM market_prices WHERE " + " AND ".join(clauses)
        query += " ORDER BY market_date, mandi COLLATE NOCASE, id"
        with self._connect() as db:
            rows = db.execute(query, values).fetchall()
        return [self._record(row) for row in rows]
