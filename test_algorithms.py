"""Тесты на правильность для всех четырех алгоритмов. Запуск: python test_algorithms.py"""
import itertools
import random

from algorithms import ALGORITHMS

EXAMPLES = [
    ([1, 2, 3], [3, 4, 5], True),
    ([2, 4, 6], [3, 5, 7], False),
    ([], [], False),
    ([1], [1], True),
    ([1], [2], False),
    ([1, 3, 5, 7], [2, 4, 6, 8], False),
    ([-10, -5, 0, 7], [-8, -5, 2], True),
    ([1, 1, 1], [1, 1], True),
    ([1, 1, 3, 3], [2, 2, 4], False),
    ([], [1, 2, 3], False),
    ([1, 2, 3], [], False),
    ([10**20], [-(10**20), 10**20], True),
]


def run_tests():
    checks = 0
    print("ПРОВЕРКА ПРИМЕРОВ И ГРАНИЧНЫХ СЛУЧАЕВ")
    for a, b, expected in EXAMPLES:
        for name, algorithm in ALGORITHMS.items():
            actual = algorithm(a, b)
            assert actual is expected, (
                f"{name}: a={a}, b={b}, expected={expected}, actual={actual}"
            )
            checks += 1
    print(f"Примеры пройдены: {checks} проверок")

    print("ПРОВЕРКА ПОЛНЫМ ПЕРЕБОРОМ")
    # Все отсортированные массивы без дубликатов в небольшом домене, включая пустые.
    arrays = []
    domain = range(-2, 3)
    for size in range(5):
        arrays.extend([list(x) for x in itertools.combinations(domain, size)])
    for a in arrays:
        for b in arrays:
            expected = not set(a).isdisjoint(b)
            for name, algorithm in ALGORITHMS.items():
                actual = algorithm(a, b)
                assert actual is expected, (
                    f"{name}: a={a}, b={b}, expected={expected}, actual={actual}"
                )
                checks += 1
    print(f"Полный перебор пройден; всего проверок: {checks}")

    print("ПРОВЕРКА СЛУЧАЙНЫМИ МАССИВАМИ")
    rng = random.Random(20261130)
    for _ in range(1500):
        a = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 80)))
        b = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 100)))
        expected = not set(a).isdisjoint(b)
        for name, algorithm in ALGORITHMS.items():
            actual = algorithm(a, b)
            assert actual is expected, (
                f"{name}: a={a}, b={b}, expected={expected}, actual={actual}"
            )
            checks += 1
    print(f"Случайные тесты пройдены; всего проверок: {checks}")
    print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО")


if __name__ == "__main__":
    run_tests()
