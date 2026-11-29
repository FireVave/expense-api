import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

DB_NAME = "expenses.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


class ExpenseCreate(BaseModel):  # Data Bouncer (Pydantic)
    item: str
    amount: float
    category: str


@app.get("/expenses")
def view_expenses(category: str | None = None):
    conn = get_connection()
    if category:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE LOWER(category) = LOWER(?)",
            (category,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM expenses").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return dict(row)


@app.post("/expenses", status_code=201)
def add_expense(expense: ExpenseCreate):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO expenses (item, amount, category) VALUES (?, ?, ?)",
        (expense.item, expense.amount, expense.category),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {
        "id": new_id,
        "item": expense.item,
        "amount": expense.amount,
        "category": expense.category,
    }


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = get_connection()
    cursor = conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,),
    )
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"message": f"Expense {expense_id} deleted"}
