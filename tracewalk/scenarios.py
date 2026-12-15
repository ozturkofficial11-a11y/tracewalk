"""Seeded, finite worlds. No protocol inputs, endpoints or real systems."""

from dataclasses import dataclass
from enum import StrEnum
from functools import cached_property, lru_cache
from random import Random
from hashlib import sha256

from .backends import MockBackend
from .execution import perform
from .domain import fingerprint, Effect, Fact, Graph, Kind, Operator, Prior, Slot, State
from .sandbox import MockEnv, Rule


class Scenario(StrEnum):
    ORDER = "order"
    FORK = "fork"
    JOIN = "join"
    VEIL = "veil"
    MESH = "mesh"
    RANDOM = "random"


HANDMADE = tuple(s for s in Scenario if s != Scenario.RANDOM)


@dataclass(frozen=True)
class World:
    graph: Graph
    initial: State
    env: MockEnv

    @cached_property
    def topology_id(self):
        # Named public incidence graph, independent of seed, prices and private rules.
        return fingerprint(
            {
                "initial": sorted(f.key for f in self.initial.facts),
                "goal": self.graph.goal.key,
                "operators": sorted(
                    (
                        a.name,
                        a.effect_class.value,
                        a.grants.key,
                        sorted(f.key for f in a.preconditions),
                    )
                    for a in self.graph.operators
                ),
            }
        )


def make_world(scenario: Scenario, seed: int):
    scenario = Scenario(scenario)
    if scenario is Scenario.RANDOM:
        return generate_world(seed)
    ops, rules = [], {}
    asset, level, finding = Kind.ASSET, Kind.PRIVILEGE, Kind.FINDING
    found = Fact(kind=finding, name="SEAL")
    root = Fact(kind=asset, name="ROOT")
    initial = State(frozenset([root]))

    def draw(key, n):
        msg = f"{scenario.value}/{seed}/{key}".encode()
        return int.from_bytes(sha256(msg).digest(), "big") % n

    def add(
        name,
        grants,
        needs=(),
        *,
        guard=(),
        read=False,
        active=True,
        prior=Prior.CONFIGURATION,
        cost=1,
        noise=0,
    ):
        effect = Effect.READ_ONLY if read else Effect.STATE_MUTATING
        a = Operator(
            name=name,
            op_type=grants.kind,
            preconditions=frozenset(needs),
            grants=grants,
            effect_class=effect,
            cost=cost,
            noise=noise,
            prior=prior,
        )
        ops.append(a)
        slot = tuple(Slot)[draw(name, len(Slot))] if active else None
        rules[name] = Rule(slot, frozenset(guard))
        return grants

    def observe(name, **kwargs):
        return add(name, Fact(kind=asset, name=name), read=True, **kwargs)

    def latch(name, *needs, **kwargs):
        return add(name, Fact(kind=level, name=name), needs, **kwargs)

    if scenario is Scenario.ORDER:
        permit = Fact(kind=level, name="B")
        add("A", found, guard=(permit,), prior=Prior.CATALOG, noise=1)
        add("B", permit, prior=Prior.POLICY)
        observe("C", prior=Prior.INVENTORY)
        observe("D", active=False)
    elif scenario is Scenario.FORK:
        side = draw("branch", 2)
        for i in range(2):
            x = observe(f"MAP{i}")
            y = latch(
                f"LINK{i}", x, active=i == side, noise=i + 1, prior=Prior.BOUNDARY
            )
            add(f"END{i}", found, (y,), cost=2, prior=Prior.OBJECT)
        observe("AUX", active=False, prior=Prior.INVENTORY)
    elif scenario is Scenario.JOIN:
        keys = [observe(f"PART{i}", prior=Prior.OBJECT) for i in range(3)]
        for i in range(3):
            observe(f"NOTE{i}", active=bool(draw(f"note{i}", 2)), prior=Prior.CATALOG)
        bridge = latch("UNION", *keys, noise=2, prior=Prior.BOUNDARY)
        add("END", found, (bridge,), prior=Prior.POLICY)
    elif scenario is Scenario.VEIL:
        tokens = [observe(f"TOKEN{i}", prior=Prior.CATALOG) for i in range(3)]
        add(
            "DOOR",
            found,
            guard=(tokens[draw("key", 3)],),
            cost=4,
            noise=3,
            prior=Prior.INVENTORY,
        )
        x = observe("MAP")
        y = latch("PATH", x, cost=2, active=bool(draw("alt", 2)))
        add("END", found, (y,), prior=Prior.OBJECT)
    elif scenario is Scenario.MESH:
        x, y, z = (observe(name) for name in ("X", "Y", "Z"))
        a = latch("LEFT", x, y, prior=Prior.BOUNDARY, noise=1)
        b = latch("RIGHT", y, z, active=bool(draw("right", 2)), cost=2)
        c = latch("CENTER", a, guard=(z,), prior=Prior.CATALOG, noise=2)
        add("FINISH", found, (c,), prior=Prior.OBJECT)
        add("SHORT", found, (b,), guard=(x,), prior=Prior.INVENTORY, cost=3)
        observe("EXTRA", active=False, prior=Prior.POLICY)
    graph = Graph(tuple(ops), found)
    return World(graph, initial, MockEnv(graph, rules))


