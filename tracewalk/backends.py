"""Constrained slot generators. No URL, credential, prompt or tool input."""

import http.client
import json
from enum import Enum
from typing import Protocol

from .atoms import Fill, unique
from .domain import Slot


class Backend(Protocol):
    def propose(self, options: tuple[Slot, ...]) -> str: ...


class MockBackend:
    def propose(self, options):
        return Fill(slot=options[0], version="v1").model_dump_json()


class Service(Enum):
    OLLAMA = (11434, "/api/chat")
    COMPATIBLE = (8000, "/v1/chat/completions")


def _request(service: Service, options: tuple[Slot, ...]):
    if type(service) is not Service:
        raise PermissionError("Unknown model service")
    if not options or any(type(s) is not Slot for s in options):
        raise ValueError("Invalid slot set")
    port, path = service.value
    schema = Fill.schema_for(options)
    payload = {
        "model": "tracewalk-local",
        "stream": False,
        "messages": [
            {
                "role": "user",
                "content": "Return one JSON object matching " + json.dumps(schema),
            }
        ],
    }
    if service is Service.OLLAMA:
        payload.update(format=schema, options={"temperature": 0})
    else:
        payload.update(
            temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "fill", "strict": True, "schema": schema},
            },
        )
    # Fixed numeric loopback. http.client does not follow redirects or use env proxies.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request(
            "POST", path, json.dumps(payload), {"Content-Type": "application/json"}
        )
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("Local model refused the request")
        body = response.read(65537)
        if len(body) > 65536:
            raise ValueError("Oversized response")
        result = json.loads(body, object_pairs_hook=unique)
        if service is Service.OLLAMA:
            if result.get("done") is not True:
                raise ValueError("Incomplete generation")
            msg = result["message"]
        else:
            choice = result["choices"][0]
            if choice.get("finish_reason") != "stop":
                raise ValueError("Incomplete generation")
            msg = choice["message"]
        if msg.get("refusal") or msg.get("tool_calls"):
            raise ValueError("Only a slot is permitted")
        return msg["content"]
    finally:
        conn.close()


class OllamaBackend:
    def propose(self, options):
        return _request(Service.OLLAMA, options)


class OpenAICompatibleBackend:
    def propose(self, options):
        return _request(Service.COMPATIBLE, options)
