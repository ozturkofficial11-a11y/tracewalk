"""One closed feedback loop with optional audit events."""

from dataclasses import dataclass
from time import perf_counter_ns

from .backends import Backend, MockBackend
from .domain import Slot
from .execution import perform
from .policies import Score, Strategy, planner
from .scenarios import Scenario, make_world


@dataclass(frozen=True)
class Run:
    scenario: str
    seed: int
    strategy: str
    score: str
    limit: int
    budget: int
    c: float
    status: str
    steps: int
    attempts: int
    executed: int
    cost: int
    noise: int
    reward: float
    gained: int
    locks: int
    suppressed: int
    permutations: int
    elapsed_ms: float
    final_state: str
    topology_id: str

    @property
    def success(self):
        return self.status == "goal"


def simulate(
    scenario: Scenario,
    seed: int,
    strategy: Strategy,
    *,
    limit: int = 24,
    k: int = len(Slot),
    score: Score = Score.UCB,
    c: float = 1.0,
    backend: Backend | None = None,
    events: list | None = None,
) -> Run:
    if (
        type(limit) is not int
        or limit <= 0
        or type(k) is not int
        or not 1 <= k <= len(Slot)
    ):
        raise ValueError("Invalid horizon or mutation budget")
    scenario, strategy, score = Scenario(scenario), Strategy(strategy), Score(score)
    backend = MockBackend() if backend is None else backend
    world = make_world(scenario, seed)
    graph, q = world.graph, world.initial
    scale = graph.scale(k)
    steps = attempts = executed = cost = noise = 0
    start = perf_counter_ns()
    policy = planner(strategy, graph, seed, k, score, c)
    while steps < limit and graph.goal not in q.facts:
        a = policy.choose(q)
        if a is None:
            break
        out = perform(world.env, q, a, backend, k, scale)
        obs = out.observation
        policy.observe(q, a, obs)
        steps += 1
        attempts += out.attempts
        executed += out.executed
        cost += out.cost
        noise += out.noise
        if events is not None:
            events.append(
                dict(
                    step=steps,
                    before=q.digest,
                    operator=a.name,
                    after=obs.state.digest,
                    novel=obs.novel,
                    reward=obs.reward,
                    attempts=out.attempts,
                    executed=out.executed,
                    cost=out.cost,
                    noise=out.noise,
                )
            )
        q = obs.state
    elapsed_ms = (perf_counter_ns() - start) / 1e6
    status = (
        "goal"
        if graph.goal in q.facts
        else ("horizon" if steps == limit else "exhausted")
    )
    r = policy.reducer
    gained = len(q.facts - world.initial.facts)
    return Run(
        scenario.value,
        seed,
        strategy.value,
        score.value,
        limit,
        k,
        c,
        status,
        steps,
        attempts,
        executed,
        cost,
        noise,
        (gained * scale - cost - noise) / scale,
        gained,
        len(r.blocked) if r else 0,
        r.suppressed if r else 0,
        r.permutations if r else 0,
        elapsed_ms,
        q.digest,
        world.topology_id,
    )
