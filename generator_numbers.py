"""Генерація чисел із тексту та підрахунок їх суми."""

import re
from typing import Callable, Generator

NUMBER_PATTERN = re.compile(r"(?<!\S)\d+(?:\.\d+)?(?!\S)")


def generator_numbers(text: str) -> Generator[float, None, None]:
    """Повертає генератор чисел, знайдених у тексті."""
    if not isinstance(text, str):
        raise TypeError("text має бути рядком")

    if not text.strip():
        raise ValueError("text не може бути порожнім")

    matches = list(NUMBER_PATTERN.finditer(text))
    if not matches:
        raise ValueError("У тексті не знайдено жодного числа")

    for match in matches:
        yield float(match.group())


def sum_profit(text: str, func: Callable[[str], Generator[float, None, None]]) -> float:
    """Обчислює суму чисел у тексті за допомогою функції-генератора."""
    if not callable(func):
        raise TypeError("func має бути функцією")

    return sum(func(text))
