"""Головна точка входу для всіх режимів застосунку."""

from __future__ import annotations

from typing import Callable

from app_utils import (
    EXIT_COMMAND,
    SERVICE_COMMANDS,
    handle_runtime_errors,
    is_system_command,
)
from bot_contacts import run_contact_bot
from caching_fibonacci import caching_fibonacci
from generator_numbers import generator_numbers, sum_profit
from parse_log import (
    count_logs_by_level,
    display_log_counts,
    display_log_details,
    filter_logs_by_level,
    load_logs,
)

MenuHandler = Callable[[], None]


def _read_input(prompt: str) -> str:
    return input(prompt).strip()


def _prompt_or_return(prompt: str, cancel_message: str) -> str | None:
    try:
        return _read_input(prompt)
    except (EOFError, KeyboardInterrupt):
        print(cancel_message)
        return None


@handle_runtime_errors
def process_fibonacci_value(fibonacci: Callable[[int], int], user_input: str) -> str:
    """Обробляє введення для сервісу чисел Фібоначчі."""
    if is_system_command(user_input):
        raise ValueError("Спочатку вийдіть з поточного режиму командою 'exit'.")

    number = int(user_input)
    return f"Fibonacci({number}) = {fibonacci(number)}"


@handle_runtime_errors
def process_profit_text(user_input: str) -> str:
    """Обробляє текст для сервісу підрахунку чисел."""
    if is_system_command(user_input):
        raise ValueError("Спочатку вийдіть з поточного режиму командою 'exit'.")

    total = sum_profit(user_input, generator_numbers)
    return f"Загальна сума чисел: {total}"


@handle_runtime_errors
def process_log_file(file_path: str, filter_level: str) -> None:
    """Завантажує логи, виводить статистику та деталі за рівнем."""
    if is_system_command(file_path):
        raise ValueError("Спочатку вийдіть з поточного режиму командою 'exit'.")
    if filter_level and is_system_command(filter_level):
        raise ValueError("Спочатку вийдіть з поточного режиму командою 'exit'.")

    logs = load_logs(file_path)
    if not logs:
        print("Файл логів порожній або не містить валідних записів.")
        return

    counts = count_logs_by_level(logs)
    display_log_counts(counts)

    if filter_level:
        filtered_logs = filter_logs_by_level(logs, filter_level)
        display_log_details(filtered_logs, filter_level)


def run_fibonacci() -> None:
    """Запускає інтерактивний сервіс Фібоначчі."""
    fibonacci = caching_fibonacci()

    while True:
        user_input = _prompt_or_return(
            "Введіть невід'ємне ціле число "
            "(або 'exit' для повернення до меню сервісів): ",
            "\nВвід перервано. Повернення до меню сервісів.",
        )

        if user_input is None:
            return

        if user_input.lower() == EXIT_COMMAND:
            print("Повернення до меню сервісів.")
            return

        response = process_fibonacci_value(fibonacci, user_input)
        print(response)


def run_profit_parser() -> None:
    """Запускає сервіс пошуку чисел у тексті."""
    while True:
        user_input = _prompt_or_return(
            "Введіть текст із числами "
            "(або 'exit' для повернення до меню сервісів): ",
            "\nВвід перервано. Повернення до меню сервісів.",
        )
        if user_input is None:
            return

        if user_input.lower() == EXIT_COMMAND:
            print("Повернення до меню сервісів.")
            return

        response = process_profit_text(user_input)
        print(response)


def run_log_parser() -> None:
    """Запускає сервіс аналізу лог-файлів."""
    while True:
        file_path = _prompt_or_return(
            "Введіть шлях до лог-файлу "
            "(або 'exit' для повернення до меню сервісів): ",
            "\nВвід перервано. Повернення до меню сервісів.",
        )
        if file_path is None:
            return

        if file_path.lower() == EXIT_COMMAND:
            print("Повернення до меню сервісів.")
            return

        filter_level = _prompt_or_return(
            "Введіть рівень логування INFO/DEBUG/ERROR/WARNING "
            "або натисніть Enter, щоб пропустити: ",
            "\nВвід перервано. Повернення до меню сервісів.",
        )
        if filter_level is None:
            return

        response = process_log_file(file_path, filter_level)
        if isinstance(response, str):
            print(response)


def run_services_menu() -> None:
    """Запускає меню сервісних команд."""
    services: dict[str, MenuHandler] = {
        "fib": run_fibonacci,
        "sum": run_profit_parser,
        "log": run_log_parser,
    }

    while True:
        command = _prompt_or_return(
            "Оберіть сервіс: 'fib' для Фібоначчі, "
            "'sum' для суми чисел, 'log' для аналізу логів, "
            "'exit' для повернення: ",
            "\nПовернення до головного меню.",
        )
        if command is None:
            return

        command = command.lower()
        if command == EXIT_COMMAND:
            print("Повернення до головного меню.")
            return

        if command in {"services", "bot"}:
            print("Спочатку вийдіть з меню сервісів командою 'exit'.")
        else:
            handler = services.get(command)
            if handler is None:
                available_services = ", ".join((*SERVICE_COMMANDS, EXIT_COMMAND))
                print(
                    "Помилка: невідома команда. "
                    f"Доступні команди: {available_services}."
                )
            else:
                handler()


def main() -> None:
    """Запускає головне меню застосунку."""
    modes: dict[str, MenuHandler] = {
        "services": run_services_menu,
        "bot": run_contact_bot,
    }

    while True:
        command = _prompt_or_return(
            "Оберіть режим: 'services' для сервісних команд, "
            "'bot' для бота контактів, 'exit' для виходу: ",
            "\nРоботу завершено.",
        )
        if command is None:
            return

        command = command.lower()
        if command == EXIT_COMMAND:
            print("Роботу завершено.")
            return

        handler = modes.get(command)
        if handler is None:
            print("Помилка: невідома команда. Спробуйте 'services', 'bot' або 'exit'.")
        else:
            handler()


if __name__ == "__main__":
    main()
