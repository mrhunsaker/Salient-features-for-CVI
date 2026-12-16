from __future__ import annotations
import argparse, json, os, sys, threading, webbrowser, uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from dotenv import load_dotenv
from salient_app.database import add_dictionary_item, database_path, export_dictionary, import_dictionary, initialize_database, get_dictionary_items, search_dictionary, get_review_queue, save_review_item
from salient_app.generation import DICTIONARY_PATH, GenerationError, generate_feature_zip, get_dictionary_entries, provider_status

HOST="127.0.0.1"
PORT=8765
GENERATION_JOBS={}
GENERATION_JOBS_LOCK=threading.Lock()


def _append_generation_event(job_id, event):
    with GENERATION_JOBS_LOCK:
        job=GENERATION_JOBS.get(job_id)
        if job is not None:
            if event.get("type") == "preview_ready":
                job["preview_svg"] = event.get("svg")
                job["preview_manifest"] = event.get("manifest")
                event = {key:value for key,value in event.items() if key not in {"svg","manifest"}}
            job["events"].append({**event,"sequence":len(job["events"])+1})


def _run_generation_job(job_id, object_id, provider):
    with GENERATION_JOBS_LOCK:
        GENERATION_JOBS[job_id]["state"]="running"
    try:
        archive,manifest=generate_feature_zip(object_id,provider,progress_callback=lambda event:_append_generation_event(job_id,event))
        with GENERATION_JOBS_LOCK:
            GENERATION_JOBS[job_id].update({"state":"complete","archive":archive,"manifest":manifest})
    except Exception as exc:
        with GENERATION_JOBS_LOCK:
            GENERATION_JOBS[job_id].update({"state":"failed","error":str(exc)})


def _start_generation_job(object_id, provider):
    job_id=uuid.uuid4().hex
    with GENERATION_JOBS_LOCK:
        GENERATION_JOBS[job_id]={"state":"queued","events":[],"archive":None,"manifest":None,"preview_svg":None,"preview_manifest":None,"error":None}
    thread=threading.Thread(target=_run_generation_job,args=(job_id,object_id,provider),daemon=True)
    thread.start()
    return job_id
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
ROOT_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BUNDLE_DIR
STATIC_DIR = BUNDLE_DIR / "salient_app" / "static"


def _startup_log_path():
    data_root = Path(os.getenv("LOCALAPPDATA") or Path.home())
    return data_root / "SalientFeatures" / "logs" / "startup.log"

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
        if route=="/api/generate/status":
            query=parse_qs(urlparse(self.path).query)
            job_id=query.get("job_id",[""])[0]
            try: after=int(query.get("after",["0"])[0])
            except ValueError: after=0
            with GENERATION_JOBS_LOCK:
                job=GENERATION_JOBS.get(job_id)
                if job is None:
                    self._json(404,{"error":"Generation job not found."}); return
                events=[event for event in job["events"] if event["sequence"]>after]
                self._json(200,{"job_id":job_id,"state":job["state"],"events":events,"error":job["error"],"manifest":job["manifest"]}); return
        if route=="/api/generate/preview":
            job_id=parse_qs(urlparse(self.path).query).get("job_id",[""])[0]
            with GENERATION_JOBS_LOCK:
                job=GENERATION_JOBS.get(job_id)
                if job is None:
                    self._json(404,{"error":"Generation job not found."}); return
                if not job.get("preview_svg"):
                    self._json(409,{"error":"The generated object preview is not ready yet."}); return
                svg=job["preview_svg"]
                manifest=job["preview_manifest"]
            self._json(200,{"svg":svg,"manifest":manifest}); return
        if route=="/api/generate/download":
            job_id=parse_qs(urlparse(self.path).query).get("job_id",[""])[0]
            with GENERATION_JOBS_LOCK:
                job=GENERATION_JOBS.get(job_id)
                if job is None:
                    self._json(404,{"error":"Generation job not found."}); return
                if job["state"]!="complete":
                    self._json(409,{"error":"The generated archive is not ready yet."}); return
                archive=job["archive"]
            self.send_response(200); self.send_header("Content-Type","application/zip")
            self.send_header("Content-Disposition",'attachment; filename="salient-features.zip"')
            self.send_header("Content-Length",str(len(archive))); self.send_header("Cache-Control","no-store")
            self.end_headers(); self.wfile.write(archive); return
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
            job_id=_start_generation_job(str(payload.get("object_id","")),str(payload.get("provider","")))
            self._json(202,{"job_id":job_id,"state":"queued"})
        except GenerationError as exc: self._json(400,{"error":str(exc)})
        except (ValueError,json.JSONDecodeError,UnicodeDecodeError) as exc: self._json(400,{"error":f"Invalid request: {exc}"})
        except Exception as exc: self._json(500,{"error":f"Application error: {exc}"})

class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address=True
    daemon_threads=True

def main():
    parser=argparse.ArgumentParser(description="Run the Salient Features for CVI app.")
    parser.add_argument("--open",action="store_true",help="Open the app in the default browser.")
    # A packaged Windows app should launch its browser automatically when opened by double-click.
    parser.set_defaults(open=bool(getattr(sys, "frozen", False)))
    parser.add_argument("--port",type=int,default=PORT,help=f"HTTP port (default: {PORT}).")
    parser.add_argument("--smoke-test",action="store_true",help="Check packaged resources and database, then exit.")
    parser.add_argument("--no-pause",action="store_true",help="Do not wait for input after a startup failure.")
    args=parser.parse_args()
    try:
        load_dotenv(ROOT_DIR/".env",override=False)
        from salient_app.generation import PROMPT_PATH
        required = {
            "web interface": STATIC_DIR / "index.html",
            "dictionary": DICTIONARY_PATH,
            "generation prompt": PROMPT_PATH,
        }
        missing = [f"{name}: {path}" for name,path in required.items() if not path.is_file()]
        if missing:
            raise FileNotFoundError("Required application resources are missing:\n" + "\n".join(missing))
        db_path=initialize_database(DICTIONARY_PATH)
        if args.smoke_test:
            print("Packaged startup checks passed.")
            print(f"Web interface: {STATIC_DIR}")
            print(f"Dictionary: {DICTIONARY_PATH}")
            print(f"Local database: {db_path}")
            return
        print(f"Local dictionary database: {db_path}")
        with ReusableHTTPServer((HOST,args.port),AppHandler) as server:
            url=f"http://{HOST}:{args.port}"
            print(f"Salient Features for CVI is running at {url}")
            print("Provider credentials are read from the local .env file and are not sent to the browser.")
            print("Press Ctrl+C to stop.")
            if args.open: threading.Timer(0.6,lambda:webbrowser.open(url)).start()
            try: server.serve_forever()
            except KeyboardInterrupt: print("\nShutting down Salient Features for CVI.")
    except Exception:
        import traceback
        details=traceback.format_exc()
        print("Salient Features Studio failed during startup.")
        print(details)
        try:
            log_path=_startup_log_path()
            log_path.parent.mkdir(parents=True,exist_ok=True)
            log_path.write_text(details,encoding="utf-8")
            print(f"Startup details saved to: {log_path}")
        except Exception as log_error:
            print(f"Could not write startup log: {log_error}")
        if getattr(sys,"frozen",False) and not args.no_pause:
            try: input("Press Enter to close this window...")
            except EOFError: pass
        raise SystemExit(1)


if __name__=="__main__": main()
