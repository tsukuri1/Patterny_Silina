"""ЛР №9. Посредник и Снимок."""

import sys
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import DEFAULT_INPUTS, Trajectory, calculate, describe, parse_parameters
from common.window import TrajectoryWindow


@dataclass(frozen=True)
class Snapshot:
    inputs: tuple
    result: Optional[Trajectory]


class TrajectorySession:
    def __init__(self):
        self.inputs = DEFAULT_INPUTS
        self.result = None

    def calculate(self, inputs):
        result = calculate(parse_parameters(inputs))
        self.inputs, self.result = inputs, result

    def save(self):
        return Snapshot(self.inputs, self.result)

    def restore(self, snapshot):
        self.inputs, self.result = snapshot.inputs, snapshot.result


class SnapshotHistory:
    def __init__(self):
        self._items = []

    def push(self, snapshot):
        self._items.append(snapshot)

    def pop(self):
        if not self._items:
            raise ValueError("Нет расчётов для отмены.")
        return self._items.pop()


class TrajectoryMediator:
    def __init__(self, view):
        self.view = view
        self.session = TrajectorySession()
        self.history = SnapshotHistory()
        view.add_action("Рассчитать", self.calculate)
        view.add_action("Отменить расчёт", self.undo)

    def calculate(self):
        previous = self.session.save()
        self.session.calculate(self.view.read_inputs())
        self.history.push(previous)
        self.show("Создан снимок предыдущего состояния.")

    def undo(self):
        self.session.restore(self.history.pop())
        self.view.set_inputs(self.session.inputs)
        self.show("Снимок восстановлен.")

    def show(self, message):
        result = self.session.result
        self.view.render(result)
        if result is not None:
            message += "\n" + describe(result)
        self.view.set_message(message)


def main():
    root = tk.Tk()
    TrajectoryMediator(TrajectoryWindow(root, 9, "Посредник и Снимок"))
    root.mainloop()


if __name__ == "__main__":
    main()
