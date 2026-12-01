"""ЛР №10. Наблюдатель и Состояние."""

import sys
import tkinter as tk
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import Trajectory, calculate, describe, parse_parameters
from common.window import TrajectoryWindow


@dataclass(frozen=True)
class SessionEvent:
    state: str
    action: str
    visible_result: Optional[Trajectory]


class SessionState:
    def toggle(self, session):
        raise ValueError("Сначала рассчитайте траекторию.")

    def render_result(self, session):
        return None


class ReadyState(SessionState):
    title = "Ожидание расчёта"


class VisibleState(SessionState):
    title = "График показан"

    def toggle(self, session):
        session.change_state(HiddenState(), "График скрыт")

    def render_result(self, session):
        return session.result


class HiddenState(SessionState):
    title = "График скрыт"

    def toggle(self, session):
        session.change_state(VisibleState(), "График показан снова")


class TrajectorySession:
    def __init__(self):
        self.state = ReadyState()
        self.result = None
        self.observers = []

    def subscribe(self, observer):
        self.observers.append(observer)

    def calculate(self, raw):
        self.result = calculate(parse_parameters(raw))
        self.change_state(VisibleState(), "Расчёт выполнен")

    def toggle(self):
        self.state.toggle(self)

    def reset(self):
        self.result = None
        self.change_state(ReadyState(), "Результат сброшен")

    def change_state(self, state, action):
        self.state = state
        event = SessionEvent(state.title, action, state.render_result(self))
        for observer in self.observers:
            observer(event)


class ChartObserver:
    def __init__(self, view):
        self.view = view

    def update(self, event):
        self.view.render(event.visible_result)


class LogObserver:
    def __init__(self, view):
        self.view = view
        self.actions = deque(maxlen=3)

    def update(self, event):
        self.actions.append(event.action)
        lines = [f"Состояние: {event.state}", "Журнал: " + " → ".join(self.actions)]
        if event.visible_result is not None:
            lines.append(describe(event.visible_result))
        self.view.set_message("\n".join(lines))


def connect(view):
    session = TrajectorySession()
    session.subscribe(ChartObserver(view).update)
    session.subscribe(LogObserver(view).update)
    view.add_action("Рассчитать", lambda: session.calculate(view.read_inputs()))
    view.add_action("Скрыть / показать", session.toggle)
    view.add_action("Сбросить", session.reset)
    view.set_message(f"Состояние: {session.state.title}")
    return session


def main():
    root = tk.Tk()
    connect(TrajectoryWindow(root, 10, "Наблюдатель и Состояние"))
    root.mainloop()


if __name__ == "__main__":
    main()
