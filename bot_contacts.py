"""Команди та цикл роботи бота контактів."""

from __future__ import annotations

from typing import Callable

from app_utils import EXIT_COMMAND, SYSTEM_COMMANDS, input_error

Contacts = dict[str, str]


def _validate_args(args: list[str], expected_count: int, usage: str) -> None:
    if len(args) < expected_count:
        raise IndexError(usage)
    if len(args) > expected_count:
        raise ValueError(usage)


@input_error
def add_contact(args: list[str], contacts: Contacts) -> str:
    """Додає контакт до словника."""
    _validate_args(args, expected_count=2, usage="Використовуйте: add <name> <phone>")
    name, phone = args
    if not name.strip() or not phone.strip():
        raise ValueError("Ім'я та телефон не можуть бути порожніми.")

    contacts[name.lower()] = phone
    return "Контакт додано."


@input_error
def change_contact(args: list[str], contacts: Contacts) -> str:
    """Оновлює номер телефону для наявного контакту."""
    _validate_args(
        args,
        expected_count=2,
        usage="Використовуйте: change <name> <phone>",
    )
    name, phone = args
    normalized_name = name.lower()

    if normalized_name not in contacts:
        raise KeyError("Контакт не знайдено.")

    contacts[normalized_name] = phone
    return "Контакт оновлено."


@input_error
def show_phone(args: list[str], contacts: Contacts) -> str:
    """Повертає телефон контакту за ім'ям."""
    _validate_args(args, expected_count=1, usage="Використовуйте: phone <name>")
    name = args[0].lower()
    return contacts[name]


def show_all(contacts: Contacts) -> str:
    """Повертає всі контакти у вигляді таблиці."""
    if not contacts:
        return "Контактів не збережено."

    name_header = "Ім'я"
    phone_header = "Телефон"
    formatted_contacts = [
        (name.capitalize(), phone) for name, phone in contacts.items()
    ]

    name_width = max(len(name_header), *(len(name) for name, _ in formatted_contacts))
    phone_width = max(
        len(phone_header),
        *(len(phone) for _, phone in formatted_contacts),
    )

    border = f"+-{'-' * name_width}-+-{'-' * phone_width}-+"
    header = (
        f"| {name_header.ljust(name_width)} | "
        f"{phone_header.ljust(phone_width)} |"
    )

    lines = [border, header, border]
    for name, phone in formatted_contacts:
        lines.append(f"| {name.ljust(name_width)} | {phone.ljust(phone_width)} |")

    lines.append(border)
    return "\n".join(lines)


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """Розбиває введений рядок на команду та аргументи."""
    parts = user_input.strip().split()
    if not parts:
        return "", []

    command, *args = parts
    return command.lower(), args


def handle_command(command: str, args: list[str], contacts: Contacts) -> str:
    """Повертає результат виконання команди бота."""
    commands: dict[str, Callable[..., str]] = {
        "hello": lambda *_: "Як я можу допомогти?",
        "add": add_contact,
        "change": change_contact,
        "phone": show_phone,
        "all": lambda _, book: show_all(book),
    }

    if not command:
        return "Введіть команду."

    handler = commands.get(command)
    if handler is None:
        return "Невідома команда."

    return handler(args, contacts)


def run_contact_bot() -> None:
    """Запускає бота в інтерактивному режимі."""
    contacts: Contacts = {}

    print("Привіт, ласкаво просимо до бота контактів!")

    while True:
        try:
            user_input = input("Введіть команду бота: ")
        except (EOFError, KeyboardInterrupt):
            print("\nПовернення до головного меню.")
            break

        command, args = parse_input(user_input)

        if command == EXIT_COMMAND:
            print("Повернення до головного меню.")
            break

        if command in SYSTEM_COMMANDS:
            print("Спочатку вийдіть з режиму бота командою 'exit'.")
            continue

        print(handle_command(command, args, contacts))
