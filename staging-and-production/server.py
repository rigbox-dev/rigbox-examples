import hashlib
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Shows which key this environment has, and not the key.
        key = hashlib.sha256(os.environ["API_KEY"].encode()).hexdigest()[:8]
        page = f"<h1>{os.environ['GREETING']}</h1><p>API key fingerprint: {key}</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler).serve_forever()
