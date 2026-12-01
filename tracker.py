from datetime import date
from decimal import Decimal
import json
import os

import psycopg
from psycopg.rows import dict_row
from redis import Redis
from redis.exceptions import RedisError

from pydantic import BaseModel, Field

from categories import CATEGORIES


class Expense(BaseModel):
    rubles: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category: str
    day: date
    comment: str = Field(default="", max_length=300)


class ExpenseTracker:
    def __init__(self):
        self.database_url = os.environ["DATABASE_URL"] # URL подключения к базе данных PostgreSQL
        self.cache = Redis.from_url(os.environ["REDIS_URL"], socket_connect_timeout=1, socket_timeout=1)

    def delete(self, expense_id: int):
        with psycopg.connect(self.database_url) as db:
            db.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))

    def summary(self):
        with psycopg.connect(self.database_url, row_factory=dict_row) as db:
            # Триггер из init.sql меняет версию при каждой записи в таблицу расходов.
            # По этой версии ищем в Redis сводку для текущего состояния таблицы.
            version = db.execute("SELECT version FROM expense_cache_version").fetchone()["version"]
            key = f"expenses:{version}"
            try:
                cached = self.cache.get(key)
                if cached:
                    return json.loads(cached)
            except RedisError:
                pass  # Без Redis читаем расходы из PostgreSQL.

            rows = db.execute(
                "SELECT id, kopeyki, category, day, comment FROM expenses ORDER BY day DESC, id DESC"
            ).fetchall()

        for row in rows:
            row["day"] = row["day"].isoformat() 
            # entries - словарь со всеми данными, total_kopeyki - сумма расходов в копейках. 
        result = {"total_kopeyki": sum(row["kopeyki"] for row in rows), "entries": rows}
        try:
            # Сохраняем готовую сводку на 60 секунд для повторных запросов.
            self.cache.set(key, json.dumps(result), ex=60)
        except RedisError:
            pass
        return result

    def add(self, expense: Expense) -> int:
        if expense.category not in CATEGORIES:
            raise ValueError("Неизвестная категория")
        kopeyki = int(expense.rubles * 100)
        # создание новых строк в таблице расходов и возврат id новой записи.
        with psycopg.connect(self.database_url) as db:
            row = db.execute(
                "INSERT INTO expenses (kopeyki, category, day, comment) VALUES (%s, %s, %s, %s) RETURNING id",
                (kopeyki, expense.category, expense.day, expense.comment.strip()),
            ).fetchone()
        return row[0]
