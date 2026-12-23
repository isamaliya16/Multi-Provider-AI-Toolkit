"""
Tests the REAL code path of chat() (the openai package, streaming, error messages)
against a tiny fake server running on your own computer. No internet or keys needed.
Run:  python tests/test_fake_server.py
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tempfile
from core import llm_client as _lc
_lc.LOG_FILE = os.path.join(tempfile.mkdtemp(), 'calls_log.csv')   # tests must not touch your real log
from core import llm_client

MODE = {"value": "ok"}
AUTH_HEADERS = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        AUTH_HEADERS.append(self.headers.get("Authorization"))
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if MODE["value"] == "401":
            return self.send(401, {"error": {"message": "bad key", "type": "invalid_request_error"}})
        if MODE["value"] == "429":
            return self.send(429, {"error": {"message": "slow down", "type": "rate_limit"}})
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for word in ["Hello", " from", " fake", " server"]:
                chunk = {"id": "1", "object": "chat.completion.chunk", "created": 1, "model": body["model"],
                         "choices": [{"index": 0, "delta": {"content": word}, "finish_reason": None}]}
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            last = {"id": "1", "object": "chat.completion.chunk", "created": 1, "model": body["model"], "choices": [],
                    "usage": {"prompt_tokens": 7, "completion_tokens": 4, "total_tokens": 11}}
            self.wfile.write(("data: " + json.dumps(last) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
            return
        answer = {"id": "1", "object": "chat.completion", "created": 1, "model": body["model"],
                  "choices": [{"index": 0, "finish_reason": "stop",
                               "message": {"role": "assistant", "content": '{"ok": true}'}}],
                  "usage": {"prompt_tokens": 12, "completion_tokens": 5, "total_tokens": 17}}
        self.send(200, answer)

    def send(self, code, data):
        raw = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


server = HTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
llm_client.PROVIDERS["groq"]["base_url"] = f"http://127.0.0.1:{server.server_port}/v1"
os.environ["GROQ_API_KEY"] = "  fake-key \t "
llm_client.RATE_LIMIT_WAITS = [0, 0]      # do not wait in the test
os.environ["PRICE_GROQ_IN"] = "1.0"
os.environ["PRICE_GROQ_OUT"] = "2.0"
messages = [{"role": "user", "content": "hi"}]

r = llm_client.chat("groq", messages, json_mode=True, task="fake_test")
assert r.text == '{"ok": true}' and r.input_tokens == 12 and r.output_tokens == 5, r
assert abs(r.cost - (12 * 1.0 + 5 * 2.0) / 1e6) < 1e-12
assert AUTH_HEADERS[-1] == "Bearer fake-key"
print("PASS  normal call: text, tokens and cost")

stream = llm_client.chat("groq", messages, stream=True, task="fake_stream")
text = "".join(stream)
assert text == "Hello from fake server" and stream.result.input_tokens == 7
assert stream.result.first_token_time is not None
print("PASS  streaming: pieces, usage, time to first token")

for mode, word in [("401", "Bad API key"), ("429", "Rate limit")]:
    MODE["value"] = mode
    try:
        llm_client.chat("groq", messages, task="fake_error")
        raise SystemExit("expected an error")
    except llm_client.FriendlyError as e:
        assert word in str(e), str(e)
        print(f"PASS  error {mode} -> '{e}'")
print("All fake-server checks passed.")
