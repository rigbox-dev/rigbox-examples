import json
import os
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.request import urlopen

PAGE = Template(Path("index.html").read_text())


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # dependsOn in rig.yaml gives this app the API's address.
        with urlopen(os.environ["RIGBOX_API_URL"], timeout=10) as answer:
            message = json.load(answer)["message"]
        page = PAGE.substitute(message=escape(message), place=escape(os.environ["PLACE"]))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler).serve_forever()
