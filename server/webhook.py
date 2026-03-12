#!/usr/bin/env python3
"""Minimal webhook listener that triggers a site rebuild on POST /webhook."""
import subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/webhook":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
            subprocess.Popen(["/opt/claude-feed/server/rebuild.sh"])
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # silence request logs


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9000), Handler).serve_forever()
