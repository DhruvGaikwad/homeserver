import sqlite3
import os
from pathlib import Path

from config import load_env


load_env()

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv("APOLLO_DB_PATH", BASE_DIR / "data" / "apollo.db"))

if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH


def init_db():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        user_input TEXT,
        tara_reply TEXT
    )
    """)

    conn.commit()
    conn.close()

    print("[APOLLO] Memory ready")


def log_chat(user_input, reply):

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO logs (user_input, tara_reply)
    VALUES (?, ?)
    """, (user_input, reply))

    conn.commit()
    conn.close()
