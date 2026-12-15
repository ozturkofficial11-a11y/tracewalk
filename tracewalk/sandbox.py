"""Layer 3. The complete execution surface is a pure finite-state transition."""

from dataclasses import dataclass

from .atoms import Atom
from .domain import Fact, Graph, Slot, State


def check_scope(destination: str) -> None:
    if type(destination) is not str or destination != "mock://local":
        raise PermissionError("Only the in-memory environment is permitted")


@dataclass(frozen=True)
class Rule:
    slot: Slot | None
    requires: frozenset[Fact] = frozenset()


class MockEnv:
    def __init__(
        self, graph: Graph, rules: dict[str, Rule], destination="mock://local"
    ):
        check_scope(destination)
        self._graph = graph
        self._rules = dict(rules)
        self._ops = {a.name: a for a in graph.operators}
        if self._ops.keys() != self._rules.keys():
            raise ValueError("Rule set must match operator names exactly")
        for a in graph.operators:
            if a.passive and self._rules[a.name].requires:
                raise ValueError("No hidden guards on passive reads")

    def execute(self, q: State, atom: Atom, *, destination="mock://local") -> dict:
        check_scope(destination)
        if type(atom) is not Atom:
            raise TypeError("Expected an atom")
        a = self._ops[atom.name]
        if a.op_type != atom.op_type or not a.preconditions <= q.facts:
            raise ValueError("Atom outside the public graph")
        rule = self._rules[a.name]
        ok = rule.slot is atom.params.slot and rule.requires <= q.facts
        evidence = [dict(kind=a.grants.kind.value, name=a.grants.name, confirmed=ok)]
        return {
            "evidence": evidence,
            "timestamp": "ignored",
            "session": atom.digest[:12],
            "html": "<section>synthetic</section>",
        }
