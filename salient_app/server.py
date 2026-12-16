from __future__ import annotations

import argparse
import http.server
import socketserver
import threading
import webbrowser
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
STATIC_DIR = Path(__file__).resolve().parent / "static"


class AppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        # Keep the console quiet for classroom use.
        return


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Salient Features for CVI app.")
    parser.add_argument("--open", action="store_true", help="Open the app in the default browser.")
    parser.add_argument("--port", type=int, default=PORT, help=f"HTTP port (default: {PORT}).")
    args = parser.parse_args()

    with ReusableTCPServer((HOST, args.port), AppHandler) as server:
        url = f"http://{HOST}:{args.port}"
        print(f"Salient Features for CVI is running at {url}")
        print("Press Ctrl+C to stop.")
        if args.open:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down Salient Features for CVI.")


if __name__ == "__main__":
    main()
