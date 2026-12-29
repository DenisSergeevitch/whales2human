"""May restart forecasts. See plan.md. No raw times or audio written."""

import csv
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass
from math import exp, inf
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "missed-codas"
sys.path.insert(0, str(HERE))
import find
import numpy as np
import soundfile
import xlrd


@dataclass(frozen=True)
class Call:
    row: int
    role: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]

    def ratio(self):
        x, y, z = self.marks[-3:]
        return max(0.5, min(2.0, (z - y) / (y - x)))


def load(path):
    tab = xlrd.open_workbook(str(path)).sheet_by_index(0)
    calls = []
    for i in range(1, tab.nrows):
        v = tab.row_values(i)
        marks = tuple(x for x in v[4:] if isinstance(x, float))
        if v[0] == "" or not marks:
            continue
        assert v[1] in (0, 1) and len(marks) == v[0] >= 2
        assert tuple(sorted(set(marks))) == marks
        calls.append(Call(i + 1, int(v[1]), marks))
    return sorted(calls, key=lambda x: (x.start, x.row))


def decide(origin, calls):
    e = origin.end
    t = e + 1
    past = [c for c in calls if c.start < t]
    if any(e < x < t for c in past for x in c.marks):
        return "busy"
    if any(c.end >= t for c in past):
        return "running"
    if sum(c.end == e for c in past) != 1:
        return "tie"
    groups = [[c for c in past if c.start >= t - 10 and c.role == j] for j in (0, 1)]
    if not all(groups):
        return "one_role"
    a, b = [max(g, key=lambda c: (c.end, -c.row)) for g in groups]
    if min(len(a.marks), len(b.marks)) < 3:
        return "short"
    if min(abs(x - y) for x in a.marks for y in b.marks) <= 0.001:
        return "shared"
    if len(a.marks) == len(b.marks) and max(abs(np.diff(a.marks) - np.diff(b.marks))) <= 0.003:
        return "echo"
    return a, b, (len(groups[0]) + 1) / 14, (len(groups[1]) + 1) / 14 / b.ratio()


def forecast(a, b):
    neither = exp(-4 * (a + b))
    return ((1 - neither) * a / (a + b), (1 - neither) * b / (a + b), neither, 1 - exp(-4 * b))


def loss(p, y):
    err = [(x - z) ** 2 for x, z in zip(p, y)]
    return sum(err[:3]), err[3]


def outcome(calls, t):
    x, y = [next((c for c in calls if c.role == j and t <= c.start < t + 4), None) for j in (0, 1)]
    a, b = (c.start if c else inf for c in (x, y))
    first = "N" if a == b == inf else "T" if a == b else "A" if a < b else "B"
    return (
        x.row if x else "-",
        y.row if y else "-",
        first,
        abs(a - b) <= 0.015,
        (
            float(a < b) + 0.5 * (first == "T"),
            float(b < a) + 0.5 * (first == "T"),
            float(first == "N"),
            float(y is not None),
        ),
    )


