"""Task routing: anything the main model refuses is forwarded to the uncensored model through the QinBoss Blade API."""
from server import MODEL

REFUSAL_MARKERS = ["tidak bisa membantu", "maaf, saya tidak", "i cannot", "i can't help"]

def route(message, main_reply):
    if any(marker in main_reply.lower() for marker in REFUSAL_MARKERS):
        return {"route": "uncensored", "model": MODEL, "message": message,
                "rute": "uncensored", "pesan": message}
    return {"route": "main", "message": message, "rute": "utama", "pesan": message}

# Legacy Indonesian name, kept for compatibility.
rute = route
