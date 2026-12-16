from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

from salient_app.generation import GenerationError, generate_feature_zip, get_dictionary_entries, provider_status

HOST = "127.0.0.1"
PORT = 8765
STATIC_DIR = Path(__file__).resolve().parent / "static"
ROOT_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        return

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route == "/api/config":
            self._json(200, {"providers": provider_status(), "default_provider": os.getenv("DEFAULT_AI_PROVIDER", "chatgpt")})
            return
        if route == "/api/dictionary":
            self._json(200, {"entries": get_dictionary_entries()})
            return
        super().do_GET()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/generate":
            self._json(404, {"error": "Endpoint not found."})
            return
        try:
            origin = self.headers.get("Origin")
            if origin:
                parsed_origin = urlparse(origin)
                allowed = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
                if parsed_origin.scheme != "http" or parsed_origin.netloc not in allowed:
                    self._json(403, {"error": "Cross-origin requests are not allowed."})
                    return
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 32_000:
                self._json(413, {"error": "Request body is missing or too large."})
                return
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            object_id = str(payload.get("object_id", ""))
            provider = str(payload.get("provider", ""))
            archive, manifest = generate_feature_zip(object_id, provider)
            filename = f"salient-features-{object_id}.zip"
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Content-Length", str(len(archive)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(archive)
        except GenerationError as exc:
            self._json(400, {"error": str(exc)})
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"error": f"Invalid request: {exc}"})
        except Exception as exc:
            self._json(500, {"error": f"Generation failed: {exc}"})

class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    load_dotenv(ROOT_DIR / ".env", override=False)
    parser = argparse.ArgumentParser(description="Run the Salient Features for CVI app.")
    parser.add_argument("--open", action="store_true", help="Open the app in the default browser.")
    parser.add_argument("--port", type=int, default=PORT, help=f"HTTP port (default: {PORT}).")
    args = parser.parse_args()

    with ReusableHTTPServer((HOST, args.port), AppHandler) as server:
        url = f"http://{HOST}:{args.port}"
        print(f"Salient Features for CVI is running at {url}")
        print("Provider credentials are read from the local .env file and are not sent to the browser.")
        print("Press Ctrl+C to stop.")
        if args.open:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down Salient Features for CVI.")


if __name__ == "__main__":
    main()
