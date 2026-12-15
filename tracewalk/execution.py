"""Layer 2. Bound the number of proposals, including invalid and duplicate ones."""

from dataclasses import dataclass

from .atoms import Atom
from .backends import Backend
from .domain import Operator, Slot, State
from .normalizer import Feedback, feedback, normalize
from .sandbox import MockEnv


@dataclass(frozen=True)
class Outcome:
    observation: Feedback
    attempts: int
    executed: int
    cost: int
    noise: int


def perform(env: MockEnv, q: State, a: Operator, backend: Backend, k: int, scale: int):
    if type(env) is not MockEnv:
        raise PermissionError("Only MockEnv executes atoms")
    if type(k) is not int or not 1 <= k <= len(Slot):
        raise ValueError("Budget outside finite grammar")
    seen = set()
    remaining = list(Slot)
    after = q
    for attempt in range(1, k + 1):
        try:
            atom = Atom.bind(a, backend.propose(tuple(remaining)))
        except (ValueError, KeyError, IndexError, TypeError, RecursionError):
            continue
        if atom.digest in seen or atom.params.slot not in remaining:
            continue
        seen.add(atom.digest)
        remaining.remove(atom.params.slot)
        after = normalize(q, env.execute(q, atom))
        if after != q:
            break
    cost, noise = attempt * a.cost, attempt * a.noise
    return Outcome(
        feedback(q, after, cost, noise, scale), attempt, len(seen), cost, noise
    )
