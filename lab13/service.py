"""Локальный HTTP-сервис расчёта траектории."""

import argparse
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from common.trajectory import calculate, parse_parameters

DEFAULT_PORT = 8765


class TrajectoryHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/trajectory":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096:
                raise ValueError("Ожидается JSON-запрос объёмом до 4096 байт.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Ожидается JSON-объект с параметрами.")
            raw = tuple(str(data.get(field, "")) for field in ("speed", "angle", "steps"))
            result = calculate(parse_parameters(raw))
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return

        self.send_json(200, asdict(result))

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), TrajectoryHandler) as server:
        print(f"Сервис слушает http://127.0.0.1:{server.server_port}/trajectory", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
