"""Контракт репозитория и реализация на SQLite."""

import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing
from dataclasses import dataclass

from common.trajectory import Parameters


@dataclass(frozen=True)
class SavedTrajectory:
    id: int
    parameters: Parameters


class TrajectoryRepository(ABC):
    @abstractmethod
    def add(self, parameters):
        pass

    @abstractmethod
    def list(self):
        pass

    @abstractmethod
    def delete(self, record_id):
        pass


class SQLiteTrajectoryRepository(TrajectoryRepository):
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as connection, connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS trajectories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    speed REAL NOT NULL,
                    angle REAL NOT NULL,
                    steps INTEGER NOT NULL
                )
            """)

    def add(self, parameters):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            cursor = connection.execute(
                "INSERT INTO trajectories (speed, angle, steps) VALUES (?, ?, ?)",
                (parameters.speed, parameters.angle, parameters.steps),
            )
            return SavedTrajectory(cursor.lastrowid, parameters)

    def list(self):
        with closing(sqlite3.connect(self.path)) as connection:
            rows = connection.execute(
                "SELECT id, speed, angle, steps FROM trajectories ORDER BY id DESC"
            )
            return [
                SavedTrajectory(record_id, Parameters(speed, angle, steps))
                for record_id, speed, angle, steps in rows
            ]

    def delete(self, record_id):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            cursor = connection.execute(
                "DELETE FROM trajectories WHERE id = ?", (record_id,)
            )
            return cursor.rowcount == 1
