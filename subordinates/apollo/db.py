import sqlite3
import os


DB_PATH = "data/apollo.db"


def init_db():

    os.makedirs("data", exist_ok=True)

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