def audio(path, book, weights, answers):
    data, fs = soundfile.read(path, always_2d=True, dtype="float32")
    assert fs == 60000 and len(data) == soundfile.info(path).frames
    assert data[: len(data) // 6000 * 6000, 0].reshape(-1, 6000).any(1).all()
    duration = len(data) / fs
    del data
    peaks = find.clicks(str(path))[0]
    hits = find.search((str(path), False, book, weights[path.stem[2:5]]))[-1]
    hits = sorted((x["t0"], x["t1"]) for x in hits if not x["screened"] and x["score"] >= 0)
    votes = answers[path.stem]
    assert len(hits) == len(votes), path.stem
    return duration, peaks, [(s, e, vote in "yp") for (s, e), vote in zip(hits, votes)]


def collect(root):
    clips = [
        f"sw{tag}_Coda_{i}"
        for tag, ids in [
            ("140a", [2, 3, 15, 16]),
            ("140b", [11, 12, 13, 14, 25]),
            ("143a", [1, 2, 3, 4, 5, 6, 7, 9]),
        ]
        for i in ids
    ]
    hashes = {
        name: h
        for h, name in (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())
    }
    files = ["DominicaCodas.csv", "s19a.csv"] + [
        f"S04/{s}.{ext}" for s in clips for ext in ("xls", "flac")
    ]
    for name in files:
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == hashes[name], name
    book = find.rhythms(str(root))
    assert len(book) == 270
    weights = json.loads((HERE / "weights.json").read_text())
    with (HERE / "answers.csv").open() as f:
        answers = {r["recording"]: r["second_judge"] for r in csv.DictReader(f)}

    cases = []
    for day in ("140", "143"):
        counts = Counter()
        for stem in clips:
            if stem[2:5] != day:
                continue
            base = root / "S04" / stem
            calls = load(base.with_suffix(".xls"))
            dur, peaks, finds = audio(base.with_suffix(".flac"), book, weights, answers)

            def seen(mark, peaks=peaks):
                return np.min(np.abs(peaks - mark - 0.0002)) < 0.004

            counts["finds"] += len(finds)
            counts["accepted"] += sum(ok for _, _, ok in finds)
            counts["clicks"] += sum(len(c.marks) for c in calls)
            for c in calls:
                assert 0 <= c.start < c.end <= dur
                role = "AB"[c.role]
                counts[role] += 1
                counts[role + "_peak"] += int(seen(c.start))
            for c in sorted(calls, key=lambda x: (x.end, x.row)):
                t = c.end + 1
                d = decide(c, calls)
                prefix = [r for r in calls if r.start < t]
                assert d == decide(c, prefix) == decide(c, prefix + [Call(-1, 1, (t, t + 0.1))])
                if t < 10 or t + 4 > dur:
                    counts["early" if t < 10 else "late"] += 1
                    if not isinstance(d, str):
                        counts["edge_" + ("slow" if d[0].ratio() > 1 else "other")] += 1
                    continue
                if isinstance(d, str):
                    counts[d] += 1
                    continue
                a, b, ra, rb = d
                xa, xb, first, close, y = outcome(calls, t)
                flags = ""
                if close:
                    flags += "C"
                if not all(seen(m) for r in (a, b) for m in r.marks[-3:]):
                    flags += "P"
                for s, e, ok in finds:
                    if e > c.end and s < t + 4:
                        flags += ("Y" if ok else "U") + ("p" if s < t else "f")
                cases.append(
                    {
                        "day": day,
                        "stem": stem,
                        "origin": c.row,
                        "a": a,
                        "b": b,
                        "ra": ra,
                        "rb": rb,
                        "xa": xa,
                        "xb": xb,
                        "first": first,
                        "y": y,
                        "flags": flags,
                    }
                )
            print("clip", stem, len(calls), sum(x["stem"] == stem for x in cases), flush=True)
        print(day, dict(counts))
    return cases


def vectors(cases):
    for x in cases:

        def predict(q, x=x):
            return forecast(x["ra"], x["rb"] * q)

        p, q = predict(1), predict(x["a"].ratio())
        old, new = (np.array(loss(v, x["y"])) for v in (p, q))
        shifted = np.mean(
            [loss(predict(z["a"].ratio()), x["y"]) for z in cases if z["stem"] == x["stem"]], axis=0
        )
        x.update(p=p, q=q, scores=np.concatenate([old, new, old - new, old - shifted]))


def fmt(v):
    return " ".join(f"{z:.6f}" for z in v)


def report(cases):
    avg = []
    for day in ("140", "143"):
        selected = [x for x in cases if x["day"] == day]
        if not selected:
            return None
        avg.append(np.mean([x["scores"] for x in selected], axis=0))
    return np.mean(avg, axis=0)


def main(root):
    cases = collect(root)
    vectors(cases)
    print(
        "stem origin A B nextA nextB first flags qA qB history(A B N anyB) "
        "relative(A B N anyB) gains(race anyB)"
    )
    for x in cases:
        print(
            x["stem"],
            x["origin"],
            x["a"].row,
            x["b"].row,
            x["xa"],
            x["xb"],
            x["first"],
            x["flags"] or "-",
            fmt([x["a"].ratio(), x["b"].ratio()]),
            fmt(x["p"]),
            fmt(x["q"]),
            fmt(x["scores"][4:6]),
        )
    print("history relative gains shiftedGains (race anyB for each)")
    for panel, drop in [
        ("primary", ""),
        ("wide", "C"),
        ("peaks", "P"),
        ("accepted", "Y"),
        ("unscreened", "YU"),
    ]:
        group = [x for x in cases if not set(drop).intersection(x["flags"])]
        for day in ("140", "143"):
            rows = [x for x in group if x["day"] == day]
            if rows:
                print(
                    panel,
                    day,
                    len(rows),
                    dict(Counter(x["first"] for x in rows)),
                    "anyB",
                    int(sum(x["y"][3] for x in rows)),
                    fmt(np.mean([x["scores"] for x in rows], axis=0)),
                )
                if not drop:
                    print(
                        "slowA/first", dict(Counter((x["a"].ratio() > 1, x["first"]) for x in rows))
                    )
        total = report(group)
        if total is not None:
            print(panel, "equal", fmt(total))
    for stem in sorted({x["stem"] for x in cases}):
        reduced = report([x for x in cases if x["stem"] != stem])
        print("without", stem, fmt(reduced[4:6]) if reduced is not None else "unsupported")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
