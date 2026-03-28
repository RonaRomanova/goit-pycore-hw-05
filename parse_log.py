"""Інструменти для парсингу та аналізу логів."""

from __future__ import annotations

import sys
from collections import Counter
from datetime import datetime
from typing import TextIO

from app_utils import VALID_LOG_LEVELS

LogRecord = dict[str, str]


def parse_log_line(line: str) -> LogRecord:
    """Парсить один рядок логу формату `YYYY-MM-DD HH:MM:SS LEVEL Message`."""
    if not isinstance(line, str):
        raise TypeError("line має бути рядком")

    line = line.strip()
    if not line:
        return {}

    parts = line.split(' ', 3)

    if len(parts) < 4:
        raise ValueError(f"Неправильний формат логу: {line}")

    date, time, level, message = parts

    try:
        datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M:%S")
    except ValueError as error:
        raise ValueError("Неправильний формат дати або часу") from error

    level = level.upper()
    if level not in VALID_LOG_LEVELS:
        raise ValueError(f"Невідомий рівень логування: {level}")

    if not message.strip():
        raise ValueError("Повідомлення логу не може бути порожнім")

    return {
        'date': date,
        'time': time,
        'level': level,
        "message": message,
    }


def load_logs(file_path: str, output_stream: TextIO | None = None) -> list[LogRecord]:
    """Завантажує та парсить записи логів із файлу."""
    if not isinstance(file_path, str):
        raise TypeError("file_path має бути рядком")

    if not file_path.strip():
        raise ValueError("file_path не може бути порожнім")

    logs: list[LogRecord] = []
    stream = output_stream or sys.stderr

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                try:
                    parsed_line = parse_log_line(line)
                except (TypeError, ValueError) as error:
                    print(
                        f"Попередження: Рядок {line_number} пропущено: {error}",
                        file=stream,
                    )
                    continue

                if parsed_line:
                    logs.append(parsed_line)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл не знайдено: {file_path}") from error
    except OSError as error:
        raise OSError(f"Помилка при читанні файлу: {error}") from error

    return logs


def filter_logs_by_level(logs: list[LogRecord], level: str) -> list[LogRecord]:
    """Фільтрує логи за рівнем логування."""
    if not isinstance(logs, list):
        raise TypeError("logs має бути списком")

    if not isinstance(level, str):
        raise TypeError("level має бути рядком")

    if not level.strip():
        raise ValueError("level не може бути порожнім")

    normalized_level = level.upper()
    if normalized_level not in VALID_LOG_LEVELS:
        raise ValueError(f"Невідомий рівень логування: {level}")

    return [log for log in logs if log["level"] == normalized_level]


def count_logs_by_level(logs: list[LogRecord]) -> dict[str, int]:
    """Підраховує кількість записів для кожного рівня логування."""
    if not isinstance(logs, list):
        raise TypeError("logs має бути списком")

    for log in logs:
        if not isinstance(log, dict):
            raise TypeError("Кожен запис логу має бути словником")
        if "level" not in log:
            raise ValueError("У записі логу відсутній ключ 'level'")

    return dict(Counter(log["level"] for log in logs))


def display_log_counts(counts: dict[str, int]) -> None:
    """Виводить таблицю з кількістю записів для кожного рівня."""
    if not isinstance(counts, dict):
        raise TypeError("counts має бути словником")

    print("\nСтатистика логів:")
    print("-" * 50)
    print(f"{'Рівень логування':<20} | {'Кількість':<10}")
    print("-" * 50)

    for level in VALID_LOG_LEVELS:
        count = counts.get(level, 0)
        print(f"{level:<20} | {count:<10}")

    print("-" * 50)
    print(f"{'ВСЬОГО':<20} | {sum(counts.values()):<10}")
    print()


def display_log_details(logs: list[LogRecord], level: str) -> None:
    """Виводить детальну інформацію про логи певного рівня."""
    if not isinstance(logs, list):
        raise TypeError("logs має бути списком")

    if not isinstance(level, str):
        raise TypeError("level має бути рядком")

    if not level.strip():
        raise ValueError("level не може бути порожнім")

    print(f"Деталі логів для рівня '{level.upper()}':")
    print("-" * 60)

    for log in logs:
        print(f"{log['date']} {log['time']} - {log['message']}")

    if not logs:
        print(f"Записи рівня '{level.upper()}' не знайдено.")

    print()
