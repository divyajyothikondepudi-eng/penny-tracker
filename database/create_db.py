import sqlite3

conn = sqlite3.connect("database/pennytracker.db")

cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    email TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL,

    profile_image TEXT,

    created_at TEXT

)
""")

# Income table
cursor.execute("""
CREATE TABLE IF NOT EXISTS income(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    amount REAL NOT NULL,

    source TEXT NOT NULL,

    description TEXT,

    date TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id) REFERENCES users(id)

)
""")

# Expenses table
cursor.execute("""
CREATE TABLE IF NOT EXISTS expense(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    amount REAL NOT NULL,

    category TEXT NOT NULL,

    description TEXT,

    date TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id) REFERENCES users(id)

)
""")
# Budget table
cursor.execute("""
CREATE TABLE IF NOT EXISTS budget(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    category TEXT NOT NULL,

    budget_amount REAL NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id) REFERENCES users(id)

)
""")

conn.commit()
conn.close()

print("Database Created Successfully")