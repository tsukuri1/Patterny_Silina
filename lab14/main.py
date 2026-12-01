"""ЛР №14. Паттерн Repository."""

import argparse
import sqlite3
import sys
import tkinter as tk
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import calculate, describe, parse_parameters
from common.window import TrajectoryWindow
from lab14.repository import SQLiteTrajectoryRepository, TrajectoryRepository

DEFAULT_DB = Path(__file__).with_name("trajectories.sqlite3")


class TrajectoryController:
    def __init__(self, view, repository: TrajectoryRepository):
        self.view = view
        self.repository = repository
        self.records = []
        self.saved = view.add_choice("Сохранённые расчёты")
        view.add_action("Рассчитать и сохранить", self.save)
        view.add_action("Открыть выбранный", self.load)
        view.add_action("Удалить выбранный", self.delete)
        self.refresh()

    def refresh(self, selected_id=None):
        self.records = self.repository.list()
        labels = [
            f"№{record.id} · {record.parameters.speed:g} м/с · {record.parameters.angle:g}°"
            for record in self.records
        ]
        self.saved.configure(values=labels)
        if labels:
            index = next(
                (i for i, record in enumerate(self.records) if record.id == selected_id), 0
            )
            self.saved.current(index)
        else:
            self.saved.set("")

    def selection(self):
        index = self.saved.current()
        if index < 0:
            raise ValueError("Выберите сохранённый расчёт.")
        return self.records[index]

    def save(self):
        parameters = parse_parameters(self.view.read_inputs())
        result = calculate(parameters)
        try:
            record = self.repository.add(parameters)
            self.refresh(record.id)
        except sqlite3.Error as error:
            raise ValueError(f"Ошибка записи в SQLite: {error}") from error
        self.show(result, f"Расчёт №{record.id} сохранён.")

    def load(self):
        record = self.selection()
        self.view.set_inputs(record.parameters.as_inputs())
        self.show(calculate(record.parameters), f"Открыт расчёт №{record.id}.")

    def delete(self):
        record = self.selection()
        try:
            deleted = self.repository.delete(record.id)
            self.refresh()
        except sqlite3.Error as error:
            raise ValueError(f"Ошибка удаления из SQLite: {error}") from error
        self.view.render(None)
        message = f"Расчёт №{record.id} удалён." if deleted else "Расчёт уже удалён."
        self.view.set_message(message)

    def show(self, result, message):
        self.view.render(result)
        self.view.set_message(message + "\n" + describe(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    try:
        repository = SQLiteTrajectoryRepository(args.db)
    except sqlite3.Error as error:
        parser.exit(1, f"Не удалось открыть базу: {error}\n")
    root = tk.Tk()
    TrajectoryController(TrajectoryWindow(root, 14, "Repository"), repository)
    root.mainloop()


if __name__ == "__main__":
    main()
