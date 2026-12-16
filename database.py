import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "data" / "syllabusmate.db"
DB.parent.mkdir(parents=True, exist_ok=True)

def connect():
    return sqlite3.connect(DB)

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL, answer TEXT NOT NULL,
            mode TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS progress (
            topic TEXT PRIMARY KEY, status TEXT, score INTEGER,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

def save_chat(question, answer, mode):
    with connect() as con:
        con.execute("INSERT INTO chats(question, answer, mode) VALUES(?,?,?)", (question, answer, mode))

def load_chats(limit=50):
    with connect() as con:
        return con.execute("SELECT question, answer, mode, created_at FROM chats ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

def save_progress(topic, status, score):
    with connect() as con:
        con.execute("""INSERT INTO progress(topic,status,score) VALUES(?,?,?)
        ON CONFLICT(topic) DO UPDATE SET status=excluded.status, score=excluded.score,
        updated_at=CURRENT_TIMESTAMP""", (topic, status, score))

def load_progress():
    with connect() as con:
        return con.execute("SELECT topic,status,score FROM progress ORDER BY topic").fetchall()
