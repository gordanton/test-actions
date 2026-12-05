"""Эмуляция бэкенда криптобиржи.

Функция main бесконечно пишет случайные события: сделки, цены, вводы и выводы.
Между событиями короткая пауза, как будто заявки приходят одна за другой.
Строки в формате logfmt, его понимает дашборд Grafana.
"""

import os
import random
import time
from datetime import datetime, timezone

PAIRS = ("BTC-USDT", "ETH-USDT", "SOL-USDT", "TON-USDT", "DOGE-USDT")
SIDES = ("buy", "sell")
EVENTS = ("order_filled", "price_tick", "deposit", "withdrawal")
LOG_PATH = os.environ.get("LOG_PATH", "/var/log/crypto-exchange.log")


def random_event() -> str:
    """Одна строка лога со случайными числами и типом операции."""
    event = random.choice(EVENTS)
    pair = random.choice(PAIRS)
    price = round(random.uniform(0.05, 100_000), 2)
    amount = round(random.uniform(0.0001, 4), 6)
    user_id = random.randint(1000, 9999)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return (
        f"ts={now} level=info event={event} pair={pair} "
        f"side={random.choice(SIDES)} price={price} amount={amount} user_id={user_id}"
    )


def open_log():
    """Файл для Promtail. Если папки нет, пишем только в консоль."""
    try:
        return open(LOG_PATH, "a", encoding="utf-8", buffering=1)
    except OSError:
        return None


def main() -> None:
    """Постоянный поток случайных событий криптобиржи."""
    log_file = open_log()
    while True:
        line = random_event()
        print(line, flush=True)
        if log_file is not None:
            log_file.write(line + "\n")
        time.sleep(random.uniform(0.4, 1.2))


if __name__ == "__main__":
    main()
