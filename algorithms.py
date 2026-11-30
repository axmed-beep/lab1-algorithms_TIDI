"""Four algorithms for finding a common element in two sorted integer arrays."""


def two_pointers(a, b):
    """Two pointers. Time: O(M + N), extra space: O(1)."""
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
    """Return True if value is in sorted arr. Time: O(log N), space: O(1)."""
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
    """Binary-search every item of the shorter array in the longer one."""
    if len(a) > len(b):
        a, b = b, a
    for value in a:
        if binary_search(b, value):
            return True
    return False


def exponential_lower_bound(arr, value, start):
    """Find the first index >= value, searching exponentially from start.

    The returned index is in [start, len(arr)]. The array must be sorted.
    """
    n = len(arr)
    if start >= n:
        return n
    if arr[start] >= value:
        return start

    # arr[start] < value. Find an upper bound by doubling the offset.
    bound = 1
    while start + bound < n and arr[start + bound] < value:
        bound *= 2

    left = start + bound // 2 + 1
    right = min(start + bound + 1, n)  # exclusive
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid
    return left


def exponential_search_intersection(a, b):
    """Galloping/exponential search with a forward-only cursor.

    For M <= N, the total search work is O(M log(2N/M)) in the worst case;
    extra space is O(1).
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
    """Return first index i in [left, right) with arr[i] >= value."""
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < value:
            left = mid + 1
        else:
            right = mid
    return left


def divide_and_conquer_intersection(a, b):
    """Divide-and-conquer / double binary search.

    Time: O(M log(2N/M)) for M <= N; recursion stack: O(log M).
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

        # All values in a[a_left:a_mid] are < value; all values in
        # a[a_mid+1:a_right] are > value. Their possible b-ranges split at b_pos.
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
