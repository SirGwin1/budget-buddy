"""SQLite storage. One short-lived connection per operation, managed by a context manager."""
import sqlite3
from contextlib import contextmanager
from datetime import date
from typing import Iterator, Optional

from models import Expense

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    category TEXT NOT NULL,
    spent_on TEXT NOT NULL
)
"""


class NotFoundError(LookupError):
    """Raised when an expense id does not exist."""


def _to_expense(row: sqlite3.Row) -> Expense:
    return Expense(row["id"], row["title"], row["amount"], row["category"], date.fromisoformat(row["spent_on"]))


class ExpenseStore:
    def __init__(self, path):
        self.path = str(path)
        with self._connect() as conn:
            conn.execute(SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def add(self, title: str, amount: float, category: str, spent_on: date) -> Expense:
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO expenses (title, amount, category, spent_on) VALUES (?, ?, ?, ?)",
                (title, amount, category, spent_on.isoformat()),
            )
            return Expense(cur.lastrowid, title, amount, category, spent_on)

    def get(self, expense_id: int) -> Expense:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"expense {expense_id} not found")
        return _to_expense(row)

    def list(self, category: Optional[str] = None, month: Optional[str] = None) -> list[Expense]:
        clauses, params = [], []
        if category:
            clauses.append("category = ?")
            params.append(category)
        if month:
            clauses.append("spent_on LIKE ?")
            params.append(f"{month}-%")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(f"SELECT * FROM expenses {where} ORDER BY spent_on DESC, id DESC", params).fetchall()
        return [_to_expense(row) for row in rows]

    def update(self, expense_id: int, title: str, amount: float, category: str, spent_on: date) -> Expense:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE expenses SET title = ?, amount = ?, category = ?, spent_on = ? WHERE id = ?",
                (title, amount, category, spent_on.isoformat(), expense_id),
            )
            if cur.rowcount == 0:
                raise NotFoundError(f"expense {expense_id} not found")
        return Expense(expense_id, title, amount, category, spent_on)

    def delete(self, expense_id: int) -> None:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            if cur.rowcount == 0:
                raise NotFoundError(f"expense {expense_id} not found")
