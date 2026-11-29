"""Serve web/ locally the way GitHub Pages does: gzip for text, cache headers for vendor files.

    python tools/serve.py [port]      # default 8000, then open http://localhost:8000

The plain `python -m http.server` sends uncompressed files, which makes local speed tests
pessimistic; GitHub Pages compresses HTML, CSS, JS and JSON.
"""

import gzip
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
COMPRESS = {".html", ".css", ".js", ".json", ".csv", ".svg", ".txt"}


class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.is_dir():
            path = path / "index.html"
        if (path.suffix in COMPRESS and path.is_file()
                and "gzip" in self.headers.get("Accept-Encoding", "")):
            body = gzip.compress(path.read_bytes(), compresslevel=6)
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(str(path)))
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "max-age=600")
            self.end_headers()
            return _Bytes(body)
        return super().send_head()

    def log_message(self, *args):
        pass


class _Bytes:
    def __init__(self, data):
        self.data = data

    def read(self, *_):
        d, self.data = self.data, b""
        return d

    def close(self):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"serving {WEB} at http://localhost:{port}")
    ThreadingHTTPServer(("", port), partial(Handler, directory=str(WEB))).serve_forever()
