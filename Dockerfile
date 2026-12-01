# Образ содержит Python, зависимости и файлы сайта. При запуске контейнера стартует Uvicorn.
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py tracker.py categories.py config.json ./
COPY static ./static
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
