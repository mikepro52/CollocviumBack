import os
import sqlite3

print("=== Исправление кодировки SQLite ===")

# 1. Удаляем старый файл если есть
if os.path.exists("todo.db"):
    os.remove("todo.db")
    print("✅ Удален старый todo.db")

# 2. Создаем новую базу с UTF-8
conn = sqlite3.connect("todo.db")
conn.execute("PRAGMA encoding = 'UTF-8';")
conn.execute("PRAGMA foreign_keys = ON;")

# 3. Создаем таблицу tasks
conn.execute('''
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'todo'
)
''')

# 4. Проверяем кодировку
cursor = conn.execute("PRAGMA encoding;")
encoding = cursor.fetchone()[0]
print(f"✅ Кодировка базы: {encoding}")

# 5. Проверяем таблицы
cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f"✅ Таблицы в базе: {tables}")

# 6. Добавляем тестовую запись
conn.execute(
    "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
    ("Тестовая задача", "Проверка кодировки", "todo")
)

conn.commit()
conn.close()

print("✅ База данных создана с правильной кодировкой UTF-8")
print("✅ Файл: todo.db")