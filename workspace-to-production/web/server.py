import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # dependsOn in rig.yaml gives this app the API's address.
        with urlopen(os.environ["RIGBOX_API_URL"], timeout=10) as answer:
            message = json.load(answer)["message"]
        page = f"<h1>{message}</h1><p>Running in: {os.environ['PLACE']}</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler).serve_forever()
