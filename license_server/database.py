import sqlite3
import uuid
from datetime import datetime, timedelta
from contextlib import contextmanager
from models import User

DB_PATH = "license.db"


def init_db():
    with _conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT    NOT NULL,
                email       TEXT    NOT NULL UNIQUE,
                license_key TEXT    NOT NULL UNIQUE,
                expires_at  TEXT    NOT NULL,
                is_active   INTEGER NOT NULL DEFAULT 1,
                created_at  TEXT    NOT NULL
            )
        """)
        # 管理员账号表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        # 默认管理员 admin / admin123（上线前请修改）
        conn.execute("""
            INSERT OR IGNORE INTO admins (username, password) VALUES ('admin', 'admin123')
        """)


@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _row_to_user(row) -> User:
    return User(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        license_key=row["license_key"],
        expires_at=datetime.fromisoformat(row["expires_at"]),
        is_active=bool(row["is_active"]),
        created_at=datetime.fromisoformat(row["created_at"]),
    )


def create_user(name: str, email: str, months: int = 1) -> User:
    key = str(uuid.uuid4()).replace("-", "").upper()
    now = datetime.utcnow()
    expires = now + timedelta(days=30 * months)
    with _conn() as conn:
        conn.execute(
            "INSERT INTO users (name, email, license_key, expires_at, is_active, created_at) VALUES (?,?,?,?,1,?)",
            (name, email, key, expires.isoformat(), now.isoformat()),
        )
    return get_user_by_email(email)


def get_user_by_key(license_key: str) -> User | None:
    with _conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE license_key=?", (license_key,)).fetchone()
    return _row_to_user(row) if row else None


def get_user_by_email(email: str) -> User | None:
    with _conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    return _row_to_user(row) if row else None


def list_users() -> list[User]:
    with _conn() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    return [_row_to_user(r) for r in rows]


def set_active(user_id: int, active: bool):
    with _conn() as conn:
        conn.execute("UPDATE users SET is_active=? WHERE id=?", (int(active), user_id))


def extend_user(user_id: int, months: int):
    with _conn() as conn:
        row = conn.execute("SELECT expires_at FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            return
        current = datetime.fromisoformat(row["expires_at"])
        base = max(current, datetime.utcnow())
        new_exp = base + timedelta(days=30 * months)
        conn.execute("UPDATE users SET expires_at=? WHERE id=?", (new_exp.isoformat(), user_id))


def delete_user(user_id: int):
    with _conn() as conn:
        conn.execute("DELETE FROM users WHERE id=?", (user_id,))


def verify_admin(username: str, password: str) -> bool:
    with _conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM admins WHERE username=? AND password=?", (username, password)
        ).fetchone()
    return row is not None
