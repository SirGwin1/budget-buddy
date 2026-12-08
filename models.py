"""Plain data types shared by the store, analytics and API."""
from dataclasses import asdict, dataclass
from datetime import date
from typing import Literal, get_args

Category = Literal["food", "transport", "bills", "fun", "other"]
CATEGORIES = get_args(Category)  # ("food", "transport", ...)


@dataclass(frozen=True)
class Expense:
    id: int
    title: str
    amount: float
    category: str
    spent_on: date

    def to_dict(self) -> dict:
        data = asdict(self)
        data["spent_on"] = self.spent_on.isoformat()
        return data
