from datetime import datetime
import sqlite3 as sq3
from typing import Any, List, Optional, Tuple

conn = sq3.connect('database.db')
cur = conn.cursor()

def init_db():
    """Init structure of database."""
    cur.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        amount REAL NOT NULL,
        category_id INTEGER,
        FOREIGN KEY (category_id) REFERENCES categories (id)
    )
    """)
    conn.commit()

init_db()

# Validate date to make sure the date is properly displayed and stored
def validate_date(date_str: str) -> str:
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            date_obj = datetime.strptime(date_str, fmt)
            return date_obj.strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Invalid date format {date_str}: expected DD.MM.YYYY or YYYY-MM-DD")

# Added execute_query for easier and faster execution of SQLite queries
def execute_query(query: str, params: Tuple[Any, ...] = ()) -> List[Tuple]:
    try:
        cur.execute(query, params)
        conn.commit()
        if query.strip().upper().startswith("SELECT"):
            return cur.fetchall()
        return []
    except sq3.Error as e:
        raise sq3.Error(f"Database error while executing query: {query}\n{e}") from e

def add_category(category_name: str) -> Optional[int]:
    if not category_name.strip():
        raise ValueError("Category name cannot be empty!")
    try:
        cur.execute(
            "INSERT INTO categories (name) VALUES (?)",
            (category_name.strip(),)
        )
        conn.commit()
        return cur.lastrowid
    except sq3.Error as e:
        raise sq3.Error(f"Database error while adding category: {e}")

def show_categories() -> List[Tuple[int, str]]:
    query = "SELECT id, name FROM categories"
    return execute_query(query)

def add_expense(date_str: str, amount: float, category_id: int) -> int:
    valid_date = validate_date(date_str)
    if amount < 0:
        raise ValueError(f"Amount can't be negative: {amount}")
    try:
        cur.execute(
            "INSERT INTO expenses (date, amount, category_id) VALUES (?,?,?)",
            (valid_date, amount, category_id)
        )
        conn.commit()
        return cur.lastrowid
    except sq3.Error as e:
        raise sq3.Error(f"Database error while adding expense: {e}") from e

def get_expenses(start: str, end: str, category_id: Optional[int] = None) -> float:
    start_date = validate_date(start)
    end_date = validate_date(end)

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    query = "SELECT amount FROM expenses WHERE date BETWEEN ? AND ?"
    params: Tuple = (start_date, end_date)

    if category_id is not None:
        query += " AND category_id = ?"
        params += (category_id,)

    try:
        cur.execute(query, params)
        rows = cur.fetchall()
        return sum(row[0] for row in rows)
    except sq3.Error as e:
        raise sq3.Error(f"Database error while fetching expenses: {e}") from e

def delete_category(category_id: int):
    try:
        cur.execute("DELETE FROM expenses WHERE category_id = ?", (category_id,))
        cur.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
    except sq3.Error as e:
        raise sq3.Error(f"Database error while deleting category: {e}") from e

def update_expense(new_amount: float, category_id: int, date_str: str):
    date = validate_date(date_str)
    if new_amount < 0:
        raise ValueError(f"Amount cannot be negative: {new_amount}")
    
    try:
        cur.execute(
            "UPDATE expenses SET amount = ? WHERE category_id = ? AND date = ?", 
            (new_amount, category_id, date)
        )
        conn.commit()
    except sq3.Error as e:
        raise sq3.Error(f"Database error while updating an expense: {e}") from e

def delete_expense(expense_id: int, date_str: str, amount: float, category_id: int):
    date = validate_date(date_str)
    try:
        cur.execute(
            """
            DELETE FROM expenses 
            WHERE id = ? AND date = ? AND amount = ? AND category_id = ?
            """, 
            (expense_id, date, amount, category_id))
        conn.commit()
    except sq3.Error as e:
        raise sq3.Error(f"Error while deleting an expense: {e}") from e
