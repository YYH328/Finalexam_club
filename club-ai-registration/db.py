import sqlite3
from typing import Optional
import config


def get_connection(db_path: str = config.DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = config.DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                club TEXT NOT NULL,
                people_count INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def has_registered(name: str, club: str, db_path: str = config.DB_PATH) -> bool:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT 1 FROM registrations WHERE name = ? AND club = ? LIMIT 1",
            (name, club),
        ).fetchone()
        return row is not None


def get_club_counts(clubs: list[str], db_path: str = config.DB_PATH) -> dict[str, int]:
    counts = {club: 0 for club in clubs}
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT club, COALESCE(SUM(people_count), 0) AS total FROM registrations GROUP BY club"
        ).fetchall()
        for row in rows:
            if row["club"] in counts:
                counts[row["club"]] = int(row["total"])
    return counts


def insert_registration(name: str, club: str, people_count: int, db_path: str = config.DB_PATH) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO registrations (name, club, people_count) VALUES (?, ?, ?)",
            (name, club, people_count),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_registration(reg_id: int, db_path: str = config.DB_PATH) -> Optional[dict]:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT id, name, club, people_count FROM registrations WHERE id = ?",
            (reg_id,),
        ).fetchone()
        return dict(row) if row else None


def delete_registration(reg_id: int, db_path: str = config.DB_PATH) -> bool:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM registrations WHERE id = ?", (reg_id,))
        conn.commit()
        return cur.rowcount > 0