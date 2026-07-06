from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Mapping

from engineering_leadership_simulator.auth import generate_public_code

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # pragma: no cover - handled by install/runtime configuration
    psycopg = None
    dict_row = None


def get_database_url() -> str | None:
    return os.getenv("ELS_DATABASE_URL")


def get_database_path() -> Path:
    return Path(os.getenv("ELS_DATABASE_PATH", "data/els.db"))


def get_database_backend() -> str:
    return "postgres" if get_database_url() else "sqlite"


@dataclass(frozen=True)
class UserRecord:
    id: int
    email: str | None
    display_name: str
    role: str
    status: str
    auth_type: str
    public_code: str | None
    created_at: str
    last_login_at: str | None


@dataclass(frozen=True)
class GameSessionRecord:
    id: int
    user_id: int
    scenario_key: str
    setup_json: str
    state_json: str
    status: str
    current_turn: int
    created_at: str
    updated_at: str
    last_activity_at: str


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    backend = get_database_backend()
    if backend == "postgres":
        if psycopg is None or dict_row is None:  # pragma: no cover - install/runtime configuration
            raise RuntimeError("psycopg is required when ELS_DATABASE_URL is set")
        connection = psycopg.connect(get_database_url(), row_factory=dict_row)
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()
        return

    database_path = get_database_path()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def _create_tables_sqlite(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'player',
            status TEXT NOT NULL DEFAULT 'active',
            auth_type TEXT NOT NULL DEFAULT 'email',
            public_code TEXT UNIQUE,
            created_at TEXT NOT NULL,
            last_login_at TEXT
        );

        CREATE TABLE IF NOT EXISTS game_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            scenario_key TEXT NOT NULL,
            setup_json TEXT NOT NULL,
            state_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            current_turn INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            last_activity_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS game_turns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            turn_number INTEGER NOT NULL,
            decision_key TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES game_sessions(id)
        );

        CREATE TABLE IF NOT EXISTS email_templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            template_key TEXT NOT NULL UNIQUE,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )


