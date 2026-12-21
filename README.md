# Expense Tracker API (SQL + NoSQL)

A hybrid REST API built with **FastAPI**, **SQLite**, and **MongoDB Atlas** that pairs structured financial ledger storage with flexible document-based receipt notes.

## Features & Stack

- **API Framework:** FastAPI + Uvicorn (interactive docs at `/docs` and `/redoc`)
- **Validation:** Pydantic (`ExpenseCreate` strict schema; `ReceiptCreate` requires `expense_id` while allowing flexible extra fields via `ConfigDict(extra="allow")`)
- **Relational DB:** SQLite (`sqlite3`) with parameterized queries (`?`) to prevent SQL injection
- **Document DB:** MongoDB Atlas (`pymongo[srv]`) for cloud receipt storage
- **Configuration:** Environment variables managed via `python-dotenv` (`.env` excluded from Git)
- **Testing:** Verified with FastAPI Swagger UI (`/docs`) and Postman


### Example Requests

**`POST /expenses`**
```json
{
  "item": "Dinner",
  "amount": 18.50,
  "category": "Food"
}
```

**`POST /receipts`** (simple note)
```json
{
  "expense_id": 1,
  "note": "Paid by card"
}
```

**`POST /receipts`** (rich nested document—same collection, different shape)
```json
{
  "expense_id": 2,
  "location": "Munich",
  "tags": ["football", "business"],
  "split_with": ["Ali", "Max"],
  "tip": 2.50
}
```

## Project Structure

```text
expense-api/
├── .gitignore          # Excludes .venv/, expenses.db, __pycache__/, and .env
├── main.py             # FastAPI app, SQLite & MongoDB logic, API routes
├── requirements.txt    # Pinned Python dependencies
└── README.md           # Project documentation
```

*(Created locally when running: `.venv/`, `expenses.db`, and `.env`.)*

## Run Locally

### 1. Clone the Repository
```bash
git clone [https://github.com/Firevave/expense-api.git](https://github.com/Firevave/expense-api.git)
cd expense-api
```

### 2. Create & Activate a Virtual Environment
```bash
python -m venv .venv
```
- **Windows (Git Bash):** `source .venv/Scripts/activate`
- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Create a free M0 cluster on [MongoDB Atlas](https://cloud.mongodb.com), add a database user, and whitelist your IP address under **Network Access**.
2. Create a `.env` file in the root folder (`expense-api/`) with your connection string:
```text
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-url>/
```

### 5. Start the Server
```bash
uvicorn main:app --reload
```
- Open **`http://127.0.0.1:8000/docs`** for interactive Swagger UI testing.
- Open **`http://127.0.0.1:8000/redoc`** for read-only documentation.
