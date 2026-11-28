"""Простой тестовый бэкенд: отдаёт текущее время сервера."""

from datetime import datetime

from fastapi import FastAPI

app = FastAPI(title="Time API")


@app.get("/")
def root() -> dict:
    """Подсказка, куда смотреть, если открыть корень в браузере."""
    return {"message": "Сервис работает. Время сервера: GET /time"}


@app.get("/time")
def server_time() -> dict:
    """Текущие дата и время машины, на которой запущен сервер."""
    now = datetime.now().astimezone()
    return {
        "server_time": now.isoformat(timespec="seconds"),
        "timezone": now.tzname(),
    }
