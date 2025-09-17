Finance Tracker (Flask + MongoDB)
=================================

Setup
-----
1. Python 3.11+ on Windows.
2. Create venv and install deps:
```
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\pip install -r requirements.txt
```
3. Copy `.env.example` to `.env` and edit as needed.

Run
---
Option A (dev):
```
.\.venv\Scripts\python run.py
```

Option B (Waitress):
```
.\.venv\Scripts\waitress-serve --listen=127.0.0.1:5000 run:app
```

Open `http://127.0.0.1:5000`.

Features
--------
- Transactions CRUD
- Categories management
- Monthly budgets per category
- Dashboard with monthly spend vs budgets

Notes
-----
- Default DB: `mongodb://localhost:27017/finance_tracker` (configure via `.env`).
- CSRF protection enabled for forms.

