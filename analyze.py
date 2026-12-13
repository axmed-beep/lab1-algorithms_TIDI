"""Сверяем пакеты с планом и сравниваем два запуска."""
import argparse
import csv
import json
from pathlib import Path
from random import Random
from statistics import median, quantiles

from algorithms import ALGORITHMS
from benchmark import COLUMNS, KEYS, ROUNDS, TARGET_NS, schedule, source_hashes
from datasets import SEED, HITS, cases


def read_times(folder):
    info = json.loads((folder / "environment.json").read_text(encoding="utf-8"))
    plan = list(cases())
    if info["source_sha256"] != source_hashes():
        raise ValueError("Исходники отличаются от версии, на которой сделаны замеры")
    if (info["rounds"] != ROUNDS or info["seed"] != SEED
            or info["cases"] != len(plan) or info["target_ns"] != TARGET_NS):
        raise ValueError("Параметры запуска отличаются от плана")

    rng = Random(SEED)
    rng.shuffle(plan)
    times = {}
    with (folder / "raw.csv").open(encoding="utf-8", newline="") as file:
        rows = csv.reader(file)
        if next(rows) != COLUMNS:
            raise ValueError("Неизвестный формат raw.csv")
        for key in plan:
            times[key] = {name: [] for name in ALGORITHMS}
            calls = {}
            for r, order in enumerate(schedule(rng), 1):
                for slot, name in enumerate(order, 1):
                    row = next(rows, [])
                    plan_row = [str(x) for x in (*key, r, slot, name)]
                    if len(row) != len(COLUMNS) or row[:7] != plan_row:
                        raise ValueError(f"Нарушен план возле строки {rows.line_num}")
                    count, ns, expected = map(int, row[7:])
                    if count < 1 or ns < 1 or expected != int(key[0] in HITS):
                        raise ValueError(f"Ошибка пакета в строке {rows.line_num}")
                    if r == 1:
                        calls[name] = count
                    if calls[name] != count:
                        raise ValueError(f"Изменилась длина пакета для {key}, {name}")
                    times[key][name].append(ns / count / 1000)
        if next(rows, None) is not None:
            raise ValueError("Лишние измерения")
    return times


def write_csv(path, header, rows, check):
    if check:
        with path.open(encoding="utf-8", newline="") as file:
            table = list(csv.reader(file))
        expected = [header]
        for row in rows:
            expected.append([str(value) for value in row])
        if table != expected:
            raise ValueError(f"Файл {path} не совпадает с пересчётом")
    else:
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)


def summarize(folder, check):
    times = read_times(folder)
    summary = []
    leaders = {}
    for key in sorted(times):
        medians, first8, lower, upper = {}, {}, {}, {}
        for name in ALGORITHMS:
            samples = times[key][name]
            q1, med, q3 = quantiles(samples, n=4, method="inclusive")
            summary.append([*key, name, med, q1, q3])
            medians[name] = med
            first8[name] = median(samples[:8])
            lower[name] = q1
            upper[name] = q3

        best = min(medians, key=medians.get)
        early = min(first8, key=first8.get)
        separated = True
        for other in ALGORITHMS:
            if other != best and upper[best] >= lower[other]:
                separated = False
        leaders[key] = (best, early, separated)

    header = KEYS + ["algorithm", "median_us", "q1_us", "q3_us"]
    write_csv(folder / "summary.csv", header, summary, check)
    print(folder, "пакетов", len(summary) * ROUNDS, "медиан", len(summary))
    return leaders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    first = summarize(args.first, args.check)
    second = summarize(args.second, args.check)
    rows = []
    for key in first:
        a, early, clear_a = first[key]
        b, _, clear_b = second[key]
        same = a == b
        clear = same and clear_a and clear_b
        rows.append([*key, a, b, early, int(same), int(clear)])
        if not same:
            print("Разные минимумы", key, a, b)
    header = KEYS + ["main", "repeat", "main_first8", "same", "both_separated"]
    write_csv(args.first / "stability.csv", header, rows, args.check)
    print("Совпали после 8 и 12 раундов", sum(row[4] == row[6] for row in rows))
    print("Совпали в обоих запусках", sum(row[7] for row in rows))
    print("Совпали и отделены по квартилям", sum(row[8] for row in rows))


if __name__ == "__main__":
    main()
