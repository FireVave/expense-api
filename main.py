import os
import sqlite3

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from pymongo import MongoClient

load_dotenv()

app = FastAPI()

# --- SQLite setup (structured expenses) ---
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

# --- MongoDB setup (flexible receipts / notes) ---
MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set. Check your .env file.")

mongo_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
mongo_db = mongo_client["expense_tracker"]
receipts_collection = mongo_db["receipts"]


class ExpenseCreate(BaseModel):
    item: str
    amount: float
    category: str


class ReceiptCreate(BaseModel):
    model_config = ConfigDict(extra="allow")
    expense_id: int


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


@app.post("/receipts", status_code=201)
def add_receipt(receipt: ReceiptCreate):
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM expenses WHERE id = ?",
        (receipt.expense_id,),
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    doc = receipt.model_dump()
    result = receipts_collection.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return doc


@app.get("/receipts/{expense_id}")
def get_receipts(expense_id: int):
    docs = list(receipts_collection.find({"expense_id": expense_id}))
    for doc in docs:
        doc["_id"] = str(doc["_id"])
    return docs
