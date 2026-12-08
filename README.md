# Budget Buddy

A small full-stack expense tracker: FastAPI + SQLite backend, Bootstrap 5 + vanilla JS frontend.

## Run it

    pip install -r requirements.txt
    python seed.py                                   # optional sample data
    uvicorn main:create_app --factory --reload       # http://127.0.0.1:8000
    pytest                                           # 16 tests

The page loads Bootstrap from a CDN, so it needs an internet connection the first time.
Set `BUDGET_DB=/path/to/file.db` to change where data is stored.

## Python fundamentals demonstrated

| Concept | Where |
| --- | --- |
| Dataclasses (frozen), type hints, `Literal` types | `models.py` |
| Classes and methods, encapsulation | `ExpenseStore` in `db.py` |
| Context managers (`@contextmanager`, `with`) and try/except/finally | `ExpenseStore._connect` |
| Custom exceptions | `NotFoundError`, caught in `main.py` |
| Decorators with `functools.wraps` | `timed` in `utils.py` |
| Generators and `yield` | `running_total`, `to_csv_lines` in `analytics.py` |
| Comprehensions, `sorted` with `key=lambda` | `analytics.py`, `db.py` |
| `defaultdict`, `Counter` | `by_category`, `summarize` |
| Parameterised SQL (no string-built values) | `db.py` |
| Validation with Pydantic, app factory pattern | `main.py` |
| Testing with pytest fixtures and parametrize | `tests/test_api.py` |

## API

- `GET /api/categories`
- `GET /api/expenses?category=&month=YYYY-MM`
- `POST /api/expenses`, `PUT /api/expenses/{id}`, `DELETE /api/expenses/{id}`
- `GET /api/summary?category=&month=`
- `GET /api/export.csv?category=&month=`

Interactive docs are at `/docs`.
