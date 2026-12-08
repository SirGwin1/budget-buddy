import pytest
from fastapi.testclient import TestClient

from main import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "test.db"))


def add(client, title="Lunch", amount=12.5, category="food", spent_on="2026-12-01"):
    return client.post("/api/expenses", json={"title": title, "amount": amount, "category": category, "spent_on": spent_on})


def test_create_and_list(client):
    res = add(client)
    assert res.status_code == 201
    assert res.json()["id"] == 1
    assert [e["title"] for e in client.get("/api/expenses").json()] == ["Lunch"]


@pytest.mark.parametrize(
    "bad",
    [
        {"amount": -5},
        {"amount": 0},
        {"category": "crypto"},
        {"title": "   "},
        {"spent_on": "not-a-date"},
    ],
)
def test_validation_rejects_bad_input(client, bad):
    assert add(client, **bad).status_code == 422


def test_title_is_stripped(client):
    assert add(client, title="  Coffee  ").json()["title"] == "Coffee"


def test_filters(client):
    add(client, "A", 10, "food", "2026-11-05")
    add(client, "B", 20, "bills", "2026-12-05")
    add(client, "C", 30, "food", "2026-12-06")
    assert len(client.get("/api/expenses?category=food").json()) == 2
    assert len(client.get("/api/expenses?month=2026-12").json()) == 2
    assert len(client.get("/api/expenses?category=food&month=2026-12").json()) == 1
    assert client.get("/api/expenses?month=2026-13").status_code == 422


def test_newest_first(client):
    add(client, "old", spent_on="2026-01-01")
    add(client, "new", spent_on="2026-06-01")
    assert [e["title"] for e in client.get("/api/expenses").json()] == ["new", "old"]


def test_update_and_delete(client):
    add(client)
    res = client.put("/api/expenses/1", json={"title": "Dinner", "amount": 30, "category": "food", "spent_on": "2026-12-02"})
    assert res.json()["title"] == "Dinner"
    assert client.delete("/api/expenses/1").status_code == 204
    assert client.get("/api/expenses").json() == []


def test_missing_ids_return_404(client):
    body = {"title": "x", "amount": 1, "category": "food", "spent_on": "2026-12-01"}
    assert client.put("/api/expenses/99", json=body).status_code == 404
    assert client.delete("/api/expenses/99").status_code == 404


def test_summary(client):
    add(client, "A", 10, "food", "2026-11-05")
    add(client, "B", 20, "bills", "2026-12-05")
    add(client, "C", 30, "food", "2026-12-06")
    data = client.get("/api/summary").json()
    assert data["count"] == 3
    assert data["total"] == 60
    assert data["average"] == 20
    assert data["by_category"] == {"food": 40, "bills": 20}
    assert data["by_month"] == {"2026-11": 10, "2026-12": 50}
    assert data["most_common_category"] == "food"
    assert data["top"][0]["title"] == "C"


def test_summary_when_empty(client):
    data = client.get("/api/summary").json()
    assert data["count"] == 0 and data["average"] == 0 and data["most_common_category"] is None


def test_csv_export_and_formula_guard(client):
    add(client, "=SUM(A1)", 5)
    res = client.get("/api/export.csv")
    lines = res.text.strip().splitlines()
    assert lines[0] == "id,title,amount,category,spent_on"
    assert "'=SUM(A1)" in lines[1]
    assert "attachment" in res.headers["content-disposition"]


def test_categories(client):
    assert client.get("/api/categories").json() == ["food", "transport", "bills", "fun", "other"]


def test_running_total_generator():
    from datetime import date
    from analytics import running_total
    from models import Expense

    items = [Expense(2, "b", 5.0, "food", date(2026, 1, 2)), Expense(1, "a", 10.0, "food", date(2026, 1, 1))]
    assert [c for _, c in running_total(items)] == [10.0, 15.0]
