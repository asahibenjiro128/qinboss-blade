"""API chat QinBoss Blade: bungkus model uncensored jadi API brand sendiri.
Jalankan: OPENROUTER_API_KEY=... python3 api/server.py
POST /chat {"pesan":"halo"} -> {"balasan":"..."}
"""
import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
MODEL = os.environ.get("QINBOSS_MODEL", "cognitivecomputations/dolphin-mistral-24b-venice-edition")
SISTEM = open(os.path.join(os.path.dirname(__file__), "..", "prompt", "sistem-id.txt")).read()
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        body = json.dumps({"model": MODEL, "messages": [
            {"role": "system", "content": SISTEM},
            {"role": "user", "content": data["pesan"]}]}).encode()
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body,
            {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
        hasil = json.load(urllib.request.urlopen(req))
        balasan = hasil["choices"][0]["message"]["content"]
        out = json.dumps({"balasan": balasan}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8787), H).serve_forever()
