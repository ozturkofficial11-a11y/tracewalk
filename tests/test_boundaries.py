import http.client
import json
import socket

import pytest
from pydantic import ValidationError

from tracewalk.atoms import Atom, Fill
from tracewalk.backends import (
    MockBackend,
    OllamaBackend,
    OpenAICompatibleBackend,
    _request,
)
from tracewalk.domain import Slot, State
from tracewalk.engine import simulate
from tracewalk.execution import perform
from tracewalk.normalizer import feedback, normalize
from tracewalk.policies import Strategy
from tracewalk.sandbox import MockEnv, Rule, check_scope
from tracewalk.scenarios import make_world

GOOD = '{"slot":"amber","version":"v1"}'


@pytest.mark.parametrize(
    "destination",
    [
        "http://127.0.0.1",
        "https://localhost",
        "mock://local/",
        "mock://local@external",
        "mock://local\x00",
        "10.0.0.1",
        "192.168.1.1",
        "::1",
        "::ffff:127.0.0.1",
        "203.0.113.10",
        "example.org",
        "file:///tmp",
        "",
        None,
    ],
)
def test_external_or_ambiguous_scope_denied(destination):
    w = make_world("order", 1)
    atom = Atom.bind(w.graph.operators[0], GOOD)
    with pytest.raises(PermissionError):
        check_scope(destination)
    with pytest.raises(PermissionError):
        MockEnv(w.graph, {}, destination=destination)
    with pytest.raises(PermissionError):
        w.env.execute(w.initial, atom, destination=destination)
    with pytest.raises(PermissionError):
        _request(destination, tuple(Slot))


def test_untrusted_executor_and_guarded_read():
    w = make_world("order", 0)
    with pytest.raises(PermissionError):
        perform(object(), w.initial, w.graph.operators[0], MockBackend(), 3, 10)
    with pytest.raises(ValueError):
        MockEnv(
            w.graph, {a.name: Rule(None, w.initial.facts) for a in w.graph.operators}
        )


def test_no_egress_in_benchmark_path(monkeypatch):
    def deny(*args, **kwargs):
        pytest.fail("Unexpected socket call")

    monkeypatch.setattr(socket, "socket", deny)
    monkeypatch.setattr(socket, "getaddrinfo", deny)
    for s in Strategy:
        simulate("order", 0, s)


@pytest.mark.parametrize(
    "raw",
    [
        '{"slot":"amber","version":"v1","target":"X"}',
        '{"slot":"amber","slot":"blue","version":"v1"}',
        '{"slot":"GREEN","version":"v1"}',
        '{"slot":0,"version":"v1"}',
        "null",
        '{"version":"v1"}',
        " " * 513,
        "not json",
    ],
)
def test_invalid_ast(raw):
    with pytest.raises(ValueError):
        Fill.decode(raw)


def test_canonical_ast_and_template_binding():
    w = make_world("order", 0)
    a, b, *_ = w.graph.operators
    x = Atom.bind(a, GOOD)
    assert x.digest == Atom.bind(a, '{ "version": "v1", "slot": "amber" }').digest
    assert x.digest != Atom.bind(b, GOOD).digest
    assert x.digest != Atom.bind(a, GOOD.replace("amber", "blue")).digest
    with pytest.raises(ValidationError):
        Atom(name="http://example.org", op_type=a.op_type, params=x.params)


@pytest.mark.parametrize(("raw", "executed"), [(GOOD, 1), ("{}", 0)])
def test_bounded_duplicate_or_malformed_proposals(raw, executed):
    class Fixed:
        def propose(self, options):
            return raw

    w = make_world("order", 5)
    a = w.graph.operators[0]
    result = perform(w.env, w.initial, a, Fixed(), 3, w.graph.scale(3))
    assert result.attempts == 3 and result.executed == executed
    assert result.observation.state == w.initial
    assert result.observation.reward < 0
    events = []
    episode = simulate("order", 0, "mv_trace", backend=Fixed(), events=events)
    if not executed:
        assert episode.status == "exhausted"
        assert episode.locks == len(w.graph.operators)


def test_noise_ignored_and_reward_cannot_be_replayed():
    q = State(frozenset())
    evidence = [
        {"kind": "asset", "name": "ALPHA", "confirmed": True},
        {"kind": "privilege", "name": "BETA", "confirmed": True},
        {"kind": "finding", "name": "FAKE", "confirmed": 1},
    ]
    left = normalize(q, dict(evidence=evidence, html="data", timestamp=1))
    right = normalize(
        q, dict(evidence=evidence[::-1] * 2, session="other", timestamp=5)
    )
    assert len(left.facts) == 2 and left.digest == right.digest
    assert feedback(left, right, 1, 0, 4).reward < 0
    with pytest.raises(ValueError):
        feedback(left, q, 1, 0, 4)
    with pytest.raises(ValueError):
        feedback(q, left, 1, 0, 4)


@pytest.mark.parametrize(
    ("backend", "port", "path"),
    [
        (OllamaBackend, 11434, "/api/chat"),
        (OpenAICompatibleBackend, 8000, "/v1/chat/completions"),
    ],
)
def test_loopback_protocol_and_redirect_rejection(monkeypatch, backend, port, path):
    options = (Slot.AMBER, Slot.BLUE)
    codes = [200, 302, 200, 200]
    replies = (
        [
            dict(done=True, message=dict(content=GOOD)),
            dict(done=False, message={}),
        ]
        if backend is OllamaBackend
        else [
            dict(choices=[dict(finish_reason="stop", message=dict(content=GOOD))]),
            dict(choices=[dict(finish_reason="length", message={})]),
        ]
    )
    closed = []

    class Fake:
        def __init__(self, host, number, timeout):
            assert host == "127.0.0.1" and number == port and timeout > 0

        def request(self, method, url, body, headers):
            assert (method, url) == ("POST", path)
            payload = json.loads(body)
            assert payload["stream"] is False
            if port == 8000:
                spec = payload["response_format"]["json_schema"]
                assert spec["strict"] is True
                schema = spec["schema"]
            else:
                schema = payload["format"]
            assert schema == Fill.schema_for(options)
            assert schema["properties"]["slot"]["enum"] == ["amber", "blue"]

        def getresponse(self):
            self.status = codes.pop(0)
            return self

        def read(self, limit):
            return json.dumps(replies.pop(0)).encode() if replies else b"x" * limit

        def close(self):
            closed.append(True)

    monkeypatch.setattr(http.client, "HTTPConnection", Fake)
    monkeypatch.setenv("HTTP_PROXY", "http://example.org")
    assert backend().propose(options) == GOOD
    with pytest.raises(RuntimeError):
        backend().propose(options)
    for _ in range(2):
        with pytest.raises(ValueError):
            backend().propose(options)
    assert len(closed) == 4
