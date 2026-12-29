"""Recount from truncated lists, compare each forecast and bound a common step."""

import csv
import gzip
import hashlib
import itertools
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from math import fsum, isfinite, log2
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = (
    "199a 199b 199c",
    "182a 182b",
    "186a 186b",
    "244a 245a",
    "255b 255c",
    "259a 259b",
)


def records(file, digest):
    source = HERE.parent / file
    assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
    with gzip.open(source, "rt") as f:
        yield from csv.DictReader(f)


def tables():
    events = defaultdict(list)
    pressure = defaultdict(list)
    for n, r in enumerate(
        records(
            "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
            "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
        ),
        1,
    ):
        try:
            a = round(1000 * float(r["GMTtime"]))
            d = round(1000 * float(r["duration"]))
        except (ValueError, OverflowError):
            continue
        if d > 0:
            events[r["ind"][5:], r["label"]].append((a, n, a + d))
    for r in records(
        "tagged-course/norway/headings.csv.gz",
        "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    ):
        dt = datetime.fromisoformat(r["start_utc"]) - datetime(1970, 1, 1)
        pressure[r["tag"][5:]].append(
            (
                round(dt.total_seconds() * 1000),
                float(r["least_depth_m"] or "nan"),
                r["sonar"] == "yes",
            )
        )
    for seq in [*events.values(), *pressure.values()]:
        seq.sort()
    return events, pressure


def prefix(rows, t):
    # All endpoints at t or later become a single open boundary.
    out = []
    for start, n, end in rows:
        if start >= t:
            break
        if not out or start > out[-1][1]:
            out.append([start, min(end, t), n])
        elif end > out[-1][1]:
            out[-1][1] = min(end, t)
    return out


def features(seq, minutes, t):
    depth = [x for x in minutes if x[0] + 60000 <= t]
    if len(depth) < 2:
        return
    (old, z, _), (now, d, sonar) = depth[-2:]
    if now - old != 60000 or now + 120000 <= t or not isfinite(z + d) or d < 100:
        return
    lengths = [e - s for s, e, _ in seq[-6:-1]]
    return [
        log2(lengths[-1] / 1000),
        log2(sorted(lengths)[2] / 1000),
        d / 100,
        (d - z) / 50,
        sonar,
    ]


def independent(events, pressure):
    for group, names in enumerate(PAIRS):
        tags = names.split()
        for idx, b in enumerate(tags):
            a = tags[idx - 1]
            used = set()
            full = {s: e for s, e, _ in prefix(events[b, "RC"], float("inf"))}
            for r in sorted({s for s, _, _ in events[a, "RC"]}):
                t = r + 5000
                # A second regular start could follow r before t.
                ar = [row for row in prefix(events[a, "RC"], t) if row[0] <= r]
                if len(ar) < 6 or ar[-1][0] != r:
                    continue
                buzz = prefix(events[a, "BUZZ"], t)
                if len(buzz) < 7:
                    continue
                s, e, number = buzz[-1]
                if s >= r or e > r or r - e > 30000 or ar[-2][0] > s:
                    continue
                br = prefix(events[b, "RC"], t)
                if len(br) < 6:
                    continue
                start, stop, recipient = br[-1]
                if start in used or stop != t or t - start < 15000:
                    continue
                if any(
                    abs(u - s) <= 1000 or u >= start
                    for u, _, _ in prefix(events[b, "BUZZ"], t)
                ):
                    continue
                x = features(br, pressure[b], t)
                w = features(ar, pressure[a], t)
                if not x or not w:
                    continue
                used.add(start)
                if min(pressure[b][-1][0], pressure[a][-1][0]) + 60000 < t + 15000:
                    continue
                # End B exactly now, remove later rows and add an onset at t.
                forced = [(i, n, min(j, t)) for i, n, j in events[b, "RC"] if i < t]
                assert prefix(forced + [(t, -1, t + 1000)], t) == br
                lengths = [j - i for i, j, _ in buzz[-7:]]
                short = lengths[-1] < min(lengths[1:6])
                stale = lengths[-2] < min(lengths[:5])
                shared = [
                    log2((t - start) / 1000),
                    *x,
                    *w,
                    log2((e - s) / 1000),
                    log2(sorted(lengths[1:6])[2] / 1000),
                    log2(1 + (r - e) / 1000),
                ]
                key = (number, ar[-1][2], recipient)
                yield (
                    (group, b, t),
                    key,
                    shared,
                    (short, stale, full[start] <= t + 15000),
                )


def oracle(rows):
    # (weight, baseline, residual, outcome), with one vote per group.
    stops = {0.0}
    for _, p, d, _ in rows:
        if d:
            stops.add(((d > 0) - p) / d)
    edges = sorted(stops)
    for lo, hi in itertools.pairwise(edges):
        live = [(w, p, d, y) for w, p, d, y in rows if 0 < p + d * (lo + hi) / 2 < 1]
        a = fsum(w * d * d for w, p, d, y in live)
        if a:
            h = fsum(w * d * (y - p) for w, p, d, y in live) / a
            if lo < h < hi:
                stops.add(h)

    def loss(h):
        return fsum(w * (y - min(1, max(0, p + h * d))) ** 2 for w, p, d, y in rows)

    best = min(stops, key=loss)
    print(
        f"shared {loss(0):.10f}, fixed {loss(0.1):.10f}, best h {best:.10f}, loss {loss(best):.10f}, saving {100 * (1 - loss(best) / loss(0)):.6f}%"
    )


def main():
    report = subprocess.check_output(
        [sys.executable, "-I", str(HERE / "score.py"), "--cases"], text=True
    )
    reference = {}
    for line in report.splitlines():
        if line.startswith("case "):
            parts = line.split()
            assert tuple(map(int, parts[1:4])) not in reference
            reference[tuple(map(int, parts[1:4]))] = tuple(map(float, parts[4:11]))
    rows = sorted(independent(*tables()))
    sizes = Counter(i[0] for i, *_ in rows)
    weighted = []
    for (g, _, _), key, x, (short, stale, y) in rows:
        choices = []
        for index, _, z, labels in rows:
            if index[0] != g:
                diffs = [abs(u - v) for u, v in zip(x, z)]
                choices.append((fsum(diffs), fsum(diffs[:6]), index, labels))

        def estimates(options, short=short, stale=stale):
            a, b, c = zip(*(row[3] for row in options[:25]))
            return (sum(c) + 1) / 27, short - sum(a) / 25, stale - sum(b) / 25

        p, d, old = estimates(sorted(choices, key=lambda row: (row[0], row[2])))
        own = estimates(sorted(choices, key=lambda row: (row[1], row[2])))[0]
        guessed = (
            short,
            stale,
            y,
            own,
            p,
            min(1, max(0, p + d / 10)),
            min(1, max(0, p + old / 10)),
        )
        observed = reference.pop(key)
        assert (
            max(abs(u - v) for u, v in zip(guessed, observed, strict=True)) < 1e-12
        ), key
        weighted.append((1 / (len(sizes) * sizes[g]), p, d, y))
    assert not reference
    print(len(rows), "prefix decisions, labels and all four forecasts agree")
    oracle(weighted)


if __name__ == "__main__":
    main()
