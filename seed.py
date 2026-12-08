"""Optional: fill the database with sample data.  python seed.py"""
from datetime import date

from db import ExpenseStore

SAMPLE = [
    ("Groceries", 54.20, "food", date(2026, 11, 3)),
    ("Bus pass", 30.00, "transport", date(2026, 11, 4)),
    ("Internet bill", 45.00, "bills", date(2026, 11, 8)),
    ("Cinema", 14.50, "fun", date(2026, 11, 12)),
    ("Lunch with team", 22.75, "food", date(2026, 11, 15)),
    ("Electricity", 61.30, "bills", date(2026, 12, 1)),
    ("Taxi", 18.00, "transport", date(2026, 12, 2)),
    ("Notebook", 6.40, "other", date(2026, 12, 4)),
]

if __name__ == "__main__":
    store = ExpenseStore("budget.db")
    for item in SAMPLE:
        store.add(*item)
    print(f"Added {len(SAMPLE)} expenses to budget.db")
