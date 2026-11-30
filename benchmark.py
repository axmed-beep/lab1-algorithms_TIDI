"""Сравнение времени работы всех алгоритмов."""
import statistics
import time
import pandas as pd

from algorithms import ALGORITHMS

SIZES = [100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600]
REPEATS = 7
NUMBER = 30  # Количество запусков для одного замера


def make_arrays(m, n, scenario):
    """Создание отсортированных массивов для трёх сценариев."""
    if scenario == "Нет общих элементов":
        # Первый массив состоит из чётных чисел, второй из нечётных
        a = list(range(0, 2 * m, 2))
        b = list(range(1, 2 * n + 1, 2))
    elif scenario == "Общий элемент в начале":
        a = list(range(0, 2 * m, 2))
        b = list(range(0, 2 * n, 2))
    elif scenario == "Общий элемент в конце короткого":
        a = list(range(0, 2 * m, 2))
        b = list(range(1, 2 * n + 1, 2))
        # Добавляем последний элемент первого массива во второй
        # и сохраняем порядок сортировки
        value = a[-1] if a else None
        if value is not None:
            b = sorted(b[:-1] + [value])
    else:
        raise ValueError(f"Неизвестный сценарий: {scenario}")
    return a, b


def benchmark():
    rows = []
    scenarios = [
        "Нет общих элементов",
        "Общий элемент в начале",
        "Общий элемент в конце короткого",
    ]

    for ratio in [1, 4, 10, 100]:
        for n in SIZES:
            m = max(1, n // ratio)
            for scenario in scenarios:
                a, b = make_arrays(m, n, scenario)
                expected = not set(a).isdisjoint(b)
                print(f"M={len(a)}, N={len(b)}, сценарий: {scenario}")
                for name, algorithm in ALGORITHMS.items():
                    # Проверяем правильность алгоритма перед замером
                    assert algorithm(a, b) is expected
                    samples = []
                    for _ in range(REPEATS):
                        start = time.perf_counter()
                        for _ in range(NUMBER):
                            algorithm(a, b)
                        samples.append((time.perf_counter() - start) / NUMBER)
                    median_time = statistics.median(samples)
                    rows.append({
                        "M": len(a),
                        "N": len(b),
                        "Scenario": scenario,
                        "Algorithm": name,
                        "Time_seconds": median_time,
                    })
                    print(f"  {name}: {median_time:.8g} с")

    data = pd.DataFrame(rows)
    data.to_csv("lab1_raw_data.csv", index=False)
    print("\nСырые данные сохранены в lab1_raw_data.csv")
    return data


if __name__ == "__main__":
    benchmark()
