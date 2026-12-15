from dataclasses import replace

import pytest

from tracewalk.benchmark import benchmark, load_runs, summary, validate, verify
from tracewalk.engine import simulate
from tracewalk.policies import Score, Strategy
from tracewalk.scenarios import HANDMADE


@pytest.mark.parametrize("strategy", Strategy)
@pytest.mark.parametrize("score", Score)
def test_repeatable_events(strategy, score):
    left, right = [], []
    a = simulate("mesh", 3, strategy, score=score, events=left)
    b = simulate("mesh", 3, strategy, score=score, events=right)
    assert left == right and a == replace(b, elapsed_ms=a.elapsed_ms)
    assert a.attempts == sum(e["attempts"] for e in left)
    assert sum(e["reward"] for e in left) == pytest.approx(a.reward, abs=1e-13)
    assert all(x["after"] == y["before"] for x, y in zip(left, left[1:]))


def test_summary_with_no_hits_and_data_integrity(tmp_path):
    benchmark(tmp_path, seeds=1, limit=1, k=1)
    assert verify(tmp_path) == len(HANDMADE) * len(Strategy)
    rows = load_runs(tmp_path / "runs.csv")
    assert all(r["steps_to_goal"] is None for r in summary(rows))
    for bad in [rows[:-1], rows + [rows[0]], [replace(rows[0], cost=0), *rows[1:]]]:
        with pytest.raises(ValueError):
            validate(bad, 1, 1, 1, Score.UCB, 1.0)
    (tmp_path / "table.md").write_text("changed")
    with pytest.raises(ValueError):
        verify(tmp_path)


def test_trace_observable_and_reopens():
    events = []
    r = simulate("order", 0, Strategy.CTQW_TRACE, events=events)
    assert [x["operator"] for x in events] == ["A", "B", "A"]
    assert [x["novel"] for x in events] == [False, True, True]
    assert r.success and r.locks == 1 and r.suppressed == 1 and r.permutations > 0


def test_random_suite_and_ablations(tmp_path):
    benchmark(tmp_path, suite="random", seeds=3)
    assert verify(tmp_path) == 3 * len(Strategy)
    rows = load_runs(tmp_path / "runs.csv")
    assert {r.strategy for r in rows} == {s.value for s in Strategy}
    assert len({r.topology_id for r in rows}) == 3
    assert all(
        key in (tmp_path / "table.md").read_text()
        for key in (
            "goal_dist",
            "goal_dist_trace",
            "ctqw_trace",
            "mv_trace",
            "ctqw_half",
        )
    )
    with pytest.raises(ValueError):
        validate(
            [replace(rows[0], topology_id="wrong"), *rows[1:]],
            3,
            24,
            3,
            Score.UCB,
            1.0,
            suite="random",
        )


@pytest.mark.parametrize("method", ["goal_dist", "goal_dist_trace"])
def test_distance_finite_and_solvable(method):
    r = simulate("join", 12, method)
    assert r.success and r.steps == 5
    blocked = simulate("order", 0, method, limit=12)
    assert blocked.steps <= 12
    if method == "goal_dist":
        assert blocked.locks == 0 and blocked.status == "horizon"
    else:
        assert blocked.locks > 0 and blocked.success


def test_spectral_alias():
    a = simulate("random", 23, "spectral_trace")
    b = simulate("random", 23, "ctqw_trace")
    assert a == replace(b, elapsed_ms=a.elapsed_ms)
