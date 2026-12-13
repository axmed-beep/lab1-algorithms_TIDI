"""Измерение вне генерации данных. По умолчанию пишет в отдельный каталог run/."""
import argparse
import csv
import gc
import hashlib
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from random import Random

from algorithms import ALGORITHMS
from datasets import SEED, HITS, cases, make_arrays

ROUNDS = 12
TARGET_NS = 2_000_000
KEYS = ["scenario", "m", "n", "draw"]
COLUMNS = KEYS + ["round", "order", "algorithm", "calls", "elapsed_ns", "expected"]


def measure(search, a, b, count):
    """Только цикл вызовов. Постоянная цена двух чтений таймера на пакет."""
    batch = range(count)
    start = time.perf_counter_ns()
    for _ in batch:
        search(a, b)
    return time.perf_counter_ns() - start


def calibrate(search, a, b):
    """Увеличиваем пробный пакет до 0,5 мс и оцениваем число вызовов на 2 мс."""
    count = 1
    elapsed = measure(search, a, b, count)
    while elapsed < TARGET_NS // 4:
        count *= 4
        elapsed = measure(search, a, b, count)
    return max(1, round(count * TARGET_NS / elapsed))


def schedule(rng):
    # За четыре раунда каждый метод один раз занимает каждое место.
    names = list(ALGORITHMS)
    for _ in range(ROUNDS // len(names)):
        rng.shuffle(names)
        for k in range(len(names)):
            yield names[k:] + names[:k]


def run_case(key, rng, writer):
    a, b = make_arrays(*key)
    expected = not set(a).isdisjoint(b)
    if expected != (key[0] in HITS):
        raise ValueError(f"Ошибка генерации {key}")
    counts = {}
    for name, search in ALGORITHMS.items():
        if search(a, b) is not expected:
            raise ValueError(f"Неверный ответ {name}, {key}")
        counts[name] = calibrate(search, a, b)

    for r, order in enumerate(schedule(rng), 1):
        for slot, name in enumerate(order, 1):
            count = counts[name]
            elapsed = measure(ALGORITHMS[name], a, b, count)
            writer.writerow((*key, r, slot, name, count, elapsed, int(expected)))


def source_hashes():
    base = Path(__file__).parent
    return {f: hashlib.sha256((base / f).read_bytes()).hexdigest()
            for f in ("algorithms.py", "datasets.py", "benchmark.py")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("run"))
    parser.add_argument("--cpu", default=platform.processor() or "unknown")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    inputs = list(cases())
    rng = Random(SEED)
    rng.shuffle(inputs)
    info = dict(python=sys.version, implementation=platform.python_implementation(),
                system=platform.platform(), machine=platform.machine(), cpu=args.cpu,
                timer=vars(time.get_clock_info("perf_counter")), seed=SEED,
                rounds=ROUNDS, target_ns=TARGET_NS, cases=len(inputs),
                source_sha256=source_hashes(), started_utc=datetime.now(timezone.utc).isoformat())

    # Режим x защищает предыдущие результаты от перезаписи.
    with (args.out / "raw.csv").open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        was_enabled = gc.isenabled()
        gc.disable()
        try:
            for i, key in enumerate(inputs, 1):
                run_case(key, rng, writer)
                if i % 25 == 0:
                    print(f"{i}/{len(inputs)}", flush=True)
        finally:
            if was_enabled:
                gc.enable()
    info["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (args.out / "environment.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"Готово. Входов {len(inputs)}, пакетов {len(inputs)*ROUNDS*len(ALGORITHMS)}")


if __name__ == "__main__":
    main()
