"""Replay the fixed-radius, fixed-size photo roster stress test."""
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
DISTANCES = "3bb3931e3af8849d4e31767d6bd50b0d1089ae0e2456c74c2213318e5f2291e4"
DECISIONS = "d4b7deba5af14a2bd5c9220a17c2e3ee0adaa228493dffbddbed644233cc92fe"
SESSIONS = "fe711e12eefca3b232ce5afd952b56a7653aeffa2a69d11f668e6fa33fd93a4b"
RADIUS = Decimal("0.10")
OUTCOMES = ("hit", "wrong", "multi", "empty")


def load(name, digest):
    raw = subprocess.check_output(["git", "show", f"{REVISION}:experiments/{name}"])
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Hash mismatch for {name}")
    return csv.DictReader(io.StringIO(raw.decode("utf-8")))


def classify(candidates, label):
    if len(candidates) != 1:
        return "multi" if candidates else "empty"
    return "hit" if label in candidates else "wrong"


def inputs():
    labels = {
        (row["date"], row["tag"]): row["label"]
        for row in load("id-sourcebalance-sessions.csv", SESSIONS)
        if row["mode"] == "full" and row["method"] == "original"
    }
    distances = defaultdict(dict)
    for row in load("id-sourcefrontier-distances.csv", DISTANCES):
        if row["batch"] == "original":
            key = (row["day"], row["tag"])
            assert row["label"] == labels[key]
            gallery = distances[key, row["mode"]]
            assert row["target"] not in gallery
            gallery[row["target"]] = Decimal(row["distance"])
    decisions = defaultdict(dict)
    for row in load("id-sourcephotos-decisions.csv", DECISIONS):
        if row["mode"] in ("full", "photo"):
            key = (row["day"], row["tag"])
            assert row["mode"] not in decisions[key]
            decisions[key][row["mode"]] = row
    for key, modes in decisions.items():
        assert set(modes) == {"full", "photo"}
        label = labels[key]
        full = distances[key, "full"]
        photo = distances[key, "photo"]
        assert all(full[name] == value for name, value in photo.items())
        compatible = {name for name, value in full.items() if value <= RADIUS}
        for mode, gallery in (("full", full), ("photo", photo)):
            row = modes[mode]
            outcome = classify(compatible & gallery.keys(), label)
            assert len(gallery) == int(row["gallery"])
            assert all(int(row[field]) == (outcome == field) for field in OUTCOMES)
        yield (*key, label, int(modes["full"]["valid"]), set(full), set(photo), compatible)


def score(rows, cutoff, exclude_label):
    days = defaultdict(list)
    for day, tag, label, valid, full, photo, compatible in rows:
        if valid >= cutoff and tag != "sw106a" and label not in exclude_label:
            days[day].append(
                (label, full - exclude_label, photo - exclude_label, compatible - exclude_label)
            )
    report = {}
    for day, queries in sorted(days.items()):
        observed = set().union(*(photo for _, _, photo, _ in queries))
        enrolled = set().union(*(full for _, full, _, _ in queries))
        swaps = list(product(sorted(observed), sorted(enrolled - observed)))
        counts = Counter()
        wrong_queries = set()
        wrong_swaps = set()
        for i, (label, full, photo, compatible) in enumerate(queries):
            assert full & observed == photo
            before = classify(compatible & photo, label)
            counts[f"photo_{before}"] += 1
            counts[f"full_{classify(compatible, label)}"] += 1
            if before != "hit":
                continue
            for remove, add in swaps:
                after = classify(compatible & ((observed - {remove}) | {add}), label)
                counts[f"hit_to_{after}"] += 1
                if after == "wrong":
                    wrong_queries.add(i)
                    wrong_swaps.add((remove, add))
        report[day] = dict(
            queries=len(queries),
            swaps=len(swaps),
            wrong_queries=len(wrong_queries),
            wrong_swaps=len(wrong_swaps),
            **counts,
        )
    totals = Counter()
    for counts in report.values():
        totals.update(counts)
    flips = totals["hit_to_wrong"]
    return dict(
        dates=len(days),
        totals=dict(totals),
        omission_range=[
            min((flips - row.get("hit_to_wrong", 0) for row in report.values()), default=0),
            max((flips - row.get("hit_to_wrong", 0) for row in report.values()), default=0),
        ],
        by_date=report,
    )


if __name__ == "__main__":
    rows = list(inputs())
    panels = {
        f"{cutoff}{suffix}": score(rows, cutoff, excluded)
        for cutoff in (128, 16)
        for suffix, excluded in (("", set()), ("_exclude_5720", {"5720"}))
    }
    print(json.dumps(panels, sort_keys=True))
