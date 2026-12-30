"""A local stand-in for Amazon's chat endpoint: records every request body, answers like the real test of 2026-11-05."""
import json, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
out = open(sys.argv[2], "a"); lock = threading.Lock(); seen = set()
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        time.sleep(0.15)
        sysc = body["messages"][0]["content"]
        key = (body.get("extra_body") or {}).get("prompt_cache_key") or body.get("prompt_cache_key")
        marked = isinstance(sysc, list) and sysc[0].get("prompt_cache_breakpoint")
        with lock:
            first = key not in seen; seen.add(key)
            out.write(json.dumps({"t": time.time(), "path": self.path, "body": body}) + "\n"); out.flush()
        prompt = 4000
        det = {"cached_tokens": 0 if (first or not marked) else 3107, "cache_write_tokens": (3107 if first else 0) if marked else 3998}
        reply = {"plan": "Hold.", "move": "stop", "fire": True, "cells": None, "then_face": None}
        data = json.dumps({"id": "x", "object": "chat.completion", "created": 1, "model": body["model"],
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": json.dumps(reply)}}],
            "usage": {"prompt_tokens": prompt, "completion_tokens": 100, "total_tokens": prompt + 100, "prompt_tokens_details": det}}).encode()
        self.send_response(200); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
