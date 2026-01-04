import os
import sqlite3

print("=== Исправление кодировки SQLite ===")


if os.path.exists("todo.db"):
    os.remove("todo.db")
    print("✅ Удален старый todo.db")


conn = sqlite3.connect("todo.db")
conn.execute("PRAGMA encoding = 'UTF-8';")
conn.execute("PRAGMA foreign_keys = ON;")


conn.execute('''
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'todo'
)
''')


cursor = conn.execute("PRAGMA encoding;")
encoding = cursor.fetchone()[0]
print(f"✅ Кодировка базы: {encoding}")


cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f"✅ Таблицы в базе: {tables}")


conn.execute(
    "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
    ("Тестовая задача", "Проверка кодировки", "todo")
)

conn.commit()
conn.close()

print("✅ База данных создана с правильной кодировкой UTF-8")
print("✅ Файл: todo.db")