"""Paired trials, raw audit files, aggregate tables and independent replay checks."""

import csv
import hashlib
import json
import math
import platform
import sys
from collections import Counter
from dataclasses import asdict, fields
from importlib.metadata import version
from itertools import product
from pathlib import Path
from statistics import fmean, median

from . import __version__
from .engine import Run, simulate
from .inference import BOOT_SEED, RESAMPLES, paired
from .policies import MAIN, UNPRUNED, Score, Strategy
from .scenarios import HANDMADE, Scenario, make_world

LABELS = ["Rastgele", "OV", "OV + İz", "Spektral + İz", "Mesafe", "Mesafe + İz"]
FILES = ("runs.csv", "summary.csv", "table.md", "comparison.png", "contrasts.csv")


def scenarios(suite):
    if suite == "random":
        return (Scenario.RANDOM,)
    if suite == "handmade":
        return HANDMADE
    raise ValueError("Unknown benchmark suite")


def contrasts(runs):
    # All direct benchmark and ablation contrasts have a named control.
    comparisons = [
        ("ctqw_trace", "goal_dist_trace"),
        ("ctqw_trace", "goal_dist"),
        ("ctqw_trace", "mv_trace"),
        ("ctqw_trace", "random"),
        ("ctqw_trace", "mv"),
        ("goal_dist_trace", "goal_dist"),
        ("mv_trace", "mv"),
        ("mv_uniform", "mv"),
        ("mv_cost", "mv"),
        ("ctqw", "ctqw_trace"),
        ("ctqw_half", "ctqw_trace"),
        ("ctqw_double", "ctqw_trace"),
        ("ctqw_cost", "ctqw_trace"),
    ]
    worlds = sorted({r.scenario for r in runs})
    for scenario in ["all", *worlds]:
        for a, b in comparisons:
            yield from paired(runs, a, b, scenario)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_runs(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != [f.name for f in fields(Run)]:
            raise ValueError("Invalid raw table header")
        return [
            Run(**{f.name: f.type(row[f.name]) for f in fields(Run)}) for row in reader
        ]


def summary(runs):
    rows = []
    present = {r.scenario for r in runs}
    worlds = [s for s in Scenario if s in present]
    for scenario, strategy in product(["all", *worlds], Strategy):
        group = [
            r
            for r in runs
            if r.strategy == strategy and scenario in ("all", r.scenario)
        ]
        hits = [r.steps for r in group if r.success]
        if not group:
            raise ValueError("Missing comparison cell")
        rows.append(
            dict(
                scenario=str(scenario),
                strategy=str(strategy),
                n=len(group),
                topologies=len({r.topology_id for r in group}),
                hits=len(hits),
                success_pct=len(hits) * 100 / len(group),
                steps_to_goal=fmean(hits) if hits else None,
                **{
                    k: fmean(getattr(r, k) for r in group)
                    for k in (
                        "steps",
                        "attempts",
                        "cost",
                        "noise",
                        "reward",
                        "locks",
                        "suppressed",
                        "permutations",
                        "elapsed_ms",
                    )
                },
                median_ms=median(r.elapsed_ms for r in group),
            )
        )
    return rows


def table(rows):
    output = [
        "İz, durum kilidi + değişme (commutation) budamasını belirtir. "
        "Tek adımlı mesafe politikasında yalnız durum kilidi uygulanır. "
        "ctqw_trace spektral yürüyüş skorudur (CTQW’nin klasik simülasyonu).",
        "",
        "| Dünya | Politika | Topoloji | Hedef / n | Hedef adımı | Adım | Maliyet | Gürültü | "
        "Kilit | Eleme | Sıra | ms |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        values = [
            r["scenario"],
            r["strategy"],
            str(r["topologies"]),
            f"{r['hits']}/{r['n']}",
        ]
        for name in (
            "steps_to_goal",
            "steps",
            "cost",
            "noise",
            "locks",
            "suppressed",
            "permutations",
            "elapsed_ms",
        ):
            values.append("—" if r[name] is None else f"{r[name]:.3f}")
        output.append("| " + " | ".join(values) + " |")
    return "\n".join(output) + "\n"


def plot(rows, path):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    colors = ["#718397", "#5168B0", "#007F72", "#A4441E", "#9172B5", "#483379"]
    fig, axs = plt.subplots(2, 3, figsize=(16.8, 9.4))
    fig.subplots_adjust(
        left=0.1, right=0.975, top=0.79, bottom=0.15, wspace=0.85, hspace=0.56
    )
    fig.patch.set_facecolor("#F7F8FA")
    fig.text(
        0.032,
        0.915,
        "TraceWalk   /   Politika karşılaştırması",
        fontsize=22,
        weight="bold",
        color="#132D42",
    )
    fig.text(
        0.033,
        0.863,
        f"{rows[0]['topologies']} topoloji    •    Her strateji için {rows[0]['n']} koşu"
        "    •    Aynı tohumlar ve aynı adım sınırı",
        fontsize=12,
        color="#42566D",
    )
    primary = [r for r in rows if r["scenario"] == "all" and r["strategy"] in MAIN]
    panels = [
        ("success_pct", "Hedefe ulaşma (%)"),
        ("steps", "Harcanan adım"),
        ("elapsed_ms", "Çevrim süresi (ms)"),
        ("cost", "Maliyet"),
        ("noise", "Gürültü"),
        ("suppressed", "Elenen ilk aday"),
    ]
    for ax, (key, title) in zip(axs.flat, panels):
        values = [r[key] for r in primary]
        bars = ax.barh(LABELS, values, color=colors, height=0.58)
        ax.set_title(
            title, loc="left", fontsize=13, weight="bold", pad=10, color="#132D42"
        )
        ax.invert_yaxis()
        ax.set_xlim(0, max(values + [1]) * 1.29)
        ax.bar_label(bars, fmt="%.2f", fontsize=10, padding=5, color="#132D42")
        ax.set_facecolor("none")
        ax.tick_params(axis="both", length=0, labelcolor="#334C61", labelsize=10)
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
    fig.text(
        0.033,
        0.06,
        "OV = Ortalama–varyans   ·   İz = durum kilidi ve uygun öneklerde değişme budaması\n"
        "Spektral yürüyüş CTQW’nin klasik simülasyonudur. Ortalamalar başarısız koşuları içerir.",
        fontsize=11,
        color="#42566D",
    )
    fig.savefig(path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def validate(
    runs: list[Run],
    seeds: int,
    limit: int,
    k: int,
    score: Score,
    c: float,
    *,
    replay=False,
    suite="handmade",
):
    expected = Counter(product(scenarios(suite), range(seeds), Strategy))
    actual = Counter((r.scenario, r.seed, r.strategy) for r in runs)
    if not runs or actual != expected:
        raise ValueError("Incomplete, duplicated or unpaired design")
    for r in runs:
        if (r.limit, r.budget, r.score, r.c) != (limit, k, score, c):
            raise ValueError("Inconsistent experiment metadata")
        world = make_world(r.scenario, r.seed)
        scale = world.graph.scale(k)
        if not (
            r.topology_id == world.topology_id
            and r.status in ("goal", "exhausted", "horizon")
            and 0 < r.steps <= limit
            and r.steps <= r.attempts <= k * r.steps
            and r.attempts == r.executed
            and r.cost >= r.attempts
            and r.noise >= 0
            and 0 <= r.gained <= r.steps
            and 0 < r.elapsed_ms < math.inf
            and 0 <= r.locks <= r.steps - r.gained
            and min(r.suppressed, r.permutations) >= 0
            and (r.status != "horizon" or r.steps == limit)
            and (
                r.strategy not in UNPRUNED
                or not (r.locks or r.suppressed or r.permutations)
            )
            and r.reward == (r.gained * scale - r.cost - r.noise) / scale
        ):
            raise ValueError(f"Invalid run {r}")
        if replay:
            again = simulate(
                r.scenario, r.seed, r.strategy, limit=limit, k=k, score=score, c=c
            )
            if any(
                getattr(r, f.name) != getattr(again, f.name)
                for f in fields(Run)
                if f.name != "elapsed_ms"
            ):
                raise ValueError(f"Replay mismatch {r}")


def benchmark(
    out: Path, seeds=None, limit=24, k=3, score=Score.UCB, c=1.0, suite="handmade"
):
    if seeds is None:
        seeds = 320 if suite == "random" else 128
    if seeds < 1:
        raise ValueError("At least one seed is required")
    out.mkdir(parents=True, exist_ok=True)
    methods = list(Strategy)
    for method in methods:
        simulate(Scenario.ORDER, -1, method, limit=limit, k=k, score=score, c=c)
    runs = []
    for i, scenario in enumerate(scenarios(suite)):
        for seed in range(seeds):
            offset = (seed + i) % len(methods)
            for method in methods[offset:] + methods[:offset]:
                runs.append(
                    simulate(scenario, seed, method, limit=limit, k=k, score=score, c=c)
                )
    validate(runs, seeds, limit, k, score, c, suite=suite)
    rows = summary(runs)
    write_csv(out / "runs.csv", [asdict(r) for r in runs])
    write_csv(out / "summary.csv", rows)
    write_csv(out / "contrasts.csv", list(contrasts(runs)))
    (out / "table.md").write_text(table(rows), encoding="utf-8")
    plot(rows, out / "comparison.png")
    metadata = dict(
        version=__version__,
        system=platform.system(),
        release=platform.release(),
        machine=platform.machine(),
        python=sys.version.split()[0],
        libraries={p: version(p) for p in ("numpy", "pydantic", "matplotlib")},
        topologies=rows[0]["topologies"],
        inference=dict(unit="topology_id", bootstrap=RESAMPLES, seed=BOOT_SEED),
        config=dict(suite=suite, seeds=seeds, limit=limit, k=k, score=str(score), c=c),
        sha256={
            name: hashlib.sha256((out / name).read_bytes()).hexdigest()
            for name in FILES
        },
    )
    (out / "manifest.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return table(rows[: len(MAIN)])


def verify(out: Path):
    from matplotlib.image import imread

    meta = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for name in FILES:
        if (
            hashlib.sha256((out / name).read_bytes()).hexdigest()
            != meta["sha256"][name]
        ):
            raise ValueError(f"Hash mismatch {name}")
    runs = load_runs(out / "runs.csv")
    validate(runs, **meta["config"], replay=True)
    rows = summary(runs)
    if meta["topologies"] != rows[0]["topologies"] or meta["inference"] != dict(
        unit="topology_id", bootstrap=RESAMPLES, seed=BOOT_SEED
    ):
        raise ValueError("Inconsistent study metadata")
    if table(rows) != (out / "table.md").read_text(encoding="utf-8"):
        raise ValueError("Aggregate table mismatch")
    with (out / "summary.csv").open(encoding="utf-8", newline="") as stream:
        stored = list(csv.DictReader(stream))
    if stored != [{k: "" if v is None else str(v) for k, v in r.items()} for r in rows]:
        raise ValueError("Summary mismatch")
    with (out / "contrasts.csv").open(encoding="utf-8", newline="") as stream:
        actual = list(csv.DictReader(stream))
    if actual != [{k: str(v) for k, v in d.items()} for d in contrasts(runs)]:
        raise ValueError("Paired contrast mismatch")
    picture = imread(out / "comparison.png")
    if picture.ndim != 3 or picture.std() == 0:
        raise ValueError("Empty plot")
    return len(runs)
