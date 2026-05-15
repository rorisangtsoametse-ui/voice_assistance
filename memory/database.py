import sqlite3
import os
from datetime import datetime, timedelta
from utils.logger import logger

class MemoryManager:
    def __init__(self, db_path="memory/jarvis_memory.db"):
        self.db_path = db_path
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _initialize_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS conversations
                            (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp DATETIME, role TEXT, content TEXT)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, status TEXT)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, due_time DATETIME)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT)''')
            conn.commit()

    def add_conversation(self, role, content):
        with self._get_connection() as conn:
            conn.execute("INSERT INTO conversations (timestamp, role, content) VALUES (?, ?, ?)",
                         (datetime.now().isoformat(), role, content))

    def get_recent_conversations(self, limit=5):
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT role, content FROM conversations ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cursor.fetchall()[::-1]

    def add_todo(self, task):
        with self._get_connection() as conn:
            conn.execute("INSERT INTO todos (task, status) VALUES (?, 'pending')", (task,))
        return f"Added '{task}' to your to-do list, Sir."

    def get_todos(self):
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT task FROM todos WHERE status = 'pending'")
            tasks = [row[0] for row in cursor.fetchall()]
            return "Tasks: " + ", ".join(tasks) if tasks else "No pending tasks, Sir."

    def add_reminder(self, task, minutes):
        due = datetime.now() + timedelta(minutes=int(minutes))
        with self._get_connection() as conn:
            conn.execute("INSERT INTO reminders (task, due_time) VALUES (?, ?)", (task, due.isoformat()))
        return f"Reminder set for {task} in {minutes} minutes, Sir."

    def check_reminders(self):
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT id, task FROM reminders WHERE due_time <= ?", (now,))
            reminders = cursor.fetchall()
            for r_id, task in reminders:
                conn.execute("DELETE FROM reminders WHERE id = ?", (r_id,))
            return [r[1] for r in reminders]

    def set_preference(self, key, value):
        with self._get_connection() as conn:
            conn.execute("INSERT OR REPLACE INTO preferences (key, value) VALUES (?, ?)", (key, str(value)))

    def get_preference(self, key, default=None):
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT value FROM preferences WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row[0] if row else default
