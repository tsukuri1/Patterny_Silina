"""ЛР №8. Цепочка обязанностей."""

import sys
import tkinter as tk
from abc import ABC, abstractmethod
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import Parameters, calculate, describe, read_angle, read_speed, read_steps
from common.window import TrajectoryWindow


class ValidationHandler(ABC):
    def __init__(self, successor=None):
        self.successor = successor

    def handle(self, raw, parsed, trace):
        try:
            self.check(raw, parsed)
        except ValueError:
            trace.append(f"{self.label}: ошибка")
            raise
        trace.append(f"{self.label}: OK")
        if self.successor is not None:
            self.successor.handle(raw, parsed, trace)

    @abstractmethod
    def check(self, raw, parsed):
        pass


class SpeedHandler(ValidationHandler):
    label = "Скорость"

    def check(self, raw, parsed):
        parsed["speed"] = read_speed(raw[0])


class AngleHandler(ValidationHandler):
    label = "Угол"

    def check(self, raw, parsed):
        parsed["angle"] = read_angle(raw[1])


class StepsHandler(ValidationHandler):
    label = "Шаги"

    def check(self, raw, parsed):
        parsed["steps"] = read_steps(raw[2])


class TrajectoryController:
    def __init__(self, view):
        self.view = view
        self.chain = SpeedHandler(AngleHandler(StepsHandler()))
        view.add_action("Рассчитать", self.submit)

    def submit(self):
        parsed, trace = {}, []
        try:
            self.chain.handle(self.view.read_inputs(), parsed, trace)
            result = calculate(Parameters(**parsed))
        except ValueError as error:
            self.view.render(None)
            self.view.set_message(" → ".join(trace) + f"\n{error}")
            return

        self.view.render(result)
        self.view.set_message(" → ".join(trace) + "\n" + describe(result))


def main():
    root = tk.Tk()
    TrajectoryController(TrajectoryWindow(root, 8, "Цепочка обязанностей"))
    root.mainloop()


if __name__ == "__main__":
    main()
