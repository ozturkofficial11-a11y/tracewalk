"""Rebuild anonymous historical moments offline from two local snapshots."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def aggregate(epss, kev):
    catalogue = json.loads(kev.read_bytes())
    with gzip.open(epss, "rt", encoding="utf-8") as stream:
        header = stream.readline().strip()
        day = date.fromisoformat(header.split("score_date:")[1][:10])
        listed = {
            v["cveID"]
            for v in catalogue["vulnerabilities"]
            if date.fromisoformat(v["dateAdded"]) <= day
        }
        seen = set()
        moments = defaultdict(lambda: [0, Decimal(0), Decimal(0)])
        for row in csv.DictReader(stream):
            key, x = row["cve"], Decimal(row["epss"])
            if not (0 <= x <= 1) or key in seen:
                raise ValueError("Invalid score or duplicate row")
            seen.add(key)
            bucket = "listed" if key in listed else "unlisted"
            record = moments[bucket]
            record[0] += 1
            record[1] += x
            record[2] += x * x
    groups = {}
    for key in ("listed", "unlisted"):
        n, total, squares = moments[key]
        mean = total / n
        groups[key] = dict(
            n=n,
            total=str(total),
            squares=str(squares),
            mu=float(mean),
            sigma=float((squares / n - mean * mean).sqrt()),
        )
    return dict(
        source=header,
        epss_sha256=digest(epss),
        kev_sha256=digest(kev),
        catalogue=catalogue["catalogVersion"],
        unmatched=len(listed - seen),
        groups=groups,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epss", type=Path)
    parser.add_argument("kev", type=Path)
    args = parser.parse_args()
    print(json.dumps(aggregate(args.epss, args.kev), indent=2))
