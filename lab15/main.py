"""ЛР №15. Thread Pool для расчёта нескольких траекторий."""

import sys
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import calculate, parse_parameters
from common.window import TrajectoryWindow


class TrajectoryPool:
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=3)

    def submit(self, parameters):
        alternatives = [angle for angle in (30.0, 60.0, 45.0) if angle != parameters.angle]
        angles = sorted([parameters.angle, *alternatives[:2]])
        return tuple(
            (angle, self.executor.submit(calculate, replace(parameters, angle=angle)))
            for angle in angles
        )

    def close(self):
        self.executor.shutdown(wait=False, cancel_futures=True)


class TrajectoryController:
    def __init__(self, view, pool):
        self.view = view
        self.pool = pool
        self.jobs = ()
        self.pending = None
        self.button = view.add_action("Сравнить три траектории", self.start)
        view.root.protocol("WM_DELETE_WINDOW", self.close)

    def start(self):
        parameters = parse_parameters(self.view.read_inputs())
        self.jobs = self.pool.submit(parameters)
        self.button.state(["disabled"])
        self.view.set_message("В пул отправлены три расчёта.")
        self.pending = self.view.root.after(30, self.collect)

    def collect(self):
        if any(not future.done() for _, future in self.jobs):
            self.pending = self.view.root.after(30, self.collect)
            return

        self.pending = None
        self.button.state(["!disabled"])
        try:
            results = [(angle, future.result()) for angle, future in self.jobs]
        except ValueError as error:
            self.view.render(None)
            self.view.set_message(str(error))
            return
        finally:
            self.jobs = ()

        self.view.render_series((f"{angle:g}°", result) for angle, result in results)
        lines = ["Thread Pool: получено 3 результата."]
        for angle, result in results:
            lines.append(
                f"{angle:g}°: {result.duration:.3f} с, "
                f"высота {result.height:.3f} м, дальность {result.distance:.3f} м"
            )
        self.view.set_message("\n".join(lines))

    def close(self):
        if self.pending is not None:
            self.view.root.after_cancel(self.pending)
        self.pool.close()
        self.view.root.destroy()


def main():
    root = tk.Tk()
    TrajectoryController(TrajectoryWindow(root, 15, "Thread Pool"), TrajectoryPool())
    root.mainloop()


if __name__ == "__main__":
    main()
