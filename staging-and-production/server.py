import hashlib
import os
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template

PAGE = Template(Path("index.html").read_text())


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Shows which key this environment has, and not the key.
        key = hashlib.sha256(os.environ["API_KEY"].encode()).hexdigest()[:8]
        page = PAGE.substitute(greeting=escape(os.environ["GREETING"]), key=key)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler).serve_forever()
