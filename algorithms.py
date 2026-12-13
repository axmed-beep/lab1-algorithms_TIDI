"""Есть ли общее целое число в двух неубывающих массивах?"""


def two_pointers(a, b):
    """Сдвигаем указатель на меньший элемент."""
    m, n = len(a), len(b)
    i = j = 0
    while i < m and j < n:
        x, y = a[i], b[j]
        if x == y:
            return True
        if x < y:
            i += 1
        else:
            j += 1
    return False


def lower_bound(arr, value, left, right):
    """Первый индекс с arr[i] >= value в [left, right) или исходный right."""
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid
    return left


def binary_search_intersection(a, b):
    """Каждый раз ищем во всём длинном массиве."""
    if len(a) > len(b):
        a, b = b, a
    n = len(b)
    for value in a:
        pos = lower_bound(b, value, 0, n)
        if pos < n and b[pos] == value:
            return True
    return False


def exponential_lower_bound(arr, value, start):
    """Ищем левую границу от start, удваивая смещение от этой позиции."""
    n = len(arr)
    if start == n or arr[start] >= value:
        return start
    step = 1
    while start + step < n and arr[start + step] < value:
        step *= 2

    # Предыдущая проба точно меньше value. Текущая уже может быть ответом.
    left = start + step // 2 + 1
    right = min(start + step, n)
    return lower_bound(arr, value, left, right)


def exponential_search_intersection(a, b):
    """Левее cursor все значения меньше текущего и будущих запросов."""
    if len(a) > len(b):
        a, b = b, a
    n = len(b)
    cursor = 0
    for value in a:
        cursor = exponential_lower_bound(b, value, cursor)
        if cursor == n:
            return False
        if b[cursor] == value:
            return True
    return False


def _divide(a, b, lo, hi, left, right):
    """Сравниваем диапазоны [lo, hi) и [left, right) без копирования."""
    if lo >= hi or left >= right:
        return False
    mid = (lo + hi) // 2
    value = a[mid]
    pos = lower_bound(b, value, left, right)
    if pos < right and b[pos] == value:
        return True

    # Совпадения с value нет. В b слева строго меньшие, справа строго большие.
    return (_divide(a, b, lo, mid, left, pos)
            or _divide(a, b, mid + 1, hi, pos, right))


def divide_and_conquer_intersection(a, b):
    """Делим короткий массив пополам, длинный — по месту вставки."""
    if len(a) > len(b):
        a, b = b, a
    return _divide(a, b, 0, len(a), 0, len(b))


ALGORITHMS = {
    "pointers": two_pointers,
    "binary": binary_search_intersection,
    "exponential": exponential_search_intersection,
    "double": divide_and_conquer_intersection,
}