def _create_tables_postgres(connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id BIGSERIAL PRIMARY KEY,
            email TEXT UNIQUE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'player',
            status TEXT NOT NULL DEFAULT 'active',
            auth_type TEXT NOT NULL DEFAULT 'email',
            public_code TEXT UNIQUE,
            created_at TEXT NOT NULL,
            last_login_at TEXT
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS game_sessions (
            id BIGSERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL REFERENCES users(id),
            scenario_key TEXT NOT NULL,
            setup_json TEXT NOT NULL,
            state_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            current_turn INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            last_activity_at TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS game_turns (
            id BIGSERIAL PRIMARY KEY,
            session_id BIGINT NOT NULL REFERENCES game_sessions(id),
            turn_number INTEGER NOT NULL,
            decision_key TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS email_templates (
            id BIGSERIAL PRIMARY KEY,
            template_key TEXT NOT NULL UNIQUE,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )


def init_db() -> None:
    backend = get_database_backend()
    last_error: Exception | None = None
    for attempt in range(10):
        try:
            with get_connection() as connection:
                if backend == "postgres":
                    _create_tables_postgres(connection)
                else:
                    _create_tables_sqlite(connection)
            return
        except Exception as exc:
            last_error = exc
            if backend == "postgres" and attempt < 9:
                time.sleep(1)
                continue
            raise
    if last_error is not None:
        raise last_error


def row_to_user(row: Mapping[str, object]) -> UserRecord:
    return UserRecord(
        id=row["id"],
        email=row["email"],
        display_name=row["display_name"],
        role=row["role"],
        status=row["status"],
        auth_type=row["auth_type"],
        public_code=row["public_code"],
        created_at=row["created_at"],
        last_login_at=row["last_login_at"],
    )


def row_to_session(row: Mapping[str, object]) -> GameSessionRecord:
    return GameSessionRecord(
        id=row["id"],
        user_id=row["user_id"],
        scenario_key=row["scenario_key"],
        setup_json=row["setup_json"],
        state_json=row["state_json"],
        status=row["status"],
        current_turn=row["current_turn"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        last_activity_at=row["last_activity_at"],
    )


def row_to_dict(row: Mapping[str, object]) -> dict[str, object]:
    return {key: row[key] for key in row.keys()}


def _insert_user_and_return_id(
    connection,
    *,
    email: str | None,
    display_name: str,
    password_hash: str,
    role: str,
    auth_type: str,
    public_code: str | None,
    created_at: str,
) -> int:
    backend = get_database_backend()
    if backend == "postgres":
        row = connection.execute(
            """
            INSERT INTO users (email, display_name, password_hash, role, status, auth_type, public_code, created_at)
            VALUES (%s, %s, %s, %s, 'active', %s, %s, %s)
            RETURNING id
            """,
            (email, display_name, password_hash, role, auth_type, public_code, created_at),
        ).fetchone()
        return int(row["id"])

    cursor = connection.execute(
        """
        INSERT INTO users (email, display_name, password_hash, role, status, auth_type, public_code, created_at)
        VALUES (?, ?, ?, ?, 'active', ?, ?, ?)
        """,
        (email, display_name, password_hash, role, auth_type, public_code, created_at),
    )
    return int(cursor.lastrowid)


def create_user(
    *,
    email: str | None,
    display_name: str,
    password_hash: str,
    role: str = "player",
    auth_type: str = "email",
    public_code: str | None = None,
) -> UserRecord:
    created_at = utcnow()
    resolved_public_code = public_code or generate_public_code()
    backend = get_database_backend()
    with get_connection() as connection:
        user_id = _insert_user_and_return_id(
            connection,
            email=email,
            display_name=display_name,
            password_hash=password_hash,
            role=role,
            auth_type=auth_type,
            public_code=resolved_public_code,
            created_at=created_at,
        )
        row = connection.execute(
            "SELECT * FROM users WHERE id = %s" if backend == "postgres" else "SELECT * FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return row_to_user(row)


def update_user_status(user_id: int, status: str) -> None:
    with get_connection() as connection:
        if get_database_backend() == "postgres":
            connection.execute("UPDATE users SET status = %s WHERE id = %s", (status, user_id))
        else:
            connection.execute("UPDATE users SET status = ? WHERE id = ?", (status, user_id))


def update_user_last_login(user_id: int) -> None:
    with get_connection() as connection:
        if get_database_backend() == "postgres":
            connection.execute("UPDATE users SET last_login_at = %s WHERE id = %s", (utcnow(), user_id))
        else:
            connection.execute("UPDATE users SET last_login_at = ? WHERE id = ?", (utcnow(), user_id))


def get_user_by_id(user_id: int) -> UserRecord | None:
    with get_connection() as connection:
        query = "SELECT * FROM users WHERE id = %s" if get_database_backend() == "postgres" else "SELECT * FROM users WHERE id = ?"
        row = connection.execute(query, (user_id,)).fetchone()
        return row_to_user(row) if row else None


def get_user_password_hash(user_id: int) -> str | None:
    with get_connection() as connection:
        query = "SELECT password_hash FROM users WHERE id = %s" if get_database_backend() == "postgres" else "SELECT password_hash FROM users WHERE id = ?"
        row = connection.execute(query, (user_id,)).fetchone()
        return row["password_hash"] if row else None


def get_user_by_email(email: str) -> UserRecord | None:
    with get_connection() as connection:
        query = (
            "SELECT * FROM users WHERE lower(email) = lower(%s)"
            if get_database_backend() == "postgres"
            else "SELECT * FROM users WHERE lower(email) = lower(?)"
        )
        row = connection.execute(query, (email,)).fetchone()
        return row_to_user(row) if row else None


def get_user_by_public_code(public_code: str) -> UserRecord | None:
    with get_connection() as connection:
        query = "SELECT * FROM users WHERE public_code = %s" if get_database_backend() == "postgres" else "SELECT * FROM users WHERE public_code = ?"
        row = connection.execute(query, (public_code,)).fetchone()
        return row_to_user(row) if row else None


def ensure_admin_user(*, email: str, password_hash: str) -> UserRecord:
    existing = get_user_by_email(email)
    if existing:
        with get_connection() as connection:
            query = (
                "UPDATE users SET role = 'admin', auth_type = 'email', status = 'active', password_hash = %s WHERE id = %s"
                if get_database_backend() == "postgres"
                else "UPDATE users SET role = 'admin', auth_type = 'email', status = 'active', password_hash = ? WHERE id = ?"
            )
            connection.execute(query, (password_hash, existing.id))
        return get_user_by_id(existing.id)
    return create_user(email=email, display_name="Admin", password_hash=password_hash, role="admin", auth_type="email")


def list_users() -> list[UserRecord]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM users ORDER BY created_at DESC, id DESC").fetchall()
        return [row_to_user(row) for row in rows]


def create_game_session(
    *,
    user_id: int,
    scenario_key: str,
    setup: dict[str, object],
    state: dict[str, object],
) -> GameSessionRecord:
    stamp = utcnow()
    current_turn = int(state.get("current_turn", 1))
    with get_connection() as connection:
        backend = get_database_backend()
        if backend == "postgres":
            row = connection.execute(
                """
                INSERT INTO game_sessions (
                    user_id, scenario_key, setup_json, state_json, status, current_turn, created_at, updated_at, last_activity_at
                )
                VALUES (%s, %s, %s, %s, 'active', %s, %s, %s, %s)
                RETURNING id
                """,
                (user_id, scenario_key, json.dumps(setup), json.dumps(state), current_turn, stamp, stamp, stamp),
            ).fetchone()
            session_id = int(row["id"])
        else:
            cursor = connection.execute(
                """
                INSERT INTO game_sessions (
                    user_id, scenario_key, setup_json, state_json, status, current_turn, created_at, updated_at, last_activity_at
                )
                VALUES (?, ?, ?, ?, 'active', ?, ?, ?, ?)
                """,
                (user_id, scenario_key, json.dumps(setup), json.dumps(state), current_turn, stamp, stamp, stamp),
            )
            session_id = int(cursor.lastrowid)

        row = connection.execute(
            "SELECT * FROM game_sessions WHERE id = %s" if backend == "postgres" else "SELECT * FROM game_sessions WHERE id = ?",
            (session_id,),
        ).fetchone()
        return row_to_session(row)


def get_session_by_id(session_id: int) -> GameSessionRecord | None:
    with get_connection() as connection:
        query = "SELECT * FROM game_sessions WHERE id = %s" if get_database_backend() == "postgres" else "SELECT * FROM game_sessions WHERE id = ?"
        row = connection.execute(query, (session_id,)).fetchone()
        return row_to_session(row) if row else None


def list_sessions() -> list[GameSessionRecord]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM game_sessions ORDER BY updated_at DESC, id DESC").fetchall()
        return [row_to_session(row) for row in rows]


def list_sessions_for_user(user_id: int) -> list[GameSessionRecord]:
    with get_connection() as connection:
        query = (
            "SELECT * FROM game_sessions WHERE user_id = %s ORDER BY updated_at DESC, id DESC"
            if get_database_backend() == "postgres"
            else "SELECT * FROM game_sessions WHERE user_id = ? ORDER BY updated_at DESC, id DESC"
        )
        rows = connection.execute(query, (user_id,)).fetchall()
        return [row_to_session(row) for row in rows]


def update_session_last_activity(session_id: int) -> None:
    with get_connection() as connection:
        query = (
            "UPDATE game_sessions SET last_activity_at = %s, updated_at = %s WHERE id = %s"
            if get_database_backend() == "postgres"
            else "UPDATE game_sessions SET last_activity_at = ?, updated_at = ? WHERE id = ?"
        )
        connection.execute(query, (utcnow(), utcnow(), session_id))


def save_turn_decision(*, session_id: int, turn_number: int, decision_key: str, payload: dict[str, object]) -> None:
    with get_connection() as connection:
        backend = get_database_backend()
        if backend == "postgres":
            connection.execute(
                """
                INSERT INTO game_turns (session_id, turn_number, decision_key, payload_json, created_at)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (session_id, turn_number, decision_key, json.dumps(payload), utcnow()),
            )
        else:
            connection.execute(
                """
                INSERT INTO game_turns (session_id, turn_number, decision_key, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, turn_number, decision_key, json.dumps(payload), utcnow()),
            )


def update_game_session_state(session_id: int, state: dict[str, object]) -> None:
    current_turn = int(state.get("current_turn", 1))
    stamp = utcnow()
    with get_connection() as connection:
        query = (
            "UPDATE game_sessions SET state_json = %s, current_turn = %s, updated_at = %s, last_activity_at = %s WHERE id = %s"
            if get_database_backend() == "postgres"
            else "UPDATE game_sessions SET state_json = ?, current_turn = ?, updated_at = ?, last_activity_at = ? WHERE id = ?"
        )
        connection.execute(query, (json.dumps(state), current_turn, stamp, stamp, session_id))


def update_game_session_configuration(session_id: int, setup: dict[str, object], state: dict[str, object]) -> None:
    current_turn = int(state.get("current_turn", 1))
    status = str(state.get("status", "active"))
    stamp = utcnow()
    with get_connection() as connection:
        query = (
            "UPDATE game_sessions SET setup_json = %s, state_json = %s, status = %s, current_turn = %s, updated_at = %s, last_activity_at = %s WHERE id = %s"
            if get_database_backend() == "postgres"
            else "UPDATE game_sessions SET setup_json = ?, state_json = ?, status = ?, current_turn = ?, updated_at = ?, last_activity_at = ? WHERE id = ?"
        )
        connection.execute(query, (json.dumps(setup), json.dumps(state), status, current_turn, stamp, stamp, session_id))


def delete_game_session(session_id: int) -> None:
    with get_connection() as connection:
        backend = get_database_backend()
        turn_query = "DELETE FROM game_turns WHERE session_id = %s" if backend == "postgres" else "DELETE FROM game_turns WHERE session_id = ?"
        session_query = "DELETE FROM game_sessions WHERE id = %s" if backend == "postgres" else "DELETE FROM game_sessions WHERE id = ?"
        connection.execute(turn_query, (session_id,))
        connection.execute(session_query, (session_id,))


def seed_email_templates(templates: list[tuple[str, str, str]]) -> None:
    backend = get_database_backend()
    with get_connection() as connection:
        for template_key, subject, body in templates:
            if backend == "postgres":
                connection.execute(
                    """
                    INSERT INTO email_templates (template_key, subject, body, created_at)
                    VALUES (%s, %s, %s, COALESCE((SELECT created_at FROM email_templates WHERE template_key = %s), %s))
                    ON CONFLICT (template_key)
                    DO UPDATE SET subject = EXCLUDED.subject, body = EXCLUDED.body
                    """,
                    (template_key, subject, body, template_key, utcnow()),
                )
            else:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO email_templates (template_key, subject, body, created_at)
                    VALUES (?, ?, ?, COALESCE((SELECT created_at FROM email_templates WHERE template_key = ?), ?))
                    """,
                    (template_key, subject, body, template_key, utcnow()),
                )


def list_email_templates() -> list[dict[str, str]]:
    with get_connection() as connection:
        rows = connection.execute("SELECT template_key, subject, body, created_at FROM email_templates ORDER BY template_key").fetchall()
        return [row_to_dict(row) for row in rows]
