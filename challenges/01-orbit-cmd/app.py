#!/usr/bin/env python3
"""Intentionally vulnerable sandbox challenge. DO NOT expose outside an isolated lab."""
import json
import os
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Supposedly strict character filter; misses command substitution in double quotes.
ALLOWED = re.compile(r"^[a-zA-Z0-9._$()/<>-]{1,110}$")


class Handler(BaseHTTPRequestHandler):
    server_version = "OrbitDiag/1.7"

    def send(self, status, body, content_type="text/html; charset=utf-8"):
        payload = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            self.send(200, (ROOT / "index.html").read_bytes())
        elif self.path == "/style.css":
            self.send(200, (ROOT / "style.css").read_bytes(), "text/css; charset=utf-8")
        else:
            self.send(404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path != "/api/lookup":
            return self.send(404, "Not found", "text/plain; charset=utf-8")
        # Public preview is a UI demonstration, not a shell-execution environment.
        if os.getenv("PUBLIC_PREVIEW_ONLY") == "1":
            return self.send(200, json.dumps({"code": 0, "output": "ORBIT preview mode: shell execution and challenge solving are disabled on this public endpoint."}), "application/json")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 4096:
                raise ValueError("invalid request length")
            data = json.loads(self.rfile.read(length))
            host = data.get("host", "")
            if not isinstance(host, str) or not ALLOWED.fullmatch(host):
                self.send(400, json.dumps({"error": "Only hostname symbols are allowed. No whitespace, semicolons, pipes, or ampersands."}), "application/json")
                return
            # INTENDED VULNERABILITY: double quotes don't suppress $(...) execution.
            command = f'printf "Resolving: {host}\\n"; getent hosts "{host}"'
            result = subprocess.run(
                command,
                shell=True,
                executable="/bin/sh",
                capture_output=True,
                text=True,
                timeout=3,
                cwd=str(ROOT),
            )
            output = (result.stdout + result.stderr)[:10000]
            self.send(200, json.dumps({"code": result.returncode, "output": output}), "application/json")
        except (ValueError, json.JSONDecodeError):
            self.send(400, json.dumps({"error": "Invalid JSON"}), "application/json")
        except subprocess.TimeoutExpired:
            self.send(504, json.dumps({"error": "Diagnostic exceeded 3s limit"}), "application/json")
        except Exception:
            self.send(500, json.dumps({"error": "Diagnostic error"}), "application/json")

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print("Orbit diagnostic service listening on 8080", flush=True)
    ThreadingHTTPServer((os.getenv("CTF_HOST", "0.0.0.0"), int(os.getenv("CTF_PORT", "8080"))), Handler).serve_forever()
