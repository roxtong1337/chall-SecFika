#!/usr/bin/env python3
"""PAPERTRAIL public CTF emulator. Never executes PHP or shell commands."""
from collections import OrderedDict, deque
from html import escape
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import RLock
from urllib.parse import urlsplit, parse_qs
import posixpath
import re
import secrets

FLAG = "SecFika{fr0m_lfi_t0_log_p0is0n_rce_a47c6d}"
STATE = OrderedDict()
LOCK = RLock()
# Recognize the intended educational PHP payload, without executing PHP.
POISON = re.compile(
    r"""<\?php\s+(?:echo\s+)?(?:system|passthru|shell_exec|exec)\s*\(\s*['"]/usr/local/bin/getflag['"]\s*\)\s*;?\s*\?>""",
    re.I
)

OVERVIEW = """<h2>Incident response dashboard</h2>
<p>Welcome to the Papertrail document viewer, an internal tool for reading post-incident notes and archived runbooks.</p>
<div class="notice"><strong>MAINTENANCE NOTICE</strong><p>Legacy file-based rendering is still enabled while the team migrates to the new report engine. File paths are resolved relative to the <code>pages/</code> folder.</p></div>
<div class="row"><span>Last reviewed</span><b>2026-11-11</b></div><div class="row"><span>Renderer</span><b>PHP legacy</b></div><div class="row"><span>Review state</span><b class="green">Active</b></div>"""

RUNBOOK = """<h2>Analyst runbook / rev. 02</h2>
<p>The portal records basic request metadata to support incident triage. Every request produces an entry in the local request log.</p>
<h3>Diagnostic checklist</h3><ol>
<li>Verify report template selection.</li><li>Check that file-based documents render correctly.</li>
<li>Inspect the application's request log when debugging bad input.</li>
<li>Escalate suspicious server-side behavior to security engineering.</li></ol>
<div class="notice"><strong>DEV NOTE</strong><p>The runtime directory is not part of the public web root. Reports should only render approved content.</p></div>"""

SHELL = """<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAPERTRAIL / Incident Viewer</title>
<link rel="stylesheet" href="/assets/style.css"></head>
<body><header><div class="brand"><span class="mark">◇</span> PAPERTRAIL <span class="slim">/ IR CONSOLE</span></div>
<div class="status">SYSTEM ONLINE <span class="dot"></span></div></header>
<main><div class="rail"><p class="rail-caption">WORKSPACE</p>
<a href="/?page=overview.php" class="nav">▣ &nbsp; Overview</a>
<a href="/?page=runbook.php" class="nav">▤ &nbsp; Analyst runbook</a>
<p class="rail-caption second">DATA SOURCES</p><div class="nav disabled">◷ &nbsp; Archived reports</div>
<div class="rail-bottom">PAPERTRAIL v2.4<br>© SecFika Labs</div></div>
<div class="content"><div class="breadcrumb">OPERATIONS <span> / </span> INCIDENT VIEWER <span> / </span> DOCUMENTS</div>
<h1>Investigation notes<span class="accent">.</span></h1>
<p class="subtitle">Internal incident response documentation. Select a note from the workspace.</p>
<div class="pane"><div class="pane-head"><span>DOCUMENT PREVIEW</span><span class="dim">renderer: PHP / legacy mode</span></div>
<div class="pane-body"><!--CONTENT--></div></div>
<div class="foot">CONFIDENTIAL · INTERNAL DOCUMENT WORKFLOW</div></div></main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "Papertrail/2.4"

    def respond(self, status, content, kind="text/html; charset=utf-8", cookie=None):
        data = content.encode("utf-8") if isinstance(content, str) else content
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'")
        if cookie:
            self.send_header("Set-Cookie", "papertrail=" + cookie + "; Path=/; HttpOnly; SameSite=Lax")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if urlsplit(self.path).path == "/assets/style.css":
            from pathlib import Path
            return self.respond(200, Path("/app/style.css").read_bytes(), "text/css; charset=utf-8")
        if urlsplit(self.path).path != "/":
            return self.respond(404, "Not found", "text/plain; charset=utf-8")

        cookies = SimpleCookie()
        try:
            cookies.load(self.headers.get("Cookie", ""))
        except Exception:
            pass
        old_sid = cookies.get("papertrail")
        sid = old_sid.value if old_sid else ""
        with LOCK:
            if sid not in STATE:
                sid = secrets.token_hex(16)
                STATE[sid] = deque(maxlen=60)
                while len(STATE) > 400:
                    STATE.popitem(last=False)
                cookie = sid
            else:
                cookie = None
            ua = self.headers.get("User-Agent", "unknown").replace("\r", "").replace("\n", "")[:480]
            # Per-browser simulated request log avoids cross-player contamination.
            STATE[sid].append("GET " + self.path[:350] + " | " + ua)
            logs = list(STATE[sid])

        q = parse_qs(urlsplit(self.path).query, keep_blank_values=True)
        page = q.get("page", ["overview.php"])[0]
        status = 200
        if "://" in page or page.startswith("/"):
            status = 403
            body = "<h2>Access denied</h2><p>Absolute paths and remote wrappers are blocked.</p>"
        elif page == "overview.php":
            body = OVERVIEW
        elif page == "runbook.php":
            body = RUNBOOK
        else:
            # The legacy relative path is resolved as if rooted at /app/public/pages.
            normalized = posixpath.normpath(posixpath.join("/app/public/pages", page))
            if normalized == "/app/runtime/access.log":
                body = "<h2>Request log</h2><pre>" + escape("\n".join(logs)) + "</pre>"
                if any(POISON.search(line) for line in logs):
                    body += "<pre>" + escape(FLAG) + "</pre>"
            elif normalized == "/etc/passwd":
                body = "<h2>System file</h2><pre>root:x:0:0:root:/root:/bin/sh\nctf:x:10001:10001:ctf:/app:/sbin/nologin</pre>"
            else:
                status = 404
                body = "<h2>Document not found</h2><p>Requested document could not be loaded. Try a different relative path.</p>"
        return self.respond(status, SHELL.replace("<!--CONTENT-->", body), cookie=cookie)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print("Papertrail public CTF emulator listening on port 8080", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
