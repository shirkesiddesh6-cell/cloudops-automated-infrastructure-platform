import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START_TIME = time.time()
LOCK = threading.Lock()
REQUESTS = {"count": 0}
PORT = int(os.environ.get("PORT", "8000"))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        with LOCK:
            REQUESTS["count"] += 1
            total = REQUESTS["count"]

        if self.path == "/health":
            self._send(200, json.dumps({"status": "ok"}))
        elif self.path == "/metrics":
            uptime = time.time() - START_TIME
            lines = [
                "# HELP app_requests_total Total HTTP requests received.",
                "# TYPE app_requests_total counter",
                f"app_requests_total {total}",
                "# HELP app_uptime_seconds Seconds since the app started.",
                "# TYPE app_uptime_seconds gauge",
                f"app_uptime_seconds {uptime:.1f}",
            ]
            self._send(200, "\n".join(lines) + "\n", "text/plain; version=0.0.4")
        elif self.path == "/":
            self._send(200, json.dumps({"message": "CloudOps demo app is running"}))
        else:
            self._send(404, json.dumps({"error": "not found"}))


if __name__ == "__main__":
    print(f"Listening on port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
