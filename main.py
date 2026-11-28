"""Простой тестовый бэкенд: отдаёт текущие дату и время сервера."""

from datetime import datetime

from fastapi import FastAPI

app = FastAPI(title="Time API")


def server_now() -> datetime:
    """Локальные дата и время машины, на которой запущен сервер."""
    return datetime.now().astimezone()


@app.get("/")
def root() -> dict:
    """Подсказка, куда смотреть, если открыть корень в браузере."""
    return {
        "message": "Сервис работает. Дата: GET /date и GET /datetime. Время: GET /time"
    }


@app.get("/date")
def server_date() -> dict:
    """Только календарная дата, без часов и минут."""
    now = server_now()
    return {
        "server_date": now.date().isoformat(),
        "timezone": now.tzname(),
    }


@app.get("/datetime")
def server_datetime() -> dict:
    """Дата и время одной строкой."""
    now = server_now()
    return {
        "server_datetime": now.isoformat(timespec="seconds"),
        "timezone": now.tzname(),
    }


@app.get("/time")
def server_time() -> dict:
    """Текущее время машины, на которой запущен сервер."""
    now = server_now()
    return {
        "server_time": now.isoformat(timespec="seconds"),
        "timezone": now.tzname(),
    }
