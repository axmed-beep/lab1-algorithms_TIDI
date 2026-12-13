"""План эксперимента. Все индексы считаются с нуля."""
from random import Random

SEED = 20261213
SIZES = (256, 1024, 4096, 16384, 65536, 262144)
SMALL = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64)
HITS = ("first", "quarter", "middle", "three_quarters", "last")
DRAWS = range(1, 6)


def cases():
    """Каждый кортеж задаёт один вход для всех четырёх алгоритмов."""
    for n in SIZES:
        for m in SMALL:
            yield "uniform", m, n, 0
        m = 128
        while m <= n:
            yield "uniform", m, n, 0
            m *= 2
    # Дополнительные точки для среза с постоянным M.
    for n in SIZES[:-1]:
        for m in (8, 64, 256):
            yield "uniform", m, 2 * n, 0
    # Один и тот же размер, разные расположения ключей.
    for n in (4096, 65536):
        for m in (8, 16, 64, 256, 1024, 4096, 16384, 65536):
            if m <= n:
                for scenario in ("prefix", *HITS):
                    yield scenario, m, n, 0
    # Некруглые размеры и пять независимых выборок из диапазона рангов.
    for n in (10007, 100003):
        for m in (1, 2, 4, 8, 16, 64, 256, 1024, 4096):
            for draw in DRAWS:
                yield "random", m, n, draw


def hit_index(scenario, m):
    if scenario not in HITS:
        return None
    return (0, m // 4, m // 2, 3 * m // 4, m - 1)[HITS.index(scenario)]


def make_arrays(scenario, m, n, draw=0):
    """Нечётное b и чётное a. Для совпадения меняем ровно один элемент a."""
    if not 1 <= m <= n or scenario not in ("uniform", "prefix", "random", *HITS):
        raise ValueError("Проверьте размеры и название сценария")
    b = list(range(1, 2 * n, 2))
    if scenario == "prefix":
        ranks = range(m)
    elif scenario == "random":
        rng = Random(f"{SEED}/{n}/{m}/{draw}")
        ranks = sorted(rng.sample(range(n), m))
    elif m == 1:
        ranks = [n // 2]
    else:
        ranks = [i * (n - 1) // (m - 1) for i in range(m)]
    a = [2 * r for r in ranks]
    hit = hit_index(scenario, m)
    if hit is not None:
        a[hit] += 1
    return a, b
