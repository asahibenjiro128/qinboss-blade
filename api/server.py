"""QinBoss Blade chat API: wrap an uncensored model as our own branded API.

Run: OPENROUTER_API_KEY=... python3 api/server.py
POST /chat {"message": "hello"} -> {"reply": "..."}
The legacy Indonesian keys "pesan" / "balasan" are still accepted and returned.
"""
import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

MODEL = os.environ.get("QINBOSS_MODEL", "cognitivecomputations/dolphin-mistral-24b-venice-edition")
SYSTEM = open(os.path.join(os.path.dirname(__file__), "..", "prompt", "sistem-id.txt")).read()

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        message = data.get("message", data.get("pesan", ""))
        body = json.dumps({"model": MODEL, "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": message}]}).encode()
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body,
            {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
        result = json.load(urllib.request.urlopen(req))
        reply = result["choices"][0]["message"]["content"]
        out = json.dumps({"reply": reply, "balasan": reply}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8787), H).serve_forever()
