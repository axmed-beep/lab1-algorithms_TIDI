"""Отдельные проверки числа сравнений и стоимости пустого цикла."""
import argparse
from time import perf_counter_ns
from pathlib import Path

from algorithms import ALGORITHMS
from analyze import write_csv
from benchmark import KEYS, ROUNDS, measure
from datasets import cases, make_arrays, HITS


class Key:
    comparisons = 0

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        Key.comparisons += 1
        return self.value < other.value

    def __ge__(self, other):
        Key.comparisons += 1
        return self.value >= other.value

    def __eq__(self, other):
        Key.comparisons += 1
        return self.value == other.value


def count_all():
    for key in sorted(cases()):
        a, b = make_arrays(*key)
        left = [Key(x) for x in a]
        right = [Key(x) for x in b]
        for name, search in ALGORITHMS.items():
            Key.comparisons = 0
            if search(left, right) is not (key[0] in HITS):
                raise ValueError(f"Ошибка при подсчёте {name}, {key}")
            yield (*key, name, Key.comparisons)


def empty_call(a, b):
    return False


def overhead():
    count = 100_000
    a, b = [0], [1]
    rows = []
    for r in range(ROUNDS + 1):
        batch = range(count)
        start = perf_counter_ns()
        for _ in batch:
            pass
        loop = perf_counter_ns() - start
        empty = measure(empty_call, a, b, count)
        if r:  # Пропускаем прогрев.
            rows.append([r, count, loop, empty])
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    write_csv(args.folder / "comparisons.csv", KEYS + ["algorithm", "comparisons"],
              count_all(), args.check)
    print("Сравнения проверены")
    # Время пустого цикла меняется. При сверке архива его не перезаписываем.
    if not args.check:
        header = ["round", "calls", "loop_ns", "loop_and_empty_call_ns"]
        write_csv(args.folder / "overhead.csv", header, overhead(), False)
