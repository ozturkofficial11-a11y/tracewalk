"""Compute paired topology-level intervals and two-sided signed rank tests."""

import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracewalk.benchmark import load_runs
from tracewalk.inference import BOOT_SEED, RESAMPLES, paired
from tracewalk.policies import Strategy


def compare(path: Path, left: str, right: str, scenario="all"):
    rows = load_runs(path)
    print(
        f"{left} - {right} | {scenario} | percentile bootstrap B={RESAMPLES} seed={BOOT_SEED}"
    )
    for d in paired(rows, Strategy(left), Strategy(right), scenario):
        print(
            "{metric} n={topologies} mean={mean_delta:.6g} 95% CI=[{ci_low:.6g},"
            " {ci_high:.6g}] Wilcoxon W={w:g} p={p:.6g} nonzero={nonzero}"
            " lower/equal/higher={lower}/{equal}/{higher}".format(**d)
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--scenario", default="all")
    compare(**vars(parser.parse_args()))
