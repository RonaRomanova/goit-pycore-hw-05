"""Спільні константи та декоратори для застосунку."""

from __future__ import annotations

from functools import wraps
from typing import Callable, ParamSpec, TypeVar

EXIT_COMMAND = "exit"
MAIN_MODES = {"services", "bot", EXIT_COMMAND}
SERVICE_COMMANDS = ("fib", "sum", "log")
SERVICE_MODES = set(SERVICE_COMMANDS) | {EXIT_COMMAND}
SYSTEM_COMMANDS = MAIN_MODES | SERVICE_MODES
VALID_LOG_LEVELS = ("INFO", "DEBUG", "ERROR", "WARNING")

P = ParamSpec("P")
T = TypeVar("T")


def _error_message(error: Exception, default_message: str) -> str:
    if error.args and isinstance(error.args[0], str) and error.args[0]:
        return error.args[0]
    return default_message


def input_error(func: Callable[P, str]) -> Callable[P, str]:
    """Обробляє помилки введення в командах бота контактів."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        try:
            return func(*args, **kwargs)
        except KeyError as error:
            return _error_message(error, "Контакт не знайдено.")
        except ValueError as error:
            return _error_message(error, "Невірний формат команди.")
        except IndexError as error:
            return _error_message(error, "Недостатньо аргументів для команди.")

    return wrapper


def handle_runtime_errors(func: Callable[P, T]) -> Callable[P, str | T]:
    """Повертає дружнє повідомлення замість типових runtime-помилок."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str | T:
        try:
            return func(*args, **kwargs)
        except (EOFError, KeyboardInterrupt):
            return "Ввід перервано."
        except FileNotFoundError as error:
            return f"Помилка: {error}"
        except OSError as error:
            return f"Помилка введення/виведення: {error}"
        except (TypeError, ValueError) as error:
            return f"Помилка: {error}"

    return wrapper


def is_system_command(user_input: str) -> bool:
    """Перевіряє, чи є введення системною командою меню."""
    return user_input.lower() in SYSTEM_COMMANDS - {EXIT_COMMAND}
