#!/usr/bin/env python3
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
TESTDATA = ROOT / "testdata"

HTTP_STATUS_BY_SCENARIO = {
    "non_success_http": 500,
}


class PaymentHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/payment/":
            self._send_json(404, {"status": 404, "message": "Not Found"})
            return

        query = parse_qs(parsed.query)
        scenario = query.get("scenario", ["happy_path"])[0]
        fixture = TESTDATA / f"{scenario}.json"
        if not fixture.exists():
            self._send_json(404, {"status": 404, "message": f"Unknown scenario: {scenario}"})
            return

        with fixture.open(encoding="utf-8") as f:
            body = json.load(f)
        http_status = HTTP_STATUS_BY_SCENARIO.get(scenario, 200)
        self._send_json(http_status, body)

    def log_message(self, format, *args):  # Keep Robot output clean; logs are not needed for this fake server.
        return

    def _send_json(self, http_status, body):
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(http_status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8080), PaymentHandler)
    print("Fake checkout payment API server started at http://localhost:8080/payment/", flush=True)
    server.serve_forever()
