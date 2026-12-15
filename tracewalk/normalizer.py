"""Layer 4. Project positive evidence and account for resource use."""

from dataclasses import dataclass
from typing import Mapping

from .domain import Fact, Kind, State


def normalize(previous: State, raw: Mapping) -> State:
    facts = set(previous.facts)
    for record in raw["evidence"]:
        if record.get("confirmed") is True:
            facts.add(Fact(kind=Kind(record["kind"]), name=record["name"]))
    return State(frozenset(facts))


@dataclass(frozen=True)
class Feedback:
    state: State
    reward: float
    novel: bool


def feedback(
    before: State, after: State, cost: int, noise: int, scale: int
) -> Feedback:
    if not before.facts <= after.facts or not 0 < cost + noise < scale:
        raise ValueError("Non-monotone observation or invalid accounting")
    change = len(after.facts - before.facts)
    if change > 1:
        raise ValueError("A macro can certify at most one fact")
    return Feedback(after, (change * scale - cost - noise) / scale, bool(change))
