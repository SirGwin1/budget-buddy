"""FastAPI app. Run with:  uvicorn main:create_app --factory --reload"""
import os
from datetime import date
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from analytics import summarize, to_csv_lines
from db import ExpenseStore, NotFoundError
from models import CATEGORIES, Category

STATIC_DIR = Path(__file__).parent / "static"
MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


class ExpenseIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0, le=1_000_000)
    category: Category
    spent_on: date


def create_app(db_path: Optional[str] = None) -> FastAPI:
    store = ExpenseStore(db_path or os.environ.get("BUDGET_DB", "budget.db"))
    app = FastAPI(title="Budget Buddy")

    def or_404(call, *args):
        try:
            return call(*args)
        except NotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err))

    @app.get("/api/categories")
    def categories():
        return list(CATEGORIES)

    @app.get("/api/expenses")
    def list_expenses(category: Optional[Category] = None, month: Optional[str] = Query(None, pattern=MONTH_PATTERN)):
        return [e.to_dict() for e in store.list(category, month)]

    @app.post("/api/expenses", status_code=201)
    def create_expense(body: ExpenseIn):
        return store.add(body.title, body.amount, body.category, body.spent_on).to_dict()

    @app.put("/api/expenses/{expense_id}")
    def update_expense(expense_id: int, body: ExpenseIn):
        return or_404(store.update, expense_id, body.title, body.amount, body.category, body.spent_on).to_dict()

    @app.delete("/api/expenses/{expense_id}", status_code=204)
    def delete_expense(expense_id: int):
        or_404(store.delete, expense_id)

    @app.get("/api/summary")
    def summary(category: Optional[Category] = None, month: Optional[str] = Query(None, pattern=MONTH_PATTERN)):
        return summarize(store.list(category, month))

    @app.get("/api/export.csv")
    def export_csv(category: Optional[Category] = None, month: Optional[str] = Query(None, pattern=MONTH_PATTERN)):
        return StreamingResponse(
            to_csv_lines(store.list(category, month)),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="expenses.csv"'},
        )

    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:create_app", factory=True, reload=True)
