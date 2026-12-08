"""Pure functions over lists of Expense objects (easy to test, no database needed)."""
import csv
import io
from collections import Counter, defaultdict
from typing import Iterable, Iterator

from models import Expense
from utils import csv_safe, timed


def total(expenses: Iterable[Expense]) -> float:
    return round(sum(e.amount for e in expenses), 2)


def by_category(expenses: Iterable[Expense]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for e in expenses:
        totals[e.category] += e.amount
    return {cat: round(val, 2) for cat, val in sorted(totals.items(), key=lambda kv: kv[1], reverse=True)}


def by_month(expenses: Iterable[Expense]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for e in expenses:
        totals[e.spent_on.strftime("%Y-%m")] += e.amount
    return {month: round(val, 2) for month, val in sorted(totals.items())}


def top_expenses(expenses: list[Expense], n: int = 3) -> list[Expense]:
    return sorted(expenses, key=lambda e: e.amount, reverse=True)[:n]


def running_total(expenses: list[Expense]) -> Iterator[tuple[Expense, float]]:
    """Generator: yield each expense (oldest first) with the cumulative spend so far."""
    cumulative = 0.0
    for e in sorted(expenses, key=lambda e: (e.spent_on, e.id)):
        cumulative += e.amount
        yield e, round(cumulative, 2)


@timed
def summarize(expenses: list[Expense]) -> dict:
    count = len(expenses)
    grand_total = total(expenses)
    return {
        "count": count,
        "total": grand_total,
        "average": round(grand_total / count, 2) if count else 0,
        "most_common_category": Counter(e.category for e in expenses).most_common(1)[0][0] if count else None,
        "by_category": by_category(expenses),
        "by_month": by_month(expenses),
        "top": [e.to_dict() for e in top_expenses(expenses)],
    }


def to_csv_lines(expenses: Iterable[Expense]) -> Iterator[str]:
    """Generator: one CSV line at a time, so big exports never sit fully in memory."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "title", "amount", "category", "spent_on"])
    yield buffer.getvalue()
    for e in expenses:
        buffer.seek(0)
        buffer.truncate(0)
        writer.writerow([e.id, csv_safe(e.title), f"{e.amount:.2f}", e.category, e.spent_on.isoformat()])
        yield buffer.getvalue()
