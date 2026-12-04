import sqlite3
import datetime

DB_NAME = "assistant.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Create the tables if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS command_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command TEXT NOT NULL,
            reply TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def _now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ---------- Notes ----------
def add_note(content):
    conn = get_connection()
    conn.execute("INSERT INTO notes (content, created_at) VALUES (?, ?)",
                 (content, _now()))
    conn.commit()
    conn.close()


def get_notes(limit=5):
    conn = get_connection()
    rows = conn.execute(
        "SELECT content FROM notes ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def clear_notes():
    conn = get_connection()
    conn.execute("DELETE FROM notes")
    conn.commit()
    conn.close()


# ---------- Reminders ----------
def add_reminder(content):
    conn = get_connection()
    conn.execute("INSERT INTO reminders (content, created_at) VALUES (?, ?)",
                 (content, _now()))
    conn.commit()
    conn.close()


def get_reminders():
    conn = get_connection()
    rows = conn.execute(
        "SELECT content FROM reminders WHERE done = 0 ORDER BY id"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


# ---------- Command history ----------
def log_command(command, reply):
    conn = get_connection()
    conn.execute(
        "INSERT INTO command_log (command, reply, created_at) VALUES (?, ?, ?)",
        (command, reply, _now()),
    )
    conn.commit()
    conn.close()


def get_history(limit=5):
    conn = get_connection()
    rows = conn.execute(
        "SELECT command FROM command_log ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]

def clear_reminders():
    conn = get_connection()
    conn.execute("DELETE FROM reminders")
    conn.commit()
    conn.close()