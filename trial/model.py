# A stand-in for the Anthropic Messages API, for the trial. It is NOT a model: no
# AI is behind it, and every request gets the same fixed text.
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TEXT = "This is the stand-in, not a model: your message reached a session, and this fixed text is the answer."


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def reply(self, kind, body):
        self.send_response(200)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body.encode())

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if "count_tokens" in self.path:
            return self.reply("application/json", '{"input_tokens": 10}')
        usage = {"input_tokens": 10, "output_tokens": 1}
        message = {"id": "msg_standin", "type": "message", "role": "assistant", "model": request.get("model"),
                   "content": [], "stop_reason": None, "stop_sequence": None, "usage": usage}
        block = {"type": "text", "text": TEXT}
        if not request.get("stream"):
            message.update(content=[block], stop_reason="end_turn")
            return self.reply("application/json", json.dumps(message))
        events = [
            ("message_start", {"message": message}),
            ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
            ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": TEXT}}),
            ("content_block_stop", {"index": 0}),
            ("message_delta", {"delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": usage}),
            ("message_stop", {}),
        ]
        self.reply("text/event-stream", "".join(
            f"event: {name}\ndata: {json.dumps({'type': name, **data})}\n\n" for name, data in events))


ThreadingHTTPServer(("", 8080), Handler).serve_forever()
