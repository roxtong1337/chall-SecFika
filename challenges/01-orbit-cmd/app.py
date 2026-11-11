#!/usr/bin/env python3
"""ORBIT public CTF: safe command-substitution emulator, no OS command execution."""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FLAG_PATH = Path("/opt/ctf/flag_cmd.txt")
ALLOWED = re.compile(r"^[a-zA-Z0-9._$()/<>-]{1,110}$")
SUBSTITUTION = re.compile(r"\$\(([^()]*)\)")


def simulate_lookup(host):
    """Emulate the observable output of the original vulnerable DNS shell pipeline.

    Never start a subprocess or resolve user-controlled hostnames. Only the
    specific educational commands below are interpreted.
    """
    def expand(match):
        command = match.group(1)
        examples = {
            "id": "uid=10001(ctf) gid=10001(ctf) groups=10001(ctf)",
            "whoami": "ctf",
            "pwd": "/app",
        }
        if command in examples:
            return examples[command]
        if command == "cat</opt/ctf/flag_cmd.txt":
            return FLAG_PATH.read_text(encoding="utf-8").strip()
        return ""

    expanded = SUBSTITUTION.sub(expand, host)
    output = "Resolving: " + expanded + "\n"
    if expanded in ("localhost", "127.0.0.1"):
        output += "127.0.0.1 localhost\n"
        return {"code": 0, "output": output}
    return {"code": 2, "output": output}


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
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not (1 <= length <= 4096):
                raise ValueError("invalid request length")
            data = json.loads(self.rfile.read(length))
            host = data.get("host", "")
            if not isinstance(host, str) or not ALLOWED.fullmatch(host):
                self.send(400, json.dumps({
                    "error": "Only hostname symbols are allowed. No whitespace, semicolons, pipes, or ampersands."
                }), "application/json")
                return
            self.send(200, json.dumps(simulate_lookup(host)), "application/json")
        except (ValueError, json.JSONDecodeError):
            self.send(400, json.dumps({"error": "Invalid JSON"}), "application/json")
        except Exception:
            self.send(500, json.dumps({"error": "Diagnostic error"}), "application/json")

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print("Orbit public CTF emulator listening on 8080", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
