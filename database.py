"""
database.py
-----------
All SQLite operations live here. Two tables:

1) users           -> stores ONE master account (hashed password + salt).
2) credentials     -> stores encrypted website/username/password records.

We never store plain text passwords.
The master password is stored as a hash (PBKDF2 -> hex).
The saved credentials are encrypted with Fernet.
"""

import sqlite3
from typing import List, Tuple, Optional

DB_NAME = "vault.db"


def get_connection() -> sqlite3.Connection:
    """Open a connection to the SQLite database file."""
    return sqlite3.connect(DB_NAME)


def init_db() -> None:
    """Create the tables on first run if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()

    # Master user table — only ONE row will ever exist.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            password_hash TEXT NOT NULL,
            salt          BLOB NOT NULL
        )
    """)

    # Saved credentials — passwords are stored ENCRYPTED, never plain.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            website            TEXT NOT NULL,
            username           TEXT NOT NULL,
            encrypted_password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------- User (master password) operations ----------

def user_exists() -> bool:
    """Check if the master account has been registered."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    count = cur.fetchone()[0]
    conn.close()
    return count > 0


def create_user(password_hash: str, salt: bytes) -> None:
    """Save the master password hash + salt (only called once, at registration)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (password_hash, salt) VALUES (?, ?)",
        (password_hash, salt),
    )
    conn.commit()
    conn.close()


def get_user() -> Optional[Tuple[str, bytes]]:
    """Return (password_hash, salt) for the master user, or None."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT password_hash, salt FROM users LIMIT 1")
    row = cur.fetchone()
    conn.close()
    return row  # tuple or None


# ---------- Credential CRUD operations ----------

def add_credential(enc_website: str, enc_username: str, enc_password: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO credentials (website, username, encrypted_password) VALUES (?, ?, ?)",
        (enc_website, enc_username, enc_password),
    )
    conn.commit()
    conn.close()


def get_all_credentials() -> List[Tuple[int, str, str, str]]:
    """Return every saved credential row. Note: website, username, and password are ALL encrypted."""
    conn = get_connection()
    cur = conn.cursor()
    # We no longer ORDER BY website because it is encrypted and ordering ciphertexts is useless.
    cur.execute("SELECT id, website, username, encrypted_password FROM credentials")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_credential(cred_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM credentials WHERE id = ?", (cred_id,))
    conn.commit()
    conn.close()
