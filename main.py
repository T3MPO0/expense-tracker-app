import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse

from categories import CATEGORIES
from tracker import Expense, ExpenseTracker

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

app = FastAPI(title="Трекер расходов")
app.add_middleware(
    CORSMiddleware,
    allow_origins=config["cors_origins"],
    allow_methods=["*"],
    allow_headers=["*"],
)
tracker = ExpenseTracker()


# Функции с декораторами — контроллеры.
@app.get("/", response_class=FileResponse)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/static/style.css", response_class=FileResponse)
def get_styles():
    return FileResponse(ROOT / "static" / "style.css", media_type="text/css")


@app.get("/calculator-style", include_in_schema=False)
def old_client_page():
    return RedirectResponse("/")


@app.get("/api/categories")
def get_categories():
    return [{"code": code, "title": title} for code, title in CATEGORIES.items()]


@app.get("/api/expenses")
def get_expenses():
    return tracker.summary()


@app.post("/api/expenses", status_code=201)
def add_expense(expense: Expense):
    try:
        return {"id": tracker.add(expense)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.delete("/api/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    tracker.delete(expense_id)
