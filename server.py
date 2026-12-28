"""Local HTTP server around the Anagram detector: POST /detect {"text": ...}."""
import argparse
import json
import os
import pathlib
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "model"))
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")  # read when huggingface_hub is imported

import torch
from inference import Detector
from transformers.utils import logging as hf_logging

REVISION = "68493e3c88e4ff439c3d73a3d28a55f0ba00657c"
MAX_BYTES = 1_000_000
lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        # Web pages can send requests to localhost. Refuse foreign origins and
        # Host names (DNS rebinding); no CORS headers are ever sent.
        origin = self.headers.get("Origin", "")
        port = self.server.server_address[1]
        if (self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}")
                or (origin and not origin.startswith("moz-extension://"))
                or self.headers.get("Content-Type") != "application/json"):
            return self.reply(403, {"error": "forbidden"})
        if self.path != "/detect":
            return self.reply(404, {"error": "not found"})
        try:
            length = int(self.headers["Content-Length"])
            if not 0 <= length <= MAX_BYTES:
                return self.reply(413, {"error": "text too long"})
            text = json.loads(self.rfile.read(length))["text"]
            if not isinstance(text, str):
                raise ValueError("text must be a string")
        except (KeyError, TypeError, ValueError) as e:
            return self.reply(400, {"error": str(e)})
        try:
            with lock:
                r = self.server.detector.detect(text)
        except Exception as e:
            return self.reply(500, {"error": f"{type(e).__name__}: {e}"})
        keys = ("status", "verdict", "weighted_ai_fraction", "word_count", "raw_segments")
        self.reply(200, {k: r[k] for k in keys})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8765)
    default_threads = max(1, min(8, (os.cpu_count() or 2) // 2))
    ap.add_argument("--threads", type=int, default=default_threads)
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    hf_logging.disable_progress_bar()
    print("Loading model...", flush=True)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.detector = Detector(device="cpu", revision=REVISION, batch_size=8)
    server.detector.detect("This is a short sentence used to warm up the model. " * 10)
    print(f"Anagram listening on http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
