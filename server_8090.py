import http.server, socketserver, json, subprocess, os, sys
WEB_DIR = os.path.expanduser("~/nt2026_web")
DL_DIR = os.path.expanduser("~/storage/downloads/NT2026_MASTER_SYNC")
os.makedirs(DL_DIR, exist_ok=True)
sys.path.insert(0, WEB_DIR)
import benchmark_1m, quantum_chain_engine, chain_explorer

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=WEB_DIR, **kw)
    def log_message(self, f, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode() or "{}")
        if self.path == "/api/sync":
            res = subprocess.run(["python3", os.path.join(WEB_DIR, "omega.py"), "sync", body.get("note", "Web Sync")], capture_output=True, text=True, timeout=30)
            out = {"output": res.stdout + res.stderr}
        elif self.path == "/api/merkle":
            out = benchmark_1m.run_benchmark(body.get("slot", 777777))
            if body.get("save"):
                fpath = os.path.join(DL_DIR, f"Benchmark_1M_{out['target_slot']}.json")
                open(fpath, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
                out["saved_file"] = fpath
        elif self.path == "/api/quantum":
            out = quantum_chain_engine.run_unified_algorithms(int(body.get("slot", 777777)))
        elif self.path == "/api/explore":
            out = chain_explorer.explore_chains(body.get("address", chain_explorer.DEFAULT_WALLET).strip() or chain_explorer.DEFAULT_WALLET)
        else:
            self.send_error(404); return
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(out, ensure_ascii=False).encode("utf-8"))

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", 8090), H) as s: s.serve_forever()
