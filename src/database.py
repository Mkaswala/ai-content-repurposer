"""
Database utility module for managing users, credits, history, and formats in SQLite.
"""

import os
import sqlite3
import hashlib
import secrets
from datetime import datetime

DB_PATH = "repurposer_saas.db"


def get_db_connection():
    """Establish and return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the SQLite database schema if tables do not exist."""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Users table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                credits INTEGER DEFAULT 10,
                created_at TEXT NOT NULL
            )
        """
        )

        # History table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                input_type TEXT NOT NULL,
                input_content TEXT NOT NULL,
                format_key TEXT NOT NULL,
                output_content TEXT NOT NULL,
                cost REAL DEFAULT 0.0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """
        )

        # Custom Formats table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS custom_formats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                system_prompt TEXT NOT NULL,
                user_prompt TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """
        )
        conn.commit()


# Password Hashing Utilities
def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """Hash password using PBKDF2 with HMAC-SHA256 and a random salt."""
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
    ).hex()
    return pw_hash, salt


# User Operations
def register_user(username: str, email: str, password: str) -> tuple[bool, str]:
    """Register a new user in the database. Gives 10 starting credits."""
    username = username.strip()
    email = email.strip()
    if not username or not email or not password:
        return False, "All fields are required."

    pw_hash, salt = hash_password(password)
    created_at = datetime.utcnow().isoformat()

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, salt, credits, created_at)
                VALUES (?, ?, ?, ?, 10, ?)
            """,
                (username, email, pw_hash, salt, created_at),
            )
            conn.commit()
            return True, "Registration successful! You've received 10 free credits."
    except sqlite3.IntegrityError as e:
        err_msg = str(e).lower()
        if "username" in err_msg:
            return False, "Username is already taken."
        elif "email" in err_msg:
            return False, "Email address is already registered."
        return False, "User already exists with these credentials."


def authenticate_user(username_or_email: str, password: str) -> dict | None:
    """Authenticate a user by username or email and return user information if valid."""
    identifier = username_or_email.strip()
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM users 
            WHERE username = ? OR email = ?
        """,
            (identifier, identifier),
        )
        user = cursor.fetchone()

        if user:
            pw_hash, _ = hash_password(password, user["salt"])
            if pw_hash == user["password_hash"]:
                return {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "credits": user["credits"],
                }
    return None


def get_user_credits(user_id: int) -> int:
    """Get the current credit balance of a user."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT credits FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return row["credits"] if row else 0


def add_credits(user_id: int, amount: int) -> bool:
    """Add credits to a user's balance."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE users SET credits = credits + ? WHERE id = ?",
                (amount, user_id),
            )
            conn.commit()
            return True
    except Exception:
        return False


def deduct_credit(user_id: int, amount: int = 1) -> bool:
    """Deduct credit(s) from a user's balance if they have enough."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            # Fetch current credits
            cursor.execute("SELECT credits FROM users WHERE id = ?", (user_id,))
            current = cursor.fetchone()
            if not current or current["credits"] < amount:
                return False

            cursor.execute(
                "UPDATE users SET credits = credits - ? WHERE id = ?",
                (amount, user_id),
            )
            conn.commit()
            return True
    except Exception:
        return False


# History Operations
def add_history_entry(
    user_id: int,
    input_type: str,
    input_content: str,
    format_key: str,
    output_content: str,
    cost: float,
):
    """Add a new content generation history entry."""
    created_at = datetime.utcnow().isoformat()
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO history (user_id, input_type, input_content, format_key, output_content, cost, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                user_id,
                input_type,
                input_content,
                format_key,
                output_content,
                cost,
                created_at,
            ),
        )
        conn.commit()


def get_user_history(user_id: int) -> list[dict]:
    """Retrieve all history entries for a given user, newest first."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM history 
            WHERE user_id = ? 
            ORDER BY id DESC
        """,
            (user_id,),
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


# Custom Formats Operations
def add_custom_format(
    user_id: int, name: str, system_prompt: str, user_prompt: str
) -> bool:
    """Save a user-defined custom repurposing format."""
    created_at = datetime.utcnow().isoformat()
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO custom_formats (user_id, name, system_prompt, user_prompt, created_at)
                VALUES (?, ?, ?, ?, ?)
            """,
                (user_id, name.strip(), system_prompt.strip(), user_prompt.strip(), created_at),
            )
            conn.commit()
            return True
    except Exception:
        return False


def get_user_custom_formats(user_id: int) -> list[dict]:
    """Retrieve all custom formats created by a user."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM custom_formats 
            WHERE user_id = ? 
            ORDER BY id DESC
        """,
            (user_id,),
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def delete_custom_format(user_id: int, format_id: int) -> bool:
    """Delete a user's custom format."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM custom_formats WHERE id = ? AND user_id = ?",
                (format_id, user_id),
            )
            conn.commit()
            return True
    except Exception:
        return False


# Initialize DB on load
init_db()
