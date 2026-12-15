"""Layer 1. State-local self-loops and a trace quotient for public plan prefixes."""

from dataclasses import dataclass, field
from itertools import groupby

from .domain import Graph, Operator, State


def independent(a: Operator, b: Operator):
    return a.name != b.name and a.passive and b.passive


def normal_form(word: tuple[Operator, ...]):
    """Lexicographic representative of a trace on a validated graph."""
    result = []
    for passive, block in groupby(word, key=lambda a: a.passive):
        result.extend(sorted(block, key=lambda a: a.name) if passive else block)
    return tuple(a.name for a in result)


@dataclass
class TraceReducer:
    blocked: set[tuple[str, str]] = field(default_factory=set)
    suppressed: int = 0
    permutations: int = 0

    def observe(self, q: State, a: Operator, after: State):
        if q == after:
            self.blocked.add((q.digest, a.name))

    def frontier(self, graph: Graph, q: State):
        enabled = graph.enabled(q)
        kept = tuple(a for a in enabled if (q.digest, a.name) not in self.blocked)
        self.suppressed += len(enabled) - len(kept)
        return kept


def prefixes(
    graph: Graph, q: State, ranked: tuple[Operator, ...], reducer: TraceReducer | None
):
    """Singles and length-two public plans. Order only interchangeable pairs.

    Rank is frozen for one decision. A blocked first letter can still occur
    after a mutation because a new state has a different block list.
    """
    positions = {a.name: i for i, a in enumerate(ranked)}
    for i, a in enumerate(ranked):
        yield a, None
        possible = q.facts | {a.grants}
        for b in graph.operators:
            if a == b or not b.preconditions <= possible:
                continue
            if reducer is not None and independent(a, b) and b.name in positions:
                if positions[b.name] < i:
                    reducer.permutations += 1
                    continue
            yield a, b
