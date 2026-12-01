"""ЛР №11. Стратегия и Шаблонный метод."""

import math
import sys
import tkinter as tk
from abc import ABC, abstractmethod
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import calculate, describe, parse_parameters
from common.window import TrajectoryWindow


class SamplingStrategy(ABC):
    @abstractmethod
    def fractions(self, steps):
        pass


class UniformSampling(SamplingStrategy):
    def fractions(self, steps):
        return (i / steps for i in range(steps + 1))


class CosineSampling(SamplingStrategy):
    def fractions(self, steps):
        return (
            0.5 * (1 - math.cos(math.pi * i / steps))
            for i in range(steps + 1)
        )


class TrajectoryReport(ABC):
    def build(self, raw, strategy):
        parameters = parse_parameters(raw)
        result = calculate(parameters, strategy.fractions(parameters.steps))
        return result, self.format_result(result)

    @abstractmethod
    def format_result(self, result):
        pass


class SummaryReport(TrajectoryReport):
    def format_result(self, result):
        return describe(result)


class DetailedReport(TrajectoryReport):
    def format_result(self, result):
        index, point = max(enumerate(result.points), key=lambda item: item[1][1])
        x, y = point
        return describe(result) + f"\nВысшая точка выборки №{index}: ({x:.3f}; {y:.3f}) м"


class TrajectoryController:
    def __init__(self, view):
        self.view = view
        self.strategies = {"Равномерная": UniformSampling(), "Косинусная": CosineSampling()}
        self.reports = {"Краткий": SummaryReport(), "Подробный": DetailedReport()}
        self.sampling = view.add_choice("Распределение точек", tuple(self.strategies))
        self.report = view.add_choice("Вид отчёта", tuple(self.reports))
        view.add_action("Сформировать отчёт", self.submit)

    def submit(self):
        strategy = self.strategies[self.sampling.get()]
        report = self.reports[self.report.get()]
        result, text = report.build(self.view.read_inputs(), strategy)
        self.view.render(result)
        self.view.set_message(f"{self.sampling.get()} выборка · {self.report.get()} отчёт\n{text}")


def main():
    root = tk.Tk()
    TrajectoryController(TrajectoryWindow(root, 11, "Стратегия и Шаблонный метод"))
    root.mainloop()


if __name__ == "__main__":
    main()
