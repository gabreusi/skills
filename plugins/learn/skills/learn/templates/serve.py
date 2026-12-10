#!/usr/bin/env python3
"""Serve a teaching workspace and save quiz results.
Usage: python3 assets/serve.py [port]   (run from the workspace root)
GET serves files; POST /results writes results/<lesson>.json. Localhost only."""
import json, re, sys, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path.cwd().resolve()
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def do_POST(self):
        if self.path != "/results":
            return self.send_error(404)
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            lesson = re.sub(r"[^a-z0-9._-]", "", str(data["lesson"]).lower().removesuffix(".html"))
            assert lesson
        except Exception:
            return self.send_error(400)
        out = ROOT / "results" / f"{lesson}.json"
        out.parent.mkdir(exist_ok=True)
        history = json.loads(out.read_text()) if out.exists() else []
        data["saved_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        history.append(data)
        out.write_text(json.dumps(history, indent=2, ensure_ascii=False))
        self.send_response(204); self.end_headers()

    def log_message(self, *a):
        pass

print(f"Serving {ROOT} at http://127.0.0.1:{PORT}/", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
