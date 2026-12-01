"""ЛР №13. Circuit Breaker перед HTTP-сервисом расчёта."""

import argparse
import json
import sys
import time
import tkinter as tk
from dataclasses import asdict
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.trajectory import Trajectory, describe, parse_parameters
from common.window import TrajectoryWindow
from lab13.service import DEFAULT_PORT


class ServiceUnavailable(Exception):
    pass


class CircuitOpen(Exception):
    pass


class TrajectoryClient:
    def __init__(self, port, timeout=0.6):
        self.url = f"http://127.0.0.1:{port}/trajectory"
        self.timeout = timeout

    def calculate(self, parameters):
        data = json.dumps(asdict(parameters)).encode("utf-8")
        request = Request(self.url, data, {"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.load(response)
            return Trajectory(
                payload["duration"], payload["height"], payload["distance"],
                tuple(tuple(point) for point in payload["points"]),
            )
        except HTTPError as error:
            with error:
                if error.code != 400:
                    raise ServiceUnavailable(f"HTTP {error.code} от сервиса.") from error
                try:
                    message = json.load(error)["error"]
                except (OSError, ValueError, TypeError, KeyError) as invalid:
                    raise ServiceUnavailable("Сервис вернул неверный ответ.") from invalid
                raise ValueError(message) from error
        except (URLError, OSError, HTTPException, ValueError, TypeError, KeyError) as error:
            raise ServiceUnavailable("Сервис не ответил корректно.") from error


class CircuitBreaker:
    def __init__(self, threshold=2, recovery_timeout=3.0, clock=time.monotonic):
        self.threshold = threshold
        self.recovery_timeout = recovery_timeout
        self.clock = clock
        self.failures = 0
        self.opened_at = None

    @property
    def state(self):
        if self.opened_at is None:
            return "Closed"
        if self.clock() - self.opened_at < self.recovery_timeout:
            return "Open"
        return "Half-Open"

    def call(self, operation, parameters):
        state = self.state
        if state == "Open":
            raise CircuitOpen("Запрос заблокирован. Дождитесь пробного вызова.")
        try:
            result = operation(parameters)
        except ServiceUnavailable:
            self.failures += 1
            if state == "Half-Open" or self.failures >= self.threshold:
                self.opened_at = self.clock()
            raise
        except ValueError:
            self._close()
            raise
        self._close()
        return result

    def _close(self):
        self.failures = 0
        self.opened_at = None


class TrajectoryController:
    def __init__(self, view, client, breaker):
        self.view = view
        self.client = client
        self.breaker = breaker
        view.add_action("Рассчитать через HTTP", self.submit)
        view.add_action("Проверить состояние", self.show_state)
        self.show_state()

    def submit(self):
        parameters = parse_parameters(self.view.read_inputs())
        try:
            result = self.breaker.call(self.client.calculate, parameters)
        except (CircuitOpen, ServiceUnavailable) as error:
            self.view.render(None)
            self.show_state(str(error))
            return

        self.view.render(result)
        self.show_state(describe(result))

    def show_state(self, message=""):
        state = f"Circuit Breaker: {self.breaker.state}. Сбоев подряд: {self.breaker.failures}."
        self.view.set_message(f"{state}\n{message}".rstrip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    root = tk.Tk()
    view = TrajectoryWindow(root, 13, "Circuit Breaker")
    TrajectoryController(view, TrajectoryClient(args.port), CircuitBreaker())
    root.mainloop()


if __name__ == "__main__":
    main()
