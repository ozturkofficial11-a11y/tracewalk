"""Planners see public templates and canonical states, never raw observations."""

import math
from collections import defaultdict, deque
from enum import StrEnum
from random import Random
from typing import Protocol

from .domain import Graph, Operator, State
from .normalizer import Feedback
from .quantum import quantum_scores
from .statistics import Beta, Welford, prior
from .traces import TraceReducer, prefixes


class Strategy(StrEnum):
    RANDOM = "random"
    MV = "mv"
    MV_TRACE = "mv_trace"
    CTQW_TRACE = "ctqw_trace"
    GOAL_DIST = "goal_dist"
    GOAL_DIST_TRACE = "goal_dist_trace"
    MV_UNIFORM = "mv_uniform"
    MV_COST = "mv_cost"
    CTQW = "ctqw"
    CTQW_HALF = "ctqw_half"
    CTQW_DOUBLE = "ctqw_double"
    CTQW_COST = "ctqw_cost"

    @classmethod
    def _missing_(cls, value):
        if value == "spectral_trace":
            return cls.CTQW_TRACE


MAIN = (
    Strategy.RANDOM,
    Strategy.MV,
    Strategy.MV_TRACE,
    Strategy.CTQW_TRACE,
    Strategy.GOAL_DIST,
    Strategy.GOAL_DIST_TRACE,
)
UNPRUNED = (
    Strategy.RANDOM,
    Strategy.MV,
    Strategy.MV_COST,
    Strategy.MV_UNIFORM,
    Strategy.CTQW,
    Strategy.GOAL_DIST,
)


def initial_belief(a, mode):
    if mode == Strategy.MV_UNIFORM:
        return Beta(1, 1)
    if mode == Strategy.MV_COST:
        return Beta(2 / (1 + a.cost), 2 * a.cost / (1 + a.cost))
    return prior(a.prior)


class Score(StrEnum):
    UCB = "ucb"
    SHARPE = "sharpe"


class Planner(Protocol):
    reducer: TraceReducer | None

    def choose(self, q: State) -> Operator | None: ...

    def observe(self, q: State, a: Operator, result: Feedback) -> None: ...


class RandomWalk:
    reducer = None

    def __init__(self, graph: Graph, seed: int):
        self.graph, self.rng = graph, Random(seed)

    def choose(self, q):
        options = self.graph.enabled(q)
        return self.rng.choice(options) if options else None

    def observe(self, q, a, result):
        pass


class Ranked:
    def __init__(self, graph: Graph, prune: bool):
        self.graph = graph
        self.reducer = TraceReducer() if prune else None

    def scores(self, q):
        raise NotImplementedError

    def choose(self, q):
        options = (
            self.reducer.frontier(self.graph, q)
            if self.reducer
            else self.graph.enabled(q)
        )
        if not options:
            return None
        scores = self.scores(q)
        ranked = tuple(sorted(options, key=lambda a: (-scores[a.name], a.name)))
        words = prefixes(self.graph, q, ranked, self.reducer)

        def objective(word):
            a, b = word
            first = scores[a.name]
            return (first + (0 if b is None else scores[b.name]), first)

        # max retains the first tied prefix in canonical rank order.
        return max(words, key=objective)[0]

    def observe(self, q, a, result):
        if self.reducer:
            self.reducer.observe(q, a, result.state)


def goal_distances(graph: Graph, q: State):
    """Reverse breadth-first search on the public, still unsatisfied dependencies."""
    producers = defaultdict(list)
    distances = {}
    for a in graph.operators:
        producers[a.grants].append(a)
        distances[a.name] = math.inf
    pending = deque([(graph.goal, 0)])
    seen = set(q.facts)
    while pending:
        fact, depth = pending.popleft()
        if fact in seen:
            continue
        seen.add(fact)
        for a in producers[fact]:
            distances[a.name] = depth
            pending.extend((f, depth + 1) for f in a.preconditions)
    return distances


class GoalDistance(Ranked):
    """One-step baseline. Rank by unsatisfied dependency distance, cost and name."""

    def choose(self, q):
        options = (
            self.reducer.frontier(self.graph, q)
            if self.reducer
            else self.graph.enabled(q)
        )
        distances = goal_distances(self.graph, q)
        return min(
            options, key=lambda a: (distances[a.name], a.cost, a.name), default=None
        )


class MeanVariance(Ranked):
    def __init__(self, graph, prune, k, score=Score.UCB, c=1.0, mode=Strategy.MV):
        super().__init__(graph, prune)
        if not math.isfinite(c) or c < 0:
            raise ValueError("Invalid exploration coefficient")
        self.mode, self.scale, self.c = Score(score), graph.scale(k), c
        self.k = k
        self.beliefs = {a.name: initial_belief(a, mode) for a in graph.operators}
        self.returns = {a.name: Welford() for a in graph.operators}

    def scores(self, q):
        result = {}
        for a in self.graph.operators:
            p = self.beliefs[a.name]
            if self.mode == Score.UCB:
                result[a.name] = p.mu + self.c * p.sigma
            else:
                # Conditional on novelty the winning slot is uniform in 1..k.
                # A failed macro consumes k proposals. Apply total variance.
                charge = (a.cost + a.noise) / self.scale
                gap = 1 + charge * (self.k - 1) / 2
                expected = p.mu * gap - self.k * charge
                failure = p.beta / (p.alpha + p.beta)
                within = charge**2 * (self.k**2 - 1) / 12
                variance = p.mu * (within + failure * gap**2)
                result[a.name] = expected / math.sqrt(variance)
        return result

    def observe(self, q, a, result):
        super().observe(q, a, result)
        self.beliefs[a.name] = self.beliefs[a.name].observe(result.novel)
        self.returns[a.name].add(result.reward)


class CTQW(Ranked):
    def __init__(self, graph, mode=Strategy.CTQW_TRACE):
        super().__init__(graph, prune=mode != Strategy.CTQW)
        self.factor = {Strategy.CTQW_HALF: 0.5, Strategy.CTQW_DOUBLE: 2.0}.get(
            mode, 1.0
        )
        self.cost_aware = mode == Strategy.CTQW_COST

    def scores(self, q):
        scores = quantum_scores(self.graph, q, self.factor)
        if self.cost_aware:
            return {
                a.name: scores[a.name] / (a.cost + a.noise)
                for a in self.graph.operators
            }
        return scores


def planner(
    strategy: Strategy, graph: Graph, seed: int, k: int, score: Score, c: float
) -> Planner:
    if strategy is Strategy.RANDOM:
        return RandomWalk(graph, seed)
    if strategy in (Strategy.GOAL_DIST, Strategy.GOAL_DIST_TRACE):
        return GoalDistance(graph, strategy == Strategy.GOAL_DIST_TRACE)
    if strategy in (
        Strategy.CTQW_TRACE,
        Strategy.CTQW,
        Strategy.CTQW_HALF,
        Strategy.CTQW_DOUBLE,
        Strategy.CTQW_COST,
    ):
        return CTQW(graph, strategy)
    if strategy in (
        Strategy.MV,
        Strategy.MV_TRACE,
        Strategy.MV_UNIFORM,
        Strategy.MV_COST,
    ):
        return MeanVariance(graph, strategy == Strategy.MV_TRACE, k, score, c, strategy)
    raise ValueError("Unknown policy")
