"""Local role prevalence versus recency. All times are decimal milliseconds."""

import csv
import hashlib
import itertools
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from statistics import mean

TAGS = ["sw106a", "sw114a", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S19A revision")
    groups, broken = defaultdict(list), set()
    lengths = Counter()
    with path.open() as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"].lower()
            if tag not in TAGS:
                continue
            lengths[int(r["nClicks"])] += 1
            marks = [1000 * Decimal(r["TsTo"])]
            for j in range(1, int(r["nClicks"])):
                gap = Decimal(r.get(f"ICI{j}") or "0")
                if gap <= 0:
                    broken.add(i)
                    break
                marks.append(marks[-1] + 1000 * gap)
            key = tag, r["REC"], int(r["Bout"])
            groups[key].append(Row(i, int(r["Whale"]), tuple(marks)))
    for rows in groups.values():
        rows.sort(key=lambda r: (r.start, r.line))
    print("listed lengths", sorted(lengths.items()))
    return groups, broken


@dataclass(frozen=True)
class Call:
    b: Row
    x: Row | None
    k: int
    t: Decimal
    usual: int
    latest: int
    absent: bool

    @property
    def wait(self):
        return self.t - self.b.marks[self.k - 1]

    @property
    def gap(self):
        return self.b.marks[self.k - 1] - self.b.marks[self.k - 2]

    @property
    def stop(self):
        return int(
            len(self.b.marks) == self.k or self.b.marks[self.k] - self.b.marks[self.k - 1] > 600
        )

    def close(self, other):
        return (
            abs(self.t - self.b.start - (other.t - other.b.start)) <= 250
            and abs(self.wait - other.wait) <= 100
            and abs(self.gap - other.gap) <= 50
        )


def issue(rows, b, t, x=None):
    if x and b.role == x.role:
        return "same"
    if t <= b.start or any(b != r != x and b.start <= r.start <= t for r in rows):
        return "order"
    p = [m for m in b.marks if m < t]
    if t in b.marks or not 2 <= len(p) <= 4 or not 35 <= t - p[-1] <= 350:
        return "phase"
    if any(not 15 <= v - u <= 600 for u, v in itertools.pairwise(p)):
        return "gap"
    for r in rows:
        if r == b or r.start > t and r != x:
            continue
        marks = r.marks if r != x else (t,) + r.marks[1:]
        tests = p + ([t] if x and r != x else [])
        if any(abs(u - v) <= 2 for u in marks if u <= t for v in tests):
            return "shared"
    past = [r for r in rows if b.start - 30000 <= r.start < b.start and r.role != b.role]
    counts = Counter(r.role for r in past)
    if not past or max(counts.values()) < 2:
        return "history"

    def order(r):
        return r.start, -r.role

    a = max(past, key=lambda r: (counts[r.role], *order(r))).role
    return Call(b, x, len(p), t, a, max(past, key=order).role, bool(x and x.role not in counts))


def matches(rows, calls, c):
    repeat, mock = [], []
    for r in calls:
        if r.x.role == r.usual == c.usual and r.b.role == c.b.role and r.k == c.k:
            repeat.append(r)
    for b in rows:
        if b == c.b or b.role != c.b.role or len(b.marks) < c.k:
            continue
        m = issue(rows, b, b.marks[c.k - 1] + c.wait)
        if isinstance(m, Call) and m.k == c.k and m.usual == c.usual:
            mock.append(m)
    return repeat, mock


def audit(rows, broken, shift, refusals):
    calls = []
    for b, x in itertools.pairwise(rows):
        c = issue(rows, b, x.start + shift, x)
        if isinstance(c, str):
            refusals[c] += 1
        else:
            calls.append(c)
    for c, nxt in zip(calls, calls[1:] + calls[:1]):
        b, x, t = c.b, c.x, c.t
        rec = {
            "b": b.line,
            "x": x.line,
            "k": c.k,
            "a": c.usual,
            "l": c.latest,
            "entrant": x.role,
            "outside": int(x.role != c.usual),
            "switch": int(x.role != c.latest),
            "absent": int(c.absent),
            "y": c.stop,
            "shifted": int(nxt.x.role != c.usual),
            "shared": any(abs(u - v) <= 2 for u in b.marks for v in x.marks),
            "damaged": any(r.line in broken for r in rows),
        }
        if not shift:
            # Remove all later marks and add an outcome exactly at the issue time.
            cut = {
                r.line: replace(r, marks=tuple(u for u in r.marks if u <= t))
                for r in rows
                if r.start <= t
            }
            thin = cut[b.line]
            assert issue(list(cut.values()), thin, t, cut[x.line]) == replace(
                c, b=thin, x=cut[x.line]
            )
            tie = replace(thin, marks=thin.marks + (t,))
            cut[b.line] = tie
            assert issue(list(cut.values()), tie, t, cut[x.line]) == "phase"
            if rec["outside"]:
                for key, pool in zip(("repeat", "mock"), matches(rows, calls, c)):
                    rec[key + "_weak"] = sorted(q.b.line for q in pool)
                    rec[key] = sorted((q.b.line, q.stop) for q in pool if c.close(q))
        yield rec


def summarize(records, broken):
    scores = defaultdict(list)
    for tag in TAGS:
        group = [r for r in records if r["tag"] == tag]
        diff = [r for r in group if r["outside"] != r["switch"]]
        outs = [r for r in group if r["outside"]]

        def hits(key, pool):
            return sum(r[key] == r["y"] for r in pool)

        def rate(pool):
            return sum(r["y"] for r in pool), len(pool)

        print(
            tag,
            "issues",
            len(group),
            "C",
            rate(outs),
            "A",
            rate([r for r in group if not r["outside"]]),
            "new",
            rate([r for r in outs if r["absent"]]),
            "hits A/L/shift",
            *(hits(k, group) for k in ("outside", "switch", "shifted")),
            "disagree/won/shared/intact",
            len(diff),
            hits("outside", diff),
            sum(r["shared"] for r in diff),
            sum(not r["damaged"] for r in diff),
        )
        if group:
            scores["vs shift"].append(
                (hits("outside", group) - hits("shifted", group)) / len(group)
            )
        if diff:
            scores["vs L"].append(2 * hits("outside", diff) / len(diff) - 1)
            for name, win in (("low", 0), ("high", 1)):
                scores[name].append(
                    mean(2 * (win if r["y"] else 1 - r["outside"]) - 1 for r in diff)
                )
        if outs and "mock" in outs[0]:
            print("  C supported repeat/mock/both", end=" ")
            for suffix in ("_weak", ""):
                print(
                    [
                        sum(bool(r["repeat" + suffix]) for r in outs),
                        sum(bool(r["mock" + suffix]) for r in outs),
                        sum(bool(r["mock" + suffix] and r["repeat" + suffix]) for r in outs),
                    ],
                    end=" ",
                )
            print()
            for key in ("repeat", "mock"):
                for both in (False, True):
                    sub = [r for r in outs if r[key] and (not both or r["repeat"] and r["mock"])]
                    if sub:
                        scores[key + (" both" if both else "")].append(
                            mean(r["y"] - mean(y for _, y in r[key]) for r in sub)
                        )
    for label, values in scores.items():
        loo = (
            [mean(values[:i] + values[i + 1 :]) for i in range(len(values))]
            if len(values) > 1
            else []
        )
        print(label, values, "mean", mean(values), "deletions", loo)
    focal = {r["b"] for r in records}
    controls = {i for r in records for key in ("mock", "repeat") for i, _ in r.get(key, [])}
    print("incomplete issues/controls", sorted(focal & broken), sorted(controls & broken))


if __name__ == "__main__":
    groups, broken = read(Path(sys.argv[1]))
    rows = [r for block in groups.values() for r in block]
    print(
        "blocks rows marks incomplete",
        len(groups),
        len(rows),
        sum(len(r.marks) for r in rows),
        sorted(broken),
    )
    print(
        "readable third within 600 ms of second",
        sum(len(r.marks) >= 3 and r.marks[2] - r.marks[1] <= 600 for r in rows),
    )
    for shift in (0, -2, 2):
        refused = Counter()
        out = [
            dict(tag=key[0], **record)
            for key, block in groups.items()
            for record in audit(block, broken, shift, refused)
        ]
        print("shift", shift, "issued", len(out), "refusals", refused)
        summarize(out, broken)
        if shift == 0:
            print("continuation hits", sum(1 - r["y"] for r in out))
            print("k, outside, stop", Counter((r["k"], r["outside"], r["y"]) for r in out))
            for key in ("mock", "repeat"):
                pairs = [(r["k"], i, y) for r in out for i, y in r.get(key, [])]
                print(
                    key,
                    "k,stop",
                    Counter((k, y) for k, _, y in pairs),
                    "distinct controls",
                    len({i for _, i, _ in pairs}),
                )
            initial = {r["b"] for r in out}
        else:
            now = {r["b"] for r in out}
            print("lost", sorted(initial - now), "added", sorted(now - initial))
        for record in out:
            print(shift, json.dumps(record, sort_keys=True))