def reachable(world: World) -> bool:
    """Least fixed point of all monotone transitions, with the full slot budget."""
    q, graph = world.initial, world.graph
    k = len(Slot)
    while graph.goal not in q.facts:
        previous = q
        for action in graph.enabled(q):
            if action.grants not in q.facts:
                outcome = perform(
                    world.env, q, action, MockBackend(), k, graph.scale(k)
                )
                q = outcome.observation.state
        if q == previous:
            return False
    return True


def generate_world(
    seed: int,
    *,
    facts=None,
    operators=None,
    guard_rate=0.25,
    read_rate=0.35,
    inactive_rate=0.10,
):
    """Generate a reachable layered DAG. Rates are design parameters, not estimates."""
    graph, initial, rules = _sample(
        seed, facts, operators, guard_rate, read_rate, inactive_rate
    )
    return World(graph, initial, MockEnv(graph, dict(rules)))


@lru_cache(maxsize=512)
def _sample(seed, facts, operators, guard_rate, read_rate, inactive_rate):
    rng = Random(seed)
    n = rng.randint(6, 14) if facts is None else facts
    m = rng.randint(6, 16) if operators is None else operators
    if type(n) is not int or type(m) is not int or not (6 <= n <= 14 and 6 <= m <= 16):
        raise ValueError("Expected 6..14 facts and 6..16 operators")
    if not (0 <= guard_rate <= 1 and 0 <= read_rate <= 1 and 0 <= inactive_rate < 1):
        raise ValueError("Invalid graph parameters")
    initial_count = max(1, n - m)
    facts = tuple(
        Fact(kind=Kind.FINDING if i == n - 1 else Kind.ASSET, name=f"F{i:02d}")
        for i in range(n)
    )
    initial = State(frozenset(facts[:initial_count]))
    # A bounded failure is preferable to an infinite loop for extreme user settings.
    for _ in range(1000):
        outputs = list(range(initial_count, n))
        outputs += rng.choices(outputs, k=m - len(outputs))
        rng.shuffle(outputs)
        ops, rules = [], {}
        for i, target in enumerate(outputs):
            name = f"OP{i:02d}"
            passive = rng.random() < read_rate
            # Passive actions only inspect initial facts. Every edge goes forward.
            pool = facts[: initial_count if passive else target]
            parents = frozenset(rng.sample(pool, rng.randint(1, min(3, len(pool)))))
            other = [f for f in pool if f not in parents and f not in initial.facts]
            guard = (
                frozenset([rng.choice(other)])
                if other and rng.random() < guard_rate
                else frozenset()
            )
            op = Operator(
                name=name,
                op_type=facts[target].kind,
                preconditions=parents,
                grants=facts[target],
                effect_class=Effect.READ_ONLY if passive else Effect.STATE_MUTATING,
                cost=rng.randint(1, 4),
                noise=rng.randint(0, 3),
                prior=rng.choice(tuple(Prior)),
            )
            ops.append(op)
            slot = None if rng.random() < inactive_rate else rng.choice(tuple(Slot))
            rules[name] = Rule(slot, guard)
        graph = Graph(tuple(ops), facts[-1])
        if reachable(World(graph, initial, MockEnv(graph, rules))):
            return graph, initial, tuple(rules.items())
    raise RuntimeError("Unable to sample a reachable graph after 1000 attempts")
