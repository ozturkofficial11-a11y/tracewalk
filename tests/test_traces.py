from itertools import permutations

import pytest

from tracewalk.backends import MockBackend
from tracewalk.domain import Graph
from tracewalk.execution import perform
from tracewalk.scenarios import HANDMADE, make_world
from tracewalk.traces import TraceReducer, independent, normal_form, prefixes


def edge(w, q, a):
    return perform(w.env, q, a, MockBackend(), 3, w.graph.scale(3)).observation.state


def test_order_lock_and_release():
    w = make_world("order", 0)
    a, b, c, d = w.graph.operators
    q, r = w.initial, TraceReducer()
    failed = edge(w, q, a)
    assert failed == q
    r.observe(q, a, failed)
    assert r.frontier(w.graph, q) == (b, c, d)
    assert (b, a) in set(prefixes(w.graph, q, (b, c, d), r))
    after_b = edge(w, q, b)
    assert a in r.frontier(w.graph, after_b)
    assert w.graph.goal in edge(w, after_b, a).facts
    assert w.graph.goal not in edge(w, failed, b).facts
    assert normal_form((a, b)) != normal_form((b, a))


def test_read_permutation_and_barriers():
    w = make_world("join", 5)
    a, b, c, *_, mutation, end = w.graph.operators
    assert independent(a, b) and not independent(a, a)
    assert len({normal_form(p) for p in permutations([a, b, c])}) == 1
    assert normal_form((a, mutation, b)) != normal_form((b, mutation, a))
    assert normal_form((mutation, end)) != normal_form((end, mutation))
    r = TraceReducer()
    plans = list(prefixes(w.graph, w.initial, w.graph.enabled(w.initial), r))
    assert (a, b) in plans and (b, a) not in plans
    assert (b, None) in plans and r.permutations == 15


def test_dependent_reads_rejected():
    a, b, *_ = make_world("join", 5).graph.operators
    invalid = b.model_copy(update={"preconditions": frozenset({a.grants})})
    with pytest.raises(ValueError):
        Graph((a, invalid), a.grants)


def representative_worlds():
    # With a complete Mock budget only activation and guards affect reachability.
    variants = {}
    for scenario in HANDMADE:
        for seed in range(128):
            rules = make_world(scenario, seed).env._rules
            key = tuple(
                (op, rule.slot is not None, rule.requires) for op, rule in rules.items()
            )
            variants.setdefault((scenario, key), (scenario, seed))
    assert len(variants) == 1 + 2 + 8 + 6 + 2
    return list(variants.values())


@pytest.mark.parametrize(("scenario", "seed"), representative_worlds())
def test_exhaustive_reachability_and_diamonds(scenario, seed):
    """Compare single-edge BFS with the trace-reduced two-letter relation at every state."""
    w = make_world(scenario, seed)
    pending, seen = [w.initial], set()
    while pending:
        q = pending.pop()
        if q in seen:
            continue
        seen.add(q)
        options = w.graph.enabled(q)
        after = {a.name: edge(w, q, a) for a in options}
        pending.extend(set(after.values()) - seen)
        reducer = TraceReducer()
        for a in options:
            reducer.observe(q, a, after[a.name])
        kept = reducer.frontier(w.graph, q)
        assert {after[a.name] for a in kept} | {q} == set(after.values()) | {q}

        def endpoints(pruner):
            results = set()
            for a, b in prefixes(w.graph, q, options, pruner):
                mid = after[a.name]
                if b is None:
                    results.add(mid)
                elif b.preconditions <= mid.facts:
                    end = edge(w, mid, b)
                    if independent(a, b):
                        assert end == edge(w, after[b.name], a)
                    results.add(end)
            return results

        assert endpoints(None) == endpoints(TraceReducer())
    assert any(w.graph.goal in q.facts for q in seen)
