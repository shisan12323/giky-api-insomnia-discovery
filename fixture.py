import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json


class Fixture(BaseHTTPRequestHandler):
    protocol = "2025-11-25"
    session = "synthetic-insomnia-fixture-session"

    def log_message(self, *_):
        return

    def send_json(self, code, payload, *, stream=False, include_session=False):
        body = json.dumps(payload, separators=(",", ":")).encode()
        if stream:
            body = b"event: message\ndata: " + body + b"\n\n"
        self.send_response(code)
        self.send_header("Content-Type", "text/event-stream" if stream else "application/json")
        self.send_header("Content-Length", str(len(body)))
        if include_session:
            self.send_header("Mcp-Session-Id", self.session)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/mcp" or self.headers.get("Authorization") is not None:
            return self.send_json(400, {"error": "expected anonymous fixture endpoint"})
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length < 65536:
            return self.send_json(400, {"error": "unexpected request length"})
        request = json.loads(self.rfile.read(length))
        method = request.get("method")
        session = self.headers.get("Mcp-Session-Id")
        revision = self.headers.get("MCP-Protocol-Version")
        self.server.observed.append((method, session, revision))
        stateful = self.server.mode == "stateful"
        if method == "initialize" and not session and not revision:
            return self.send_json(200, {
                "jsonrpc": "2.0", "id": request["id"],
                "result": {
                    "protocolVersion": self.protocol, "capabilities": {"tools": {}},
                    "serverInfo": {"name": "synthetic-giky-discovery", "version": "0.1.0"},
                },
            }, stream=stateful, include_session=stateful)
        if session != (self.session if stateful else None) or revision != self.protocol:
            return self.send_json(400, {"error": "unexpected session or version"})
        if method == "notifications/initialized" and "id" not in request:
            self.send_response(202)
            self.end_headers()
            return
        if method == "tools/list":
            return self.send_json(200, {
                "jsonrpc": "2.0", "id": request["id"], "result": {
                    "tools": [
                        {"name": "list_models", "inputSchema": {"type": "object"}},
                        {"name": "get_model", "inputSchema": {"type": "object"}},
                    ],
                },
            }, stream=stateful)
        self.send_json(400, {"error": "fixture serves only discovery requests"})


def bind(mode, port):
    server = ThreadingHTTPServer(("127.0.0.1", port), Fixture)
    server.mode = mode
    server.observed = []
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Loopback MCP discovery fixture for Inso CLI")
    parser.add_argument("--mode", choices=["stateful", "stateless"], default="stateful")
    arguments = parser.parse_args()
    with bind(arguments.mode, 8137) as server:
        print("Listening on http://127.0.0.1:8137/mcp", flush=True)
        server.serve_forever()
