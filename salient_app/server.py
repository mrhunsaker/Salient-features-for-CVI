from __future__ import annotations
import argparse, json, os, sys, threading, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from dotenv import load_dotenv
from salient_app.database import add_dictionary_item, database_path, export_dictionary, import_dictionary, initialize_database, get_dictionary_items, search_dictionary, get_review_queue, save_review_item
from salient_app.generation import DICTIONARY_PATH, GenerationError, generate_feature_zip, get_dictionary_entries, provider_status

HOST="127.0.0.1"
PORT=8765
STATIC_DIR=Path(__file__).resolve().parent/"static"
ROOT_DIR=Path(sys.executable).resolve().parent if getattr(sys,"frozen",False) else Path(__file__).resolve().parent.parent

class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(STATIC_DIR),**kwargs)
    def log_message(self,format,*args): return
    def _json(self,status,payload):
        body=json.dumps(payload,ensure_ascii=False).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(body)
    def _same_origin(self):
        origin=self.headers.get("Origin")
        if not origin:return True
        parsed=urlparse(origin)
        return parsed.scheme=="http" and parsed.netloc in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}
    def _payload(self):
        length=int(self.headers.get("Content-Length","0"))
        if length<1 or length>1_000_000: raise ValueError("Request body is missing or too large.")
        value=json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(value,dict): raise ValueError("Request body must be a JSON object.")
        return value
    def do_GET(self):
        route=urlparse(self.path).path
        if route.startswith("/api/"): initialize_database(DICTIONARY_PATH)
        if route=="/api/config":
            self._json(200,{"providers":provider_status(),"default_provider":os.getenv("DEFAULT_AI_PROVIDER","chatgpt")}); return
        if route=="/api/dictionary":
            self._json(200,{"entries":get_dictionary_entries(),"items":get_dictionary_items(),"database_path":str(database_path())}); return
        if route=="/api/dictionary/review":
            self._json(200,{"items":get_review_queue()}); return
        if route=="/api/dictionary/search":
            query=parse_qs(urlparse(self.path).query).get("q",[""])[0]
            self._json(200,{"items":search_dictionary(query)}); return
        if route=="/api/dictionary/export":
            body=json.dumps(export_dictionary(),ensure_ascii=False,indent=2).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Disposition",'attachment; filename="salient_features_dictionary.json"')
            self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store")
            self.end_headers(); self.wfile.write(body); return
        super().do_GET()
    def do_POST(self):
        route=urlparse(self.path).path
        if route not in {"/api/generate","/api/dictionary/items","/api/dictionary/import","/api/dictionary/review"}:
            self._json(404,{"error":"Endpoint not found."}); return
        try:
            if not self._same_origin(): self._json(403,{"error":"Cross-origin requests are not allowed."}); return
            initialize_database(DICTIONARY_PATH)
            payload=self._payload()
            if route=="/api/dictionary/items":
                self._json(201,{"item":add_dictionary_item(payload)}); return
            if route=="/api/dictionary/import":
                self._json(200,import_dictionary(payload)); return
            if route=="/api/dictionary/review":
                self._json(200,{"item":save_review_item(payload)}); return
            archive,_=generate_feature_zip(str(payload.get("object_id","")),str(payload.get("provider","")))
            filename=f"salient-features-{payload.get('object_id','item')}.zip"
            self.send_response(200); self.send_header("Content-Type","application/zip")
            self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
            self.send_header("Content-Length",str(len(archive))); self.send_header("Cache-Control","no-store")
            self.end_headers(); self.wfile.write(archive)
        except GenerationError as exc: self._json(400,{"error":str(exc)})
        except (ValueError,json.JSONDecodeError,UnicodeDecodeError) as exc: self._json(400,{"error":f"Invalid request: {exc}"})
        except Exception as exc: self._json(500,{"error":f"Application error: {exc}"})

class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address=True
    daemon_threads=True

def main():
    load_dotenv(ROOT_DIR/".env",override=False)
    db_path=initialize_database(DICTIONARY_PATH)
    parser=argparse.ArgumentParser(description="Run the Salient Features for CVI app.")
    parser.add_argument("--open",action="store_true",help="Open the app in the default browser.")
    parser.add_argument("--port",type=int,default=PORT,help=f"HTTP port (default: {PORT}).")
    args=parser.parse_args()
    print(f"Local dictionary database: {db_path}")
    with ReusableHTTPServer((HOST,args.port),AppHandler) as server:
        url=f"http://{HOST}:{args.port}"
        print(f"Salient Features for CVI is running at {url}")
        print("Provider credentials are read from the local .env file and are not sent to the browser.")
        print("Press Ctrl+C to stop.")
        if args.open: threading.Timer(0.6,lambda:webbrowser.open(url)).start()
        try: server.serve_forever()
        except KeyboardInterrupt: print("\nShutting down Salient Features for CVI.")

if __name__=="__main__": main()
