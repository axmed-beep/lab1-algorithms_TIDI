"""Пять графиков по двум прогонам и отдельному подсчёту сравнений."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator, FuncFormatter

from datasets import SIZES, DRAWS, HITS

STYLES = {
    "pointers": ("Два указателя", "#1766A1", "o"),
    "binary": ("Бинарный", "#B74908", "s"),
    "exponential": ("Экспоненциальный", "#7646A5", "^"),
    "double": ("Двойной", "#007967", "D"),
}
INK = "#162F44"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": "#B3C3CD",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "legend.fontsize": 11,
                     "axes.axisbelow": True, "axes.titlesize": 13})


def load(folder, file, field):
    """Для каждой конфигурации читаем четыре числа или итог двух прогонов."""
    values = defaultdict(dict)
    with (folder / file).open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            key = (r["scenario"], int(r["m"]), int(r["n"]), int(r["draw"]))
            if field == "main":
                values[key] = (r["main"], r["repeat"], int(r["both_separated"]))
            else:
                values[key][r["algorithm"]] = float(r[field])
    return values


def number(x, pos=None):
    return f"{x:,g}".replace(",", " ").replace(".", ",")


def axes(ax, xvalues, yvalues):
    # Для положения совпадения ось Y содержит названия сценариев.
    for axis, ticks in [(ax.xaxis, xvalues), (ax.yaxis, yvalues)]:
        if ticks:
            if axis is ax.xaxis:
                ax.set_xscale("log", base=2)
            else:
                ax.set_yscale("log")
            axis.set_ticks(ticks)
            axis.set_major_formatter(FuncFormatter(number))
            axis.set_minor_locator(NullLocator())
    ax.grid(color="#DBE4EB", linewidth=0.8)
    ax.tick_params(length=0, pad=6, labelsize=10.5)


def legend(fig):
    handles = [Line2D([], [], color=color, marker=marker, lw=0, ms=8, label=label)
               for label, color, marker in STYLES.values()]
    fig.legend(handles=handles, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 0.91),
               handletextpad=0.1, columnspacing=1.3)


def finish(fig, out, name, title):
    fig.suptitle(title, weight="bold", y=0.99, fontsize=15)
    fig.savefig(out / name, dpi=190, facecolor="white", bbox_inches="tight", pad_inches=0.17)
    plt.close(fig)


def winners(out, stability):
    fig, ax = plt.subplots(figsize=(10.5, 5))
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.22, top=0.77)
    axes(ax, [2**i for i in range(0, 19, 2)], SIZES)
    for key, (name, other, clear) in stability.items():
        scenario, m, n, draw = key
        if scenario != "uniform" or n not in SIZES:
            continue
        _, color, marker = STYLES[name]
        if name != other:
            ax.plot(m, n, "x", color=INK, ms=9, mew=2)
        else:
            face = color if clear else "white"
            ax.plot(m, n, marker, ms=8, mec=color, mew=1.6, mfc=face)
    ax.margins(x=0.035, y=0.09)
    ax.set(xlabel="Длина короткого массива M", ylabel="Длина длинного массива N")
    legend(fig)
    fig.text(0.54, 0.04, "Закрашено — квартильные интервалы лидера отделены в обоих прогонах.\n"
             "Контур — есть перекрытие. Крест — минимум у разных методов.", ha="center", fontsize=11)
    finish(fig, out, "01_map.png", "Минимум времени на равномерных данных без совпадений")


def transitions(out, main, repeat):
    n = 65536
    fig, panels = plt.subplots(1, 2, figsize=(10.5, 4.7))
    fig.subplots_adjust(left=0.08, right=0.975, top=0.70, bottom=0.17, wspace=0.23)
    settings = [
        ([1, 2, 3, 4, 6, 8, 12, 16], [0.9, 0.95, 1, 1.05, 1.1],
         "double", "binary", "Двойной / бинарный"),
        ([2048, 4096, 8192, 16384, 32768, 65536], [0.4, 0.6, 1, 1.5, 2, 3],
         "pointers", "double", "Два указателя / двойной"),
    ]
    for ax, (ms, yt, num, den, title) in zip(panels, settings):
        axes(ax, ms, yt)
        ax.axhline(1, color=INK, lw=1.2, ls=":")
        for data, color, mark, label in [(main, "#1B6086", "o-", "Основной прогон"),
                                        (repeat, "#C64F11", "s--", "Повторный прогон")]:
            times = [data["uniform", m, n, 0] for m in ms]
            ax.plot(ms, [v[num]/v[den] for v in times], mark, color=color, ms=6,
                    lw=1.7, mfc="white", mew=1.6, label=label)
        ax.set_title(title, pad=10)
        ax.set_xlabel("M, элементов")
        ax.margins(y=0.12, x=0.07)
    panels[0].set_ylabel("Отношение медиан, раз")
    fig.legend(*panels[0].get_legend_handles_labels(), loc="upper center",
               bbox_to_anchor=(0.5, 0.91), ncol=2)
    finish(fig, out, "02_ratios.png", "Две смены лидера при N = 65 536 без совпадений")


def growth(out, main, counts):
    fig, panels = plt.subplots(1, 2, figsize=(10.5, 4.9))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.70, bottom=0.16, wspace=0.29)
    ns = [2**i for i in range(8, 19)]
    for ax, data, title, yt in zip(panels, [main, counts],
                                   ["Медиана, мкс на вызов", "Сравнения значений за вызов"],
                                   [[10, 100, 1000, 10000], [300, 1000, 10000, 100000, 500000]]):
        axes(ax, ns[::2], yt)
        for name, (_, color, marker) in STYLES.items():
            ax.plot(ns, [data["uniform", 64, n, 0][name] for n in ns],
                    marker=marker, ms=5, linewidth=1.9, color=color)
        ax.set_title(title, pad=10)
        ax.set_xlabel("N, элементов")
    legend(fig)
    finish(fig, out, "04_growth.png", "Рост N при M = 64 на равномерных данных без совпадений")


def placement(out, main):
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    fig.subplots_adjust(left=0.25, right=0.97, top=0.77, bottom=0.14)
    axes(ax, [0.05, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000, 3000], None)
    labels = ["Первый (0)", "Четверть (16)", "Середина (32)", "Три четверти (48)",
              "Последний (63)", "Нет, весь диапазон", "Нет, префикс"]
    for i, scenario in enumerate((*HITS, "uniform", "prefix")):
        for j, (name, (_, color, marker)) in enumerate(STYLES.items()):
            x = main[scenario, 64, 65536, 0][name]
            ax.plot(x, i + (j-1.5)*0.14, marker, color=color, ms=7.5)
    ax.set_yticks(range(7), labels)
    ax.invert_yaxis()
    ax.axhline(4.5, color="#8197A9", lw=1)
    ax.set_xlabel("Медианное время одного вызова, мкс")
    legend(fig)
    finish(fig, out, "05_position.png", "Положение совпадения в A при M = 64 и N = 65 536")


def random_inputs(out, main):
    fig, panels = plt.subplots(1, 2, figsize=(10.5, 4.7), sharey=True)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.78, bottom=0.23, wspace=0.09)
    ms = [1, 2, 4, 8, 16, 64]
    for ax, n in zip(panels, (10007, 100003)):
        axes(ax, ms, [0.8, 0.9, 1, 1.1, 1.2])
        ax.set_title(f"N = {number(n)}", pad=10)
        ax.set_xlabel("M, элементов")
        ax.axhline(1, color=INK, ls=":", lw=1)
        for m in ms:
            times = [main["random", m, n, d] for d in DRAWS]
            ratios = [v["double"]/v["binary"] for v in times]
            ax.plot([m]*len(ratios), ratios, "o", ms=7, mfc="none", mec="#196A99", mew=1.3)
            ax.plot(m, median(ratios), "_", color="#C64F11", ms=17, mew=2.6)
        ax.margins(x=0.08, y=0.12)
    panels[0].set_ylabel("Двойной / бинарный, раз")
    fig.text(0.54, 0.025, "Кружок — одна из пяти выборок. Черта — медиана отношений. "
             "Выше 1 быстрее бинарный.", ha="center", fontsize=11)
    finish(fig, out, "03_random.png", "Случайные ранги без совпадений при малых M")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    out = args.first / "plots"
    out.mkdir(exist_ok=True)
    a = load(args.first, "summary.csv", "median_us")
    b = load(args.second, "summary.csv", "median_us")
    winners(out, load(args.first, "stability.csv", "main"))
    transitions(out, a, b)
    growth(out, a, load(args.first, "comparisons.csv", "comparisons"))
    placement(out, a)
    random_inputs(out, a)
    print(f"Графики сохранены в {out}")


if __name__ == "__main__":
    main()
