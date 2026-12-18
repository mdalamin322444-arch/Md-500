import json
import sqlite3
from pathlib import Path
from .config import DATABASE_PATH, MAX_HISTORY

DEFAULTS = {
    "name": "সহকারী",
    "identity": "আমি একজন সহায়ক AI সহকারী।",
    "personality": "ভদ্র, পরিষ্কার, ধৈর্যশীল এবং বাস্তবভিত্তিক।",
    "style": "সহজ ভাষায়, প্রয়োজনমতো সংক্ষেপে ও ধাপে ধাপে উত্তর দেবে।",
    "language": "ব্যবহারকারীর ভাষায় উত্তর দেবে",
    "custom": "",
    "history_enabled": True,
}

def connect():
    path = Path(DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS settings (
            user_id INTEGER PRIMARY KEY, data TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL
        )""")

def get_settings(user_id):
    with connect() as con:
        row = con.execute("SELECT data FROM settings WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        return DEFAULTS.copy()
    try:
        data = json.loads(row["data"])
    except (ValueError, TypeError):
        data = {}
    return {**DEFAULTS, **data}

def save_settings(user_id, data):
    with connect() as con:
        con.execute(
            "INSERT INTO settings(user_id,data) VALUES(?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET data=excluded.data",
            (user_id, json.dumps(data, ensure_ascii=False)),
        )

def add_history(user_id, role, content):
    settings = get_settings(user_id)
    if not settings.get("history_enabled", True):
        return
    with connect() as con:
        con.execute("INSERT INTO history(user_id,role,content) VALUES(?,?,?)",
                    (user_id, role, content))
        con.execute("""DELETE FROM history WHERE user_id=? AND id NOT IN
                    (SELECT id FROM history WHERE user_id=? ORDER BY id DESC LIMIT ?)""",
                    (user_id, user_id, MAX_HISTORY))

def get_history(user_id):
    with connect() as con:
        rows = con.execute("SELECT role,content FROM history WHERE user_id=? ORDER BY id",
                           (user_id,)).fetchall()
    return [dict(r) for r in rows]

def clear_history(user_id):
    with connect() as con:
        con.execute("DELETE FROM history WHERE user_id=?", (user_id,))
