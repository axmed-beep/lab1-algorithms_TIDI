"""Построение графиков по результатам экспериментов."""
import pandas as pd
import matplotlib.pyplot as plt


def main():
    data = pd.read_csv("lab1_raw_data.csv")
    scenarios = list(data["Scenario"].unique())

    # Определяем соотношение размеров массивов
    data["Ratio"] = (data["N"] / data["M"]).round().astype(int)

    for ratio in [1, 4, 10, 100]:
        part_ratio = data[data["Ratio"] == ratio]

        for index, scenario in enumerate(scenarios, start=1):
            plt.figure(figsize=(10, 6))
            part_scenario = part_ratio[
                part_ratio["Scenario"] == scenario
            ]

            # Строим линию для каждого алгоритма
            for name in data["Algorithm"].unique():
                part = part_scenario[
                    part_scenario["Algorithm"] == name
                ].sort_values("N")

                plt.plot(
                    part["N"], part["Time_seconds"],
                    marker="o", label=name
                )

            plt.xscale("log", base=2)
            plt.yscale("log")
            plt.xlabel("Размер большего массива N")
            plt.ylabel("Медианное время, секунды")
            plt.title(
                f"{scenario}\nСоотношение M:N = 1:{ratio}"
            )
            plt.legend()
            plt.grid(True, which="both", linestyle="--", alpha=0.5)
            plt.tight_layout()

            # Сохраняем график
            filename = f"lab1_comparison_{ratio}_{index}.png"
            plt.savefig(filename, dpi=180)
            plt.close()
            print(f"Сохранён график: {filename}")


if __name__ == "__main__":
    main()