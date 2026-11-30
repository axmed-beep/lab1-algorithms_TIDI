"""Четыре алгоритма поиска общего элемента в двух отсортированных массивах целых чисел."""


def two_pointers(a, b):
    """Два указателя. Время: O(M + N), дополнительная память: O(1)."""
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            return True
        if a[i] < b[j]:
            i += 1
        else:
            j += 1
    return False


def binary_search(arr, value):
    """Возвращает True, если элемент найден. Время: O(log N), память: O(1)."""
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == value:
            return True
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid - 1
    return False


def binary_search_intersection(a, b):
    """Бинарный поиск каждого элемента меньшего массива в большем."""
    if len(a) > len(b):
        a, b = b, a
    for value in a:
        if binary_search(b, value):
            return True
    return False


def exponential_lower_bound(arr, value, start):
    """Поиск индекса первого элемента, не меньшего value,
    экспоненциальным поиском от позиции start.

    Возвращаемый индекс находится в диапазоне [start, len(arr)].
    Массив должен быть отсортирован.
    """
    n = len(arr)
    if start >= n:
        return n
    if arr[start] >= value:
        return start

    # arr[start] < value. Находим верхнюю границу, удваивая шаг.
    bound = 1
    while start + bound < n and arr[start + bound] < value:
        bound *= 2

    left = start + bound // 2 + 1
    right = min(start + bound + 1, n)  # Правая граница не включается
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid
    return left


def exponential_search_intersection(a, b):
    """Экспоненциальный поиск с указателем, движущимся только вперёд.

    При M <= N сложность в худшем случае составляет O(M log(2N/M)).
    Дополнительная память: O(1).
    """
    if len(a) > len(b):
        a, b = b, a

    cursor = 0
    for value in a:
        cursor = exponential_lower_bound(b, value, cursor)
        if cursor < len(b) and b[cursor] == value:
            return True
    return False


def lower_bound(arr, value, left, right):
    """Возвращает индекс первого элемента, не меньшего value,
    в диапазоне [left, right), или right, если такого элемента нет.
    """
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid
    return left


def divide_and_conquer_intersection(a, b):
    """Метод разделяй и властвуй / двойной бинарный поиск.

    Время: O(M log(2N/M)) при M <= N.
    Память стека рекурсии: O(log M).
    """
    if len(a) > len(b):
        a, b = b, a

    def solve(a_left, a_right, b_left, b_right):
        if a_left >= a_right or b_left >= b_right:
            return False

        a_mid = (a_left + a_right) // 2
        value = a[a_mid]
        b_pos = lower_bound(b, value, b_left, b_right)

        if b_pos < b_right and b[b_pos] == value:
            return True

        # Элементы левой части не больше value,
        # а элементы правой части не меньше value.
        # Разделяем диапазон второго массива по позиции b_pos.
        return (
            solve(a_left, a_mid, b_left, b_pos)
            or solve(a_mid + 1, a_right, b_pos, b_right)
        )

    return solve(0, len(a), 0, len(b))

ALGORITHMS = {
    "Два указателя": two_pointers,
    "Бинарный поиск": binary_search_intersection,
    "Экспоненциальный поиск": exponential_search_intersection,
    "Двойной бинарный": divide_and_conquer_intersection,
}
