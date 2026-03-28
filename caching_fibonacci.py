"""Обчислення чисел Фібоначчі з кешуванням."""


def caching_fibonacci():
    """Створює та повертає функцію Fibonacci з кешуванням."""
    cache = {}

    def fibonacci(n):
        """Обчислює n-те число Фібоначчі."""
        if not isinstance(n, int):
            raise TypeError("n має бути цілим числом")

        if n < 0:
            raise ValueError("n не може бути від'ємним")

        if n <= 0:
            return 0
        if n == 1:
            return 1

        if n in cache:
            return cache[n]

        cache[n] = fibonacci(n - 1) + fibonacci(n - 2)
        return cache[n]

    return fibonacci
