"""Модель MVC. Хранит текущее состояние расчёта."""

from common.trajectory import calculate, parse_parameters


class TrajectoryModel:
    def __init__(self):
        self.result = None

    def compute(self, raw):
        self.result = calculate(parse_parameters(raw))

    def clear(self):
        self.result = None
