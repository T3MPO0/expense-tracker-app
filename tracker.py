from datetime import date
from decimal import Decimal
from threading import Lock

from pydantic import BaseModel, Field

from categories import CATEGORIES


class Expense(BaseModel):
    rubles: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category: str
    day: date
    comment: str = Field(default="", max_length=300)


class ExpenseTracker:
    def __init__(self):
        self._lock = Lock() #чтобы несколько потоков не изменяли одновременно данные
        self.expenses = {}
        self.next_id = 1

    def delete(self, expense_id: int):
        with self._lock:
            self.expenses.pop(expense_id, None)

    def summary(self): #entries - список всех расходов(со всеми данными), total_kopeyki - общая сумма расходов в копейках
        with self._lock:
            rows = list(self.expenses.values())
        rows.sort(key=lambda row: (row["day"], row["id"]), reverse=True)
        return {"total_kopeyki": sum(row["kopeyki"] for row in rows), "entries": rows}

    def add(self, expense: Expense) -> int:
        if expense.category not in CATEGORIES:
            raise ValueError("Неизвестная категория")
        kopeyki = int(expense.rubles * 100)
        with self._lock:
            expense_id = self.next_id
            self.next_id += 1
            self.expenses[expense_id] = {
                "id": expense_id,
                "kopeyki": kopeyki,
                "category": expense.category,
                "day": expense.day.isoformat(),
                "comment": expense.comment.strip(),
            }
        return expense_id
