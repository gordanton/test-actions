"""Простой тестовый бэкенд: отдаёт текущие дату и время сервера."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Time API")

# Город буквами → имя пояса из базы IANA. Её понимает модуль zoneinfo.
CITY_TIMEZONES = {
    "калининград": "Europe/Kaliningrad",
    "москва": "Europe/Moscow",
    "самара": "Europe/Samara",
    "екатеринбург": "Asia/Yekaterinburg",
    "yekaterinburg": "Asia/Yekaterinburg",
    "омск": "Asia/Omsk",
    "новосибирск": "Asia/Novosibirsk",
    "красноярск": "Asia/Krasnoyarsk",
    "иркутск": "Asia/Irkutsk",
    "якутск": "Asia/Yakutsk",
    "владивосток": "Asia/Vladivostok",
    "магадан": "Asia/Magadan",
    "камчатка": "Asia/Kamchatka",
    "utc": "UTC",
}

TIME_FORMATS = (
    "%H:%M",
    "%H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%dT%H:%M:%S",
)


def server_now() -> datetime:
    """Локальные дата и время машины, на которой запущен сервер."""
    return datetime.now().astimezone()


@app.get("/")
def root() -> dict:
    """Подсказка, куда смотреть, если открыть корень в браузере."""
    return {
        "message": (
            "Сервис работает. Дата: GET /date и GET /datetime. "
            "Время: GET /time. Конвертация из UTC: GET /convert"
        )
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


def parse_utc_time(value: str) -> datetime:
    """Строка с временем в UTC. Если даты нет, берётся сегодняшний день по UTC."""
    text = value.strip()
    for fmt in TIME_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
            break
        except ValueError:
            continue
    else:
        raise HTTPException(
            status_code=400,
            detail="Время нужно передать строкой, например 15:00",
        )

    if parsed.year == 1900:
        today = datetime.now(timezone.utc).date()
        parsed = parsed.replace(year=today.year, month=today.month, day=today.day)
    return parsed.replace(tzinfo=timezone.utc)


def resolve_timezone(name: str) -> ZoneInfo:
    """Город по-русски или имя пояса вроде Asia/Yekaterinburg."""
    iana_name = CITY_TIMEZONES.get(name.strip().lower(), name.strip())
    try:
        return ZoneInfo(iana_name)
    except ZoneInfoNotFoundError:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестный часовой пояс: {name}",
        ) from None


@app.get("/convert")
def convert_time(
    time: str = Query(description="Время в UTC, например 15:00"),
    timezone_name: str = Query(
        alias="timezone",
        description="Пояс буквами: Екатеринбург или Asia/Yekaterinburg",
    ),
) -> dict:
    """Переводит время из UTC в указанный часовой пояс."""
    utc_dt = parse_utc_time(time)
    local_dt = utc_dt.astimezone(resolve_timezone(timezone_name))
    return {
        "utc_time": utc_dt.strftime("%H:%M"),
        "timezone": timezone_name,
        "converted_time": local_dt.strftime("%H:%M"),
        "converted_datetime": local_dt.isoformat(timespec="seconds"),
    }
