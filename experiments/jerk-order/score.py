"""Reconstruct the T-286 date, then challenge the ordering of paired ends."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
S = 10**9  # nanoseconds
MS = S // 1000
DT = S // 10
MEDIAN = 1449715 * MS
OFF = {"a": 36851 * S, "b": 32423 * S}


def ticks(value):
    t = Decimal(value) * S
    assert t == int(t)
    return int(t)


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    role: int
    times: tuple

    @property
    def end(self):
        return self.times[-1]

    @property
    def gaps(self):
        return tuple(v - u for u, v in pairwise(self.times))


def inputs(folder):
    pins = dict(line.split()[::-1] for line in
                (ROOT / "experiments/inputs.sha256").read_text().splitlines())

    def checked(name):
        file = folder / name
        with file.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == pins[name]
        return file

    rows = {}
    with checked("S01/sperm-whale-dialogues.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["REC"].startswith(("sw090a", "sw090b")):
                gaps = [ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
                times = tuple(accumulate(gaps, initial=ticks(r["TsTo"])))
                rows[i] = Mark(i, r["REC"][5], int(r["Whale"]), times)
    mats = {t: loadmat(checked(f"S06/sw15_090{t}prh10.mat"), squeeze_me=True,
                       variable_names=["fs", "A", "p", "pitch"]) for t in OFF}
    return rows, mats


def alike(a, b):
    return len(a.times) == len(b.times) and all(
        abs(g - h) <= 2 * MS for g, h in zip(a.gaps, b.gaps))


def replay(tag, calls, mat, flagged):
    assert mat["fs"] == 10
    a = mat["A"].astype(float)
    jerk = np.r_[np.nan, 10 * np.linalg.norm(np.diff(a, axis=0), axis=1)]
    lo = max(0, min(c.times[0] for c in calls) // DT - 6000)
    hi = min(len(a) - 1, max(c.end for c in calls) // DT + 6000)
    if tag == "b":
        hi = min(hi, 324550)
    theta = np.nanpercentile(jerk[lo:hi+1], 95)
    high = jerk > theta
    bad = [u for c in calls if c in flagged for u in c.times]
    kept, counts = set(), Counter()
    last = -100 * S
    for c in sorted(calls, key=lambda r: (r.times[0], r.line)):
        if c.role < 2:
            continue
        pre = c.times[0] - 21 * DT
        if any(pre - 30 * S <= u <= c.end + 2 * S for u in bad):
            counts["duplicate"] += 1
            continue
        left, right = pre // DT - 119, c.end // DT + 60
        if left < lo or right > hi:
            counts["span"] += 1
            continue
        assert all(np.isfinite(v[left:right+1]).all() for v in
                   (jerk, mat["pitch"], mat["p"]))
        if pre < last + 2 * S:
            counts["spacing"] += 1
            continue
        last = c.end
        kept.add(c)
    print(tag, "rows", len(calls), "flagged rows", len(set(calls) & flagged),
          "exclusions", dict(counts), "kept", len(kept), "threshold", round(theta, 6))
    return kept, high


def window(high, t):
    k = t // DT
    w = high[k:k+21].tolist()
    return int(any(w[1:])), int(any(not i and j for i, j in pairwise(w))), int(w[0] and w[1])


def summary(calls, high):
    for name, shift in (("PRE", True), ("POST", False)):
        scores = [window(high[c.tag], c.times[0] - 21 * DT if shift else c.end)
                  for c in calls]
        print(name, "any / new / continuing", *map(sum, zip(*scores)))


def links(rows, kept, flagged):
    table = ROOT / "tools/coda-pairs.csv"
    assert hashlib.sha256(table.read_bytes()).hexdigest() == (
        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    anchors, targets, counts = [], [], Counter()
    for r in csv.DictReader(table.read_text().splitlines()):
        if (r["table"], r["tag"], r["other_tag"]) != ("dialogues", "sw090a", "sw090b"):
            continue
        a, b = rows[int(r["line"])], rows[int(r["other_line"])]
        offsets = [x - y for x, y in zip(a.times, b.times)]
        if (r["part"] != "0" or r["click_twice"] or len(a.times) < 3 or
                not alike(a, b) or min(a.gaps + b.gaps) < 15 * MS or
                max(offsets) - min(offsets) > 5 * MS):
            counts["alignment"] += 1
            continue
        anchors.append((a.end, a.end - b.end))
        if (a.role == 1) == (b.role == 1) or {a, b} & flagged:
            counts["credit"] += 1
            continue
        caller, receiver = (a, b) if a.role == 1 else (b, a)
        if receiver not in kept:
            counts["not retained"] += 1
        elif any(abs(t - c.end) <= 5 * MS for c in (a, b) for d in rows.values()
                 if d.tag == c.tag and c != d for t in d.times):
            counts["competition"] += 1
        elif any(c.times[0] < 10 * S or c.end + 10 * S > OFF[c.tag] for c in (a, b)):
            counts["attachment"] += 1
        else:
            targets.append((caller, receiver))
    print("anchors", len(anchors), "targets", len(targets), "losses", dict(counts))
    return anchors, targets


def compare(targets, high, shift):
    changed, queries = Counter(), []
    for a, b in targets:
        proj = a.end + (MEDIAN if b.tag == "a" else -MEDIAN)
        h = high[b.tag]
        k = b.end // DT
        if window(h, b.end)[0] != window(h, proj)[0]:
            changed["POST label"] += 1
        for i in range(k - 2, k + 4):
            u = i * DT
            if abs(u - b.end) > 210 * MS or h[i+shift-1] or not h[i+shift]:
                continue
            if (u > b.end) != (u > proj):
                changed["local first" if u > b.end else "projection first"] += 1
                changed["whole interval"] += min(proj, b.end) < u - DT and u < max(proj, b.end)
                if not shift:
                    print("switch A/B lines", a.line, b.line, "receiver", b.tag,
                          "index", i, "ms past local/projected", (u-b.end)/MS, (u-proj)/MS)
            if b.tag == "b":
                # Crossing after projected end iff d(a.end) > a.end - u.
                queries.append((a.end, a.end - u, True, u > b.end, b.line))
            else:
                # After projected end iff u - d(u) > a.end.
                queries.append((u, u - a.end, False, u > b.end, b.line))
    print("motion shift", shift, "samples. Projected first / local first / whole interval",
          changed["projection first"], changed["local first"], changed["whole interval"])
    if shift == 0:
        print("POST label changes", changed["POST label"])
    return queries


def union(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(hi, out[-1][1]))
        else:
            out.append((lo, hi))
    return out


def bounds(anchors, queries, budget):
    # At 20 ppm a nanosecond buys 1/50000 ns of offset. In those
    # units all bounds are integral. Doubling also represents open
    # intervals exactly: pairwise lower-upper tests need <=2 spare
    # ticks for strict ends, and any nonzero slack is at least two.
    scale = 100000
    events = [(x, d, None) for x, d in anchors]
    events.extend((x, d, (greater, after, row)) for x, d, greater, after, row in queries)
    state = {frozenset(): [(-10**20, 10**20)]}
    last = 0
    for x, d, test in sorted(events, key=lambda e: e[0]):
        radius = 2 * (x - last)
        last = x
        out = defaultdict(list)
        for flipped, spans in state.items():
            for lo, hi in spans:
                lo -= radius
                hi += radius
                if test is None:
                    lo = max(lo, (d - budget) * scale)
                    hi = min(hi, (d + budget) * scale)
                    if lo <= hi:
                        out[flipped].append((lo, hi))
                    continue
                greater, after, row = test
                # Equality is never strictly after.
                cut = d * scale + int(greater)
                for left, right, pred in ((lo, min(hi, cut-1), not greater),
                                          (max(lo, cut), hi, greater)):
                    if left <= right:
                        key = flipped if pred == after else flipped | {row}
                        out[key].append((left, right))
        state = {key: union(v) for key, v in out.items()}
    if not state:
        return "infeasible"
    scores = list(map(len, state))
    return min(scores), max(scores), sorted(set().union(*state))


def main(folder):
    rows, mats = inputs(folder)
    by = {t: [c for c in rows.values() if c.tag == t] for t in OFF}
    flagged = {c for a in by["a"] for b in by["b"]
               if a.role == b.role == 1 and alike(a, b) for c in (a, b)}
    kept, high = set(), {}
    for tag in OFF:
        selected, high[tag] = replay(tag, by[tag], mats[tag], flagged)
        kept.update(selected)
    print("parent", len(kept))
    summary(kept, high)
    anchors, targets = links(rows, kept, flagged)
    print("targets by B", dict(Counter(b.tag for _, b in targets)))
    print("max fixed residual in ms", max(abs(d - MEDIAN) for _, d in anchors) / MS)
    summary([b for a, b in targets], high)
    for shift in (0, -100, 100, -1, 1):
        q = compare(targets, high, shift)
        for ms in (20, 200):
            print(ms, "ms: min, max, possible B lines", bounds(anchors, q, ms * MS))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
