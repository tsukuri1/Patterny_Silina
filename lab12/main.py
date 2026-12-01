"""ЛР №12. Архитектурный паттерн MVC."""

import sys
import tkinter as tk
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import DEFAULT_INPUTS, describe
from common.window import TrajectoryWindow
from lab12.model import TrajectoryModel


class TrajectoryView(TrajectoryWindow):
    def show(self, result):
        self.render(result)
        self.set_message(describe(result) if result is not None else "Ожидание расчёта.")


class TrajectoryController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        view.add_action("Рассчитать", self.calculate)
        view.add_action("Сбросить", self.reset)

    def calculate(self):
        self.model.compute(self.view.read_inputs())
        self.view.show(self.model.result)

    def reset(self):
        self.model.clear()
        self.view.set_inputs(DEFAULT_INPUTS)
        self.view.show(self.model.result)


def main():
    root = tk.Tk()
    view = TrajectoryView(root, 12, "Model–View–Controller")
    TrajectoryController(TrajectoryModel(), view)
    root.mainloop()


if __name__ == "__main__":
    main()
