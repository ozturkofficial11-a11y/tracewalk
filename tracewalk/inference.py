"""Paired contrasts with one observation per public topology."""

from collections import defaultdict
from functools import lru_cache
from statistics import fmean

import numpy as np

RESAMPLES = 10_000
BOOT_SEED = 20261216
METRICS = ("success_pct", "steps", "cost", "noise")


@lru_cache(maxsize=2)
def _draws(n):
    return np.random.default_rng(BOOT_SEED).integers(
        n, size=(RESAMPLES, n), dtype=np.int32
    )


def bootstrap(differences):
    """Percentile interval for the paired mean, resampling whole topologies."""
    x = np.asarray(differences, dtype=float)
    if x.ndim != 1 or not x.size or not np.isfinite(x).all():
        raise ValueError("Expected finite paired differences")
    if np.all(x == x[0]):
        return float(x[0]), float(x[0])
    if x.size <= 512:
        means = x[_draws(len(x))].mean(axis=1)
    else:
        rng = np.random.default_rng(BOOT_SEED)
        means = np.concatenate(
            [
                x[rng.integers(len(x), size=(100, len(x)), dtype=np.int32)].mean(axis=1)
                for _ in range(RESAMPLES // 100)
            ]
        )
    return tuple(float(v) for v in np.quantile(means, [0.025, 0.975], method="linear"))


def wilcoxon(differences):
    """Two-sided signed ranks. Exact sign randomization, midranks, zero deletion."""
    x = np.asarray(differences, dtype=float)
    if x.ndim != 1 or not x.size or not np.isfinite(x).all():
        raise ValueError("Expected finite paired differences")
    x = x[x != 0]
    if not x.size:
        return 0.0, 1.0, 0
    _, inverse, counts = np.unique(abs(x), return_inverse=True, return_counts=True)
    ranks = (2 * counts.cumsum() - counts + 1)[inverse]
    # Doubled ranks are integral even for ties. Only retain the lower tail.
    cutoff = int(min(ranks[x > 0].sum(), ranks[x < 0].sum()))
    # Python integers keep assignment counts exact even beyond 2**64.
    # Float reductions can vary by one ulp with the NumPy SIMD implementation.
    counts = np.zeros(cutoff + 1, dtype=object)
    counts[0] = 1
    for rank in sorted(ranks):
        if rank <= cutoff:
            counts[rank:] += counts[:-rank]
    tail = int(sum(counts))
    assignments = 1 << len(x)
    return cutoff / 2, min(assignments, 2 * tail) / assignments, len(x)


def paired(rows, left, right, scenario="all"):
    """Reject incomplete or differently configured pairs before grouping."""
    cells = defaultdict(dict)
    for row in rows:
        if scenario not in ("all", row.scenario) or row.strategy not in (left, right):
            continue
        key = (
            row.scenario,
            row.seed,
            row.topology_id,
            row.limit,
            row.budget,
            row.score,
            row.c,
        )
        if row.strategy in cells[key]:
            raise ValueError("Duplicate trial")
        cells[key][row.strategy] = row
    if not cells or left == right or any(len(pair) != 2 for pair in cells.values()):
        raise ValueError("Missing or mismatched pairs")
    groups = defaultdict(list)
    for cell in cells.values():
        a, b = cell[left], cell[right]
        groups[a.topology_id].append((a, b))

    def value(r, key):
        return 100 * int(r.success) if key == "success_pct" else getattr(r, key)

    for metric in METRICS:
        diffs = [
            fmean(value(a, metric) - value(b, metric) for a, b in groups[t])
            for t in sorted(groups)
        ]
        lo, hi = bootstrap(diffs)
        w, p, nz = wilcoxon(diffs)
        yield dict(
            scenario=str(scenario),
            left=str(left),
            right=str(right),
            metric=metric,
            topologies=len(diffs),
            mean_delta=fmean(diffs),
            ci_low=lo,
            ci_high=hi,
            w=w,
            p=p,
            nonzero=nz,
            lower=sum(d < 0 for d in diffs),
            equal=diffs.count(0),
            higher=sum(d > 0 for d in diffs),
        )
