"""A disposable local fixture. Bind only loopback and return a constant typed fill."""

import json
from http.client import HTTPConnection
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from tracewalk.atoms import Fill
from tracewalk.backends import OllamaBackend, OpenAICompatibleBackend, Service
from tracewalk.domain import Slot


class Fixture(BaseHTTPRequestHandler):
    def do_POST(self):
        _, path = self.server.service.value
        if self.path != path:
            return self.send_error(404)
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 < size <= 4096:
            return self.send_error(400)
        request = json.loads(self.rfile.read(size))
        message = {"content": '{"slot":"amber","version":"v1"}'}
        if self.server.service is Service.OLLAMA:
            schema = request["format"]
            result = dict(done=True, message=message)
        else:
            schema = request["response_format"]["json_schema"]["schema"]
            result = dict(choices=[dict(message=message, finish_reason="stop")])
        if schema != Fill.schema_for(tuple(Slot)):
            return self.send_error(422)
        data = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def check():
    for service, backend in [
        (Service.OLLAMA, OllamaBackend()),
        (Service.COMPATIBLE, OpenAICompatibleBackend()),
    ]:
        with HTTPServer(("127.0.0.1", 0), Fixture) as server:
            # Test-only transport. Never touch an already running model service.
            def local_fixture(host, port, timeout):
                if (host, port) != ("127.0.0.1", service.value[0]):
                    raise PermissionError("Unexpected model address")
                return HTTPConnection("127.0.0.1", server.server_port, timeout=timeout)

            server.service = service
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch("http.client.HTTPConnection", local_fixture):
                    reply = backend.propose(tuple(Slot))
                if Fill.decode(reply).slot != Slot.AMBER:
                    raise RuntimeError("Unexpected local reply")
            finally:
                server.shutdown()
                thread.join()
    print("Loopback schema checks OK")


if __name__ == "__main__":
    check()
