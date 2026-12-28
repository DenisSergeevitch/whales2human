"""Last-mark order at the first possible change of pace. Times in ns."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EARLY = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091a", "sw097a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a"]
MS = 10**6


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    role: str
    t: tuple
    n: int
    own: int = 0
    other: int = 0

    def features(self, k):
        return (*(v - u for u, v in pairwise(self.t[:k])), self.own * 20 * MS, self.other * 20 * MS)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong S19A version")
    groups = defaultdict(list)
    lengths = defaultdict(Counter)

    def ns(x):
        return round(Decimal(x or "0") * 10**9)

    with path.open(encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            n = int(r["nClicks"])
            gaps = []
            for j in range(1, n):
                g = ns(r.get(f"ICI{j}"))
                if g <= 0:
                    break
                gaps.append(g)
            t = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
            for key in ["export", "early" if tag in EARLY else "later" if tag in LATER else "unused"]:
                lengths[key][min(n, 4)] += 1
                if len(t) < n:
                    lengths[key]["broken"] += 1
                    lengths[key]["prefix", len(t)] += 1
            if tag in EARLY + LATER:
                groups[tag, r["REC"], r["Bout"]].append(Row(i, tag, r["Whale"], t, n))
    for k, c in lengths.items():
        print(k, c)
    for seq in groups.values():
        seq.sort(key=lambda r: (r.t[0], r.line))
        for i, r in enumerate(seq):
            past = [p for p in seq[:i] if 0 < r.t[0] - p.t[0] <= 10000 * MS]
            own = sum(p.role == r.role for p in past)
            seq[i] = replace(r, own=own, other=len(past) - own)
    return list(groups.values())


def screen(a, b, others):
    if a.role == b.role:
        return "same"
    if any(r.t[0] in (a.t[0], b.t[0]) for r in others) or a.t[0] == b.t[0]:
        return "ties"
    if len(a.t) < 2 or not (0 < b.t[0] - a.t[0] <= 150 * MS and b.t[0] < a.t[1]):
        return "start"
    if len(a.t) < 3:
        return "missing A3"
    k = sum(t <= a.t[2] for t in b.t)
    if k not in (2, 3):
        return "B count"
    if any(not 30 * MS <= v - u <= 400 * MS for t in (a.t[:3], b.t[:k]) for u, v in pairwise(t)):
        return "gap"
    if any(abs(u - v) <= 2 * MS for u in a.t[:3] for v in b.t[:k]):
        return "shared"
    if any(a.t[0] <= u <= a.t[2] for r in others for u in r.t):
        return "third row"
    return k


def endings(row, k, wait, pool):
    x = row.features(k)
    ranked = []
    for r in pool:
        if r.n < k or (r.n > k and r.t[k] - r.t[k - 1] <= wait):
            continue
        distance = sum(abs(u - v) for u, v in zip(x, r.features(k)))
        ranked.append((distance, r.line, r))
    return [tuple(t - r.t[k - 1] - wait for t in r.t[k - 1 :]) for _, _, r in sorted(ranked)[:21]]


def predict(a, b, k, pool):
    # All times relative to issue. Tail[0] is the last observed mark.
    left = endings(a, 3, 0, pool)
    right = endings(b, k, a.t[2] - b.t[k - 1], pool)
    if not left or not right:
        return None
    slow = 10 * (a.t[2] - a.t[1]) >= 11 * (a.t[1] - a.t[0])
    pred = {"slow": slow, "k": k, "na": mean(len(t) - 1 for t in left), "nb": mean(len(t) - 1 for t in right)}
    for name, floor in [("base", None), ("floor", 3), ("free", 2)]:
        tails = [t[:-1] if floor and len(t) > 1 and k + len(t) - 1 > floor else t for t in right]
        pred[name] = mean(t[-1] + 25 * MS < s[-1] for t in tails for s in left)
        pred[name + "B"] = mean(t[-1] <= 200 * MS for t in tails)
        pred[name + "2"] = mean(k + len(t) - 1 == 2 for t in tails)
    return pred


def run(groups, tags, shift=0, omit=None):
    rows = [r for g in groups for r in g if r.tag in EARLY and r.tag != omit and len(r.t) == r.n]
    drop = Counter()
    cases = []
    for tag in tags:
        if tag == omit:
            continue
        pool = [r for r in rows if r.tag != tag]
        for seq in groups:
            if seq[0].tag != tag:
                continue
            for i, (a, origin) in enumerate(pairwise(seq)):
                b = replace(origin, t=tuple(t + shift * MS for t in origin.t))
                others = seq[:i] + seq[i + 2 :]
                k = screen(a, b, others)
                if isinstance(k, str):
                    drop[k] += 1
                    continue
                issue = a.t[2]
                visible = [
                    replace(r, t=tuple(t for t in r.t if t <= issue), n=0)
                    for r in [a, b, *others]
                    if r.t[0] <= issue
                ]
                assert screen(*visible[:2], visible[2:]) == k
                p = predict(*visible[:2], k, pool)
                assert p == predict(a, b, k, pool)
                if a.n != len(a.t) or b.n != len(b.t) or p is None:
                    drop["broken" if p else "unsupported"] += 1
                    continue
                end_a, end_b = a.t[-1] - issue, b.t[-1] - issue
                p.update(
                    tag=tag,
                    a=a.line,
                    b=b.line,
                    issue=issue,
                    A=end_a / MS,
                    B=end_b / MS,
                    y=int(end_b + 25 * MS < end_a),
                    z=int(end_b <= 200 * MS),
                    delta=end_a - end_b - 25 * MS,
                    clear=all(abs(u - v) > 2 * MS for u in a.t for v in b.t),
                    distinct=abs((a.t[1] - a.t[0]) - (b.t[1] - b.t[0])) > 2 * MS,
                    future=min(end_a, end_b) >= 50 * MS,
                    clicks=a.n + b.n,
                )
                cases.append(p)
    if not shift and omit is None:
        print(
            "drops",
            drop,
            "used",
            len(cases),
            "rows",
            len({p[x] for p in cases for x in "ab"}),
            "marks",
            sum(p["clicks"] for p in cases),
        )
    return cases


def scores(p, prev):
    x, y = p["base"], p["y"]
    q = p["floor"] if p["slow"] else x
    b = p["floorB"] if p["slow"] else p["baseB"]

    def gain(v, label=y):
        return (x - label) ** 2 - (v - label) ** 2

    return {
        "base": (x - y) ** 2,
        "edited": (q - y) ** 2,
        "gain": gain(q),
        "Bgain": (p["baseB"] - p["z"]) ** 2 - (b - p["z"]) ** 2,
        "free": gain(p["free"]) if p["slow"] else 0,
        "always": gain(p["floor"]),
        "rotate": gain(p["floor"]) if prev["slow"] else 0,
        "null": -((x - q) ** 2),
        "best": gain(q, 1),
        "low": gain(q, int(p["delta"] > 200 * MS)),
        "high": gain(q, int(p["delta"] > -200 * MS)),
    }


def summarize(cases, name, verbose=False):
    days = defaultdict(list)
    for p in cases:
        days[p["tag"]].append(p)
    means = []
    rotated = []
    changed = Counter()
    for tag, seq in days.items():
        seq.sort(key=lambda p: (p["issue"], p["a"]))
        s = [scores(p, seq[i - 1]) for i, p in enumerate(seq)]
        day = {k: mean(v[k] for v in s) for k in s[0]}
        means.append(day)
        if len(seq) > 1:
            rotated.append(day)
        changed[tag] = sum(v["gain"] != 0 for v in s)
        if verbose:
            print(
                tag,
                len(seq),
                sum(p["slow"] for p in seq),
                sum(p["y"] for p in seq),
                changed[tag],
                *(round(day[k], 6) for k in ("base", "edited", "gain", "Bgain", "free")),
            )
            for p, v in zip(seq, s):
                keys = [
                    "a",
                    "b",
                    "k",
                    "slow",
                    "na",
                    "nb",
                    "A",
                    "B",
                    "y",
                    "z",
                    "base",
                    "floor",
                    "free",
                    "baseB",
                    "floorB",
                    "free2",
                    "future",
                    "clear",
                    "distinct",
                ]
                print("case", *(round(p[k], 6) for k in keys), round(v["gain"], 6))
    if not means:
        print(name, "empty")
        return
    print(
        name,
        len(cases),
        "dates",
        len(days),
        "informative",
        sum(v > 0 for v in changed.values()),
        {k: round(mean(d[k] for d in means), 7) for k in means[0] if k != "rotate"},
    )
    if verbose:
        print(
            "rotate common",
            sum(len(g) for g in days.values() if len(g) > 1),
            [mean(d[k] for d in rotated) for k in ("gain", "rotate")] if rotated else [],
        )
        print(
            "omit", [round(mean(v["gain"] for v in means if v is not d), 7) for d in means if len(means) > 1]
        )
        print(
            "wins losses ties",
            Counter((p["y"] if p["slow"] and p["base"] != p["floor"] else "-") for p in cases),
        )
        for slow in (False, True):
            g = [p for p in cases if p["slow"] == slow]
            print(
                "signal",
                slow,
                len(g),
                "A/B done",
                sum(p["A"] == 0 for p in g),
                sum(p["B"] <= 0 for p in g),
                "B2",
                sum(p["k"] == 2 for p in g),
                "B first",
                sum(p["y"] for p in g),
                "two-click mass",
                mean(p["free2"] for p in g) if g else None,
            )


if __name__ == "__main__":
    groups = load(Path(sys.argv[1]))
    for tags in (EARLY, LATER):
        sample = run(groups, tags)
        print(
            "case fields: Aline Bline k slow meanAleft meanBleft endA_ms endB_ms Bfirst Bby200",
            "base ifEdited ifFree baseB ifEditedB ifFreeTwo future clear distinct gain",
        )
        summarize(sample, "primary", True)
        for key in ("future", "clear", "distinct"):
            summarize([p for p in sample if p[key]], key)
        summarize(run(groups, tags, omit="sw061b"), "without 061b")
        for shift in (-2, 2):
            moved = run(groups, tags, shift)
            summarize(moved, f"shift {shift}")
            print("changed membership", sorted({p["a"] for p in moved} ^ {p["a"] for p in sample}))
