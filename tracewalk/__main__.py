"""TraceWalk command line."""

import argparse
import json
import math
from dataclasses import asdict
from pathlib import Path

from .backends import MockBackend, OllamaBackend, OpenAICompatibleBackend
from .benchmark import benchmark, verify
from .engine import simulate
from .policies import Score, Strategy
from .scenarios import Scenario

BACKENDS = {
    "mock": MockBackend,
    "ollama": OllamaBackend,
    "compatible": OpenAICompatibleBackend,
}


def main():
    parser = argparse.ArgumentParser(prog="tracewalk", description=__doc__)
    commands = parser.add_subparsers(required=True, dest="action")
    run = commands.add_parser("run", help="Trace a single synthetic episode")
    run.add_argument(
        "--scenario", type=Scenario, choices=list(Scenario), default=Scenario.ORDER
    )
    run.add_argument(
        "--strategy",
        type=Strategy,
        choices=list(Strategy),
        default=Strategy.CTQW_TRACE,
        help="spectral_trace aliases ctqw_trace (classical spectral walk)",
    )
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--backend", choices=BACKENDS, default="mock")
    bench = commands.add_parser("benchmark", help="Compare all policies in memory")
    bench.add_argument("--seeds", type=int)
    bench.add_argument("--suite", choices=["handmade", "random"], default="handmade")
    check = commands.add_parser("verify", help="Check artifacts and replay all trials")
    bench.add_argument("--out", type=Path, default=Path("runs"))
    check.add_argument("--out", type=Path, nargs="+", default=[Path("runs")])
    for p in (run, bench):
        p.add_argument("--limit", type=int, default=24)
        p.add_argument("--k", type=int, choices=(1, 2, 3), default=3)
        p.add_argument("--score", type=Score, choices=list(Score), default=Score.UCB)
        p.add_argument("--c", type=float, default=1.0)
    args = vars(parser.parse_args())
    command = args.pop("action")
    if command == "verify":
        for directory in args["out"]:
            print(f"{directory} — {verify(directory)} runs verified")
        return
    if (
        args["limit"] <= 0
        or not math.isfinite(args["c"])
        or args["c"] < 0
        or (args.get("seeds") is not None and args["seeds"] <= 0)
    ):
        parser.error("Expected positive horizon, positive seed count and finite c >= 0")
    if command == "benchmark":
        print(benchmark(**args))
    else:
        events = []
        backend = BACKENDS[args.pop("backend")]()
        result = simulate(**args, backend=backend, events=events)
        print(json.dumps({"result": asdict(result), "events": events}, indent=2))


if __name__ == "__main__":
    main()
