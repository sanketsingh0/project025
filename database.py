"""
FinSight database layer.
Single SQLite connection path for the Flask web application.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("FINSIGHT_DB_PATH") or os.getenv("DB_PATH") or os.path.join(BASE_DIR, "users.db")

def get_db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn

def _add_column_if_missing(cursor, table, column, definition):
    columns = {row[1] for row in cursor.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in columns:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, last_login TEXT,
        phone TEXT, dob TEXT, risk_profile TEXT DEFAULT 'Medium', created_at TEXT,
        profession TEXT, monthly_income REAL DEFAULT 0, income_source TEXT,
        financial_goal TEXT, currency TEXT DEFAULT 'INR', role TEXT DEFAULT 'user'
    );
    CREATE TABLE IF NOT EXISTS login_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        login_time TEXT NOT NULL, logout_time TEXT
    );
    CREATE TABLE IF NOT EXISTS expenses (
        expense_id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        amount REAL NOT NULL, category TEXT NOT NULL, description TEXT,
        payment_method TEXT, expense_date TEXT, receipt_type TEXT DEFAULT 'Manual',
        receipt_image TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS budgets (
        budget_id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        category TEXT NOT NULL, budget_amount REAL NOT NULL,
        month INTEGER NOT NULL, year INTEGER NOT NULL, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS investments (
        investment_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        investment_type TEXT NOT NULL, investment_name TEXT NOT NULL,
        quantity REAL NOT NULL, buy_price REAL NOT NULL, current_price REAL NOT NULL,
        purchase_date TEXT, created_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS financial_goals (
        goal_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        goal_name TEXT NOT NULL, target_amount REAL NOT NULL,
        saved_amount REAL DEFAULT 0, target_date TEXT,
        priority TEXT DEFAULT 'Medium', status TEXT DEFAULT 'In Progress',
        created_at TEXT, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS income (
        income_id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        source TEXT NOT NULL, amount REAL NOT NULL, description TEXT,
        income_date TEXT, is_recurring TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS expense_categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT, category_name TEXT UNIQUE
    );
    CREATE TABLE IF NOT EXISTS notifications (
        notification_id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        title TEXT NOT NULL, message TEXT NOT NULL, type TEXT NOT NULL,
        is_read INTEGER DEFAULT 0, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS alert_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT UNIQUE NOT NULL,
        budget_alerts INTEGER DEFAULT 1, investment_alerts INTEGER DEFAULT 1,
        goal_reminders INTEGER DEFAULT 1, monthly_summary INTEGER DEFAULT 1,
        budget_threshold REAL DEFAULT 80
    );
    CREATE TABLE IF NOT EXISTS health_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        score REAL NOT NULL, calculated_date TEXT NOT NULL, details TEXT
    );
    CREATE TABLE IF NOT EXISTS recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT NOT NULL,
        recommendation_type TEXT NOT NULL, title TEXT NOT NULL, description TEXT,
        potential_savings REAL DEFAULT 0, created_at TEXT, is_actioned INTEGER DEFAULT 0
    );
    """)
    migrations = {
        "users": {"phone":"TEXT","dob":"TEXT","risk_profile":"TEXT DEFAULT 'Medium'","created_at":"TEXT",
                  "profession":"TEXT","monthly_income":"REAL DEFAULT 0","income_source":"TEXT",
                  "financial_goal":"TEXT","currency":"TEXT DEFAULT 'INR'","role":"TEXT DEFAULT 'user'","last_login":"TEXT"},
        "expenses": {"receipt_type":"TEXT DEFAULT 'Manual'","receipt_image":"TEXT","created_at":"TEXT"},
        "income": {"description":"TEXT","income_date":"TEXT","is_recurring":"TEXT","created_at":"TEXT"},
        "investments": {"purchase_date":"TEXT","created_at":"TEXT"},
        "financial_goals": {"saved_amount":"REAL DEFAULT 0","target_date":"TEXT",
                            "priority":"TEXT DEFAULT 'Medium'","status":"TEXT DEFAULT 'In Progress'","created_at":"TEXT"},
        "login_history": {"logout_time":"TEXT"},
    }
    for table, cols in migrations.items():
        for col, definition in cols.items():
            _add_column_if_missing(cursor, table, col, definition)
    categories = ["Food","Travel","Shopping","Bills","Medical","Fuel","Education",
                  "Entertainment","Insurance","Rent","Other"]
    cursor.executemany("INSERT OR IGNORE INTO expense_categories(category_name) VALUES (?)",
                       [(c,) for c in categories])
    cursor.execute("UPDATE users SET role='user' WHERE role IS NULL OR TRIM(role)=''")
    cursor.execute("UPDATE users SET currency='INR' WHERE currency IS NULL OR TRIM(currency)=''")
    conn.commit()
    conn.close()
