from dataclasses import replace
from itertools import product
from statistics import fmean

import numpy as np
import pytest

from tracewalk.domain import Graph
from tracewalk.engine import simulate
from tracewalk.inference import bootstrap, paired, wilcoxon
from tracewalk.policies import (
    CTQW,
    GoalDistance,
    Strategy,
    goal_distances,
    initial_belief,
)
from tracewalk.scenarios import generate_world, make_world, reachable
from tracewalk.statistics import Beta


def test_distances_and_deterministic_ties():
    w = make_world("join", 0)
    d = goal_distances(w.graph, w.initial)
    assert (d["END"], d["UNION"], d["PART1"]) == (0, 1, 2)
    assert d["NOTE0"] == float("inf")
    assert GoalDistance(w.graph, False).choose(w.initial).name == "PART0"
    ops = list(w.graph.operators)
    ops[0] = ops[0].model_copy(update={"cost": 2})
    assert (
        GoalDistance(Graph(tuple(ops[::-1]), w.graph.goal), False)
        .choose(w.initial)
        .name
        == "PART1"
    )


def test_topology_ignores_rule_assignments_and_order():
    w = make_world("fork", 0)
    assert len({make_world("fork", i).topology_id for i in range(128)}) == 1
    ops = w.graph.operators[::-1]
    assert replace(w, graph=Graph(ops, w.graph.goal)).topology_id == w.topology_id
    changed = ops[1].model_copy(update={"preconditions": frozenset()})
    assert (
        replace(w, graph=Graph((changed,) + ops[2:], w.graph.goal)).topology_id
        != w.topology_id
    )


def test_generated_design_reachable_and_distinct():
    ids = set()
    for seed in range(320):
        world = generate_world(seed)
        ids.add(world.topology_id)
        assert reachable(world)
        assert all(
            1 <= a.cost <= 4 and 0 <= a.noise <= 3 for a in world.graph.operators
        )
        assert all(
            f.name < a.grants.name
            for a in world.graph.operators
            for f in a.preconditions | world.env._rules[a.name].requires
        )
    assert len(ids) == 320
    assert generate_world(42).topology_id == (
        "da10dd0c2ef114af7df8054db132fc2cdb6487ff5d3043ce63804c1469f7b12d"
    )
    assert generate_world(42).topology_id == make_world("random", 42).topology_id


@pytest.mark.parametrize("n,m,rate", [(6, 16, 0.0), (14, 6, 1.0), (14, 16, 0.5)])
def test_generator_controls(n, m, rate):
    w = generate_world(11, facts=n, operators=m, guard_rate=1, read_rate=rate)
    assert len(w.graph.operators) == m
    assert len(w.initial.facts | {a.grants for a in w.graph.operators}) == n
    assert reachable(w)
    if rate in (0.0, 1.0):
        assert all(a.passive == bool(rate) for a in w.graph.operators)
    with pytest.raises(ValueError):
        generate_world(0, facts=15)


def test_bootstrap_known_and_invalid():
    assert bootstrap([1.0, 2.0, 3.0, 4.0]) == (1.5, 3.5)
    assert bootstrap([-3] * 8) == (-3.0, -3.0)
    assert bootstrap([1, 3, 8]) == bootstrap([1, 3, 8])
    with pytest.raises(ValueError):
        bootstrap([])


def test_exact_signed_rank_with_ties():
    assert wilcoxon([0.0, 0.0]) == (0.0, 1.0, 0)
    assert wilcoxon([1, 2, 3, 4]) == (0.0, 0.125, 4)
    w, p, n = wilcoxon([0, 1, 1, -3, 4, 4])
    ranks = [1.5, 1.5, 3, 4.5, 4.5]
    oracle = fmean(
        min(s, 15 - s) <= 3
        for s in (
            sum(x * y for x, y in zip(mask, ranks))
            for mask in product([0, 1], repeat=5)
        )
    )
    assert w == 3 and n == 5 and p == oracle


def test_group_before_resampling():
    rows = []
    for scenario, seed, value in [("order", 0, 1), ("order", 1, 3), ("join", 0, 10)]:
        run = simulate(scenario, seed, "mv")
        rows.extend([replace(run, cost=value), replace(run, strategy="random", cost=0)])
    estimates = {r["metric"]: r for r in paired(rows, "mv", "random")}
    assert estimates["cost"]["topologies"] == 2
    assert estimates["cost"]["mean_delta"] == 6
    with pytest.raises(ValueError):
        list(paired(rows[:-1], "mv", "random"))


def test_ablation_only_changes_intended_terms():
    w = make_world("veil", 2)
    a = w.graph.operators[3]
    assert initial_belief(a, Strategy.MV_UNIFORM) == Beta(1, 1)
    assert initial_belief(a, Strategy.MV_COST).mu == pytest.approx(1 / (1 + a.cost))
    base = CTQW(w.graph).scores(w.initial)
    assert CTQW(w.graph, Strategy.CTQW).reducer is None
    weighted = CTQW(w.graph, Strategy.CTQW_COST).scores(w.initial)
    assert weighted[a.name] == base[a.name] / (a.cost + a.noise)
    for m in [Strategy.CTQW_HALF, Strategy.CTQW_DOUBLE]:
        assert not np.allclose(
            list(base.values()), list(CTQW(w.graph, m).scores(w.initial).values())
        )


def test_topological_diversity_without_symbol_names():
    # Isomorphic public DAGs have the same sorted signatures of predecessor trees.
    # Different signatures imply non-isomorphism. The converse is not required.
    def shape(world):
        colors = {f: ("root",) for f in world.initial.facts}
        ops = world.graph.operators
        for f in sorted({a.grants for a in ops}, key=lambda f: f.name):
            inputs = sorted(
                (a.passive, tuple(sorted(colors[p] for p in a.preconditions)))
                for a in ops
                if a.grants == f
            )
            colors[f] = ("fact", tuple(inputs))
        return colors[world.graph.goal], tuple(sorted(colors.values()))

    assert len({shape(generate_world(i)) for i in range(320)}) >= 300


def test_signed_rank_large_tied_counts():
    from math import comb

    # 100 tied ranks reduce to a binomial sign test with exact integer counts.
    expected = 2 * sum(comb(100, i) for i in range(41)) / 2**100
    assert wilcoxon([1] * 60 + [-1] * 40) == (2020.0, expected, 100)
