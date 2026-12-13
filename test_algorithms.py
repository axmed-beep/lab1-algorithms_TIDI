"""Проверка поиска пересечения и границ. Запуск: python3 -m unittest -v test_algorithms"""

import random
from collections import Counter
import unittest
from bisect import bisect_left
from itertools import combinations_with_replacement

from algorithms import ALGORITHMS, exponential_lower_bound, lower_bound
from benchmark import ROUNDS, schedule
from datasets import SEED, cases, make_arrays


def small_arrays():
    """Все 126 неубывающих массивов длины 0–4 над пятью значениями."""
    for size in range(5):
        for values in combinations_with_replacement(range(-2, 3), size):
            yield list(values)


class IntersectionTests(unittest.TestCase):
    def check_pair(self, a, b, expected):
        for name, search in ALGORITHMS.items():
            # У каждого алгоритма свои копии. Изменение входа тоже ошибка.
            left, right = a.copy(), b.copy()
            with self.subTest(algorithm=name, a=a, b=b):
                self.assertIs(search(left, right), expected)
                self.assertEqual(left, a)
                self.assertEqual(right, b)

    def test_registry(self):
        self.assertEqual(len(ALGORITHMS), 4)
        self.assertEqual(len(set(ALGORITHMS.values())), 4)

    def test_examples(self):
        self.check_pair([1, 2, 3], [3, 4, 5], True)
        self.check_pair([2, 4, 6], [3, 5, 7], False)
        self.check_pair([], [], False)

    def test_edges(self):
        cases = [
            ([], [1, 2], False),
            ([1, 2], [], False),
            ([0], [0], True),
            ([1], [2], False),
            ([-8, -8, -5], [-5, -2, 0], True),
            ([1, 1, 1], [1, 1], True),
            ([1, 1, 3, 3], [2, 2, 4, 4], False),
            ([-4, 0, 0, 6], [-3, 0, 0, 8], True),
            ([1, 3, 7], [2, 4, 7], True),
            ([1, 3, 4], [5, 6, 8], False),
            ([9, 10, 11], [1, 2, 3, 4], False),
            ([-10**80, 10**80], [0, 10**80], True),
        ]
        for a, b, expected in cases:
            self.check_pair(a, b, expected)

    def test_exhaustive(self):
        arrays = list(small_arrays())
        for a in arrays:
            for b in arrays:
                self.check_pair(a, b, not set(a).isdisjoint(b))

    def test_random(self):
        rng = random.Random(20261130)
        for _ in range(2000):
            # В узком диапазоне много повторов, в широком редки совпадения.
            limit = rng.choice([5, 200, 100_000])
            a = sorted(rng.randint(-limit, limit) for _ in range(rng.randint(0, 128)))
            b = sorted(rng.randint(-limit, limit) for _ in range(rng.randint(0, 128)))
            self.check_pair(a, b, not set(a).isdisjoint(b))

    def test_unequal_sizes(self):
        large = list(range(0, 2 * 131_072, 2))
        end = large[-1]
        for small in ([0], [1], [end], [end + 1], [-3, -1, 12345, end], [1, 3, 7, 9, end + 1]):
            expected = not set(small).isdisjoint(large)
            self.check_pair(small, large, expected)
            self.check_pair(large, small, expected)


class BoundaryTests(unittest.TestCase):
    def test_lower_bound(self):
        for a in small_arrays():
            for left in range(len(a) + 1):
                for right in range(left, len(a) + 1):
                    for x in range(-3, 4):
                        expected = bisect_left(a, x, left, right)
                        self.assertEqual(lower_bound(a, x, left, right), expected,
                                         (a, x, left, right))

    def test_exponential_lower_bound(self):
        for a in small_arrays():
            for start in range(len(a) + 1):
                for x in range(-3, 4):
                    expected = bisect_left(a, x, start)
                    self.assertEqual(exponential_lower_bound(a, x, start), expected,
                                     (a, x, start))

    def test_long_jumps(self):
        # Все позиции вставки от ненулевого старта, включая переходы через
        # степени двойки и случай, когда очередной шаг выходит за массив.
        a = list(range(0, 4102, 2))
        start = 7
        for x in range(a[start] - 1, a[-1] + 2):
            self.assertEqual(exponential_lower_bound(a, x, start),
                             bisect_left(a, x, start), x)


class ExperimentTests(unittest.TestCase):
    def test_schedule(self):
        plan = list(cases())
        self.assertEqual(len(plan), len(set(plan)))
        orders = list(schedule(random.Random(SEED)))
        self.assertEqual(len(orders), ROUNDS)
        for row in orders:
            self.assertCountEqual(row, ALGORITHMS.keys())
        for column in zip(*orders):
            self.assertEqual(set(Counter(column).values()), {ROUNDS // 4})

    def test_inputs(self):
        for key in cases():
            scenario, m, n, draw = key
            with self.subTest(key=key):
                a, b = make_arrays(*key)
                self.assertEqual((len(a), len(b)), (m, n))
                self.assertEqual(b, list(range(1, 2*n, 2)))
                self.assertEqual(a, sorted(set(a)))
                self.assertGreaterEqual(a[0], 0)
                self.assertLess(a[-1], 2*n)
                hits = {"first": 0, "quarter": m//4, "middle": m//2,
                        "three_quarters": 3*m//4, "last": m-1}
                common = set(a).intersection(b)
                self.assertEqual(common, {a[hits[scenario]]} if scenario in hits else set())
                ranks = [x//2 for x in a]
                if scenario == "random":
                    self.assertEqual(a, make_arrays(*key)[0])
                    self.assertGreater(draw, 0)
                elif scenario == "prefix":
                    self.assertEqual(ranks, list(range(m)))
                elif m == 1:
                    self.assertEqual(ranks, [n//2])
                else:
                    self.assertEqual((ranks[0], ranks[-1]), (0, n-1))
                    gaps = [y-x for x, y in zip(ranks, ranks[1:])]
                    self.assertLessEqual(max(gaps) - min(gaps), 1)
                for search in ALGORITHMS.values():
                    self.assertIs(search(a, b), bool(common))


if __name__ == "__main__":
    unittest.main()
