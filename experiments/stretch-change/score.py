"""T-3760. Conditional duration forecasts from annotated S19A prefixes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, combinations, groupby
from math import ceil, log
from pathlib import Path
from statistics import median, mean

TAGS = ("sw106a sw114b sw119a sw061b sw078a sw085a sw090a "
        "sw091b sw097a sw100b sw103a sw115b sw133a sw134a").split()
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
FAULTS = {52, 129, *range(901, 905), *range(3785, 3789), 3800, 3801}
QUARTER = Decimal(".25")


def rows(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Different release of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    group: tuple
    role: str
    focal: bool
    kind: tuple
    marks: tuple
    valid: bool

    @property
    def t(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]

    def change(self, prior):
        return 1000 * log((self.end - self.t) / (prior.end - prior.t))


def read(i, r):
    n = int(r["nClicks"])
    gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
    marks = tuple(accumulate(gaps, initial=Decimal(r["TsTo"])))
    name = r["guy_coda_type"]
    return Call(i, r["Tag"], (r["Tag"], r["REC"], r["Bout"]), r["Whale"],
                r["Focal"] == "1.0", (name, n), marks,
                bool(name) and 3 <= n <= 41 and min(gaps) >= Decimal(".015"))


def views(calls):
    paired = defaultdict(dict)
    conflicts = set()
    counts, differences = Counter(), []
    for r in rows(Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv", LINKS):
        if r["table"] != "S19A":
            continue
        a, b = calls[int(r["line"])], calls[int(r["other_line"])]
        if a.focal and b.focal:
            conflicts.update((a.line, b.line))
        if r["part"] != "0":
            counts["part"] += 1
            continue
        for u, v in ((a, b), (b, a)):
            if v.tag not in paired[u.line] or v.line < paired[u.line][v.tag].line:
                paired[u.line][v.tag] = v
        if not (a.valid and b.valid):
            counts["invalid"] += 1
        elif a.kind != b.kind:
            counts["mismatch"] += 1
        else:
            counts["match"] += 1
            differences.append(abs(a.change(b)))
    print("S19A links", dict(counts), "conflicting lines", len(conflicts))
    print("View discrepancy median / p95 / max: %.4f %.4f %.4f" %
          (median(differences), sorted(differences)[ceil(.95 * len(differences)) - 1],
           max(differences)))
    return paired, conflicts | FAULTS


def swap(paired, a, b):
    left, right = paired[a.line], paired[b.line]
    tags = left.keys() & right.keys()
    if tags:
        tag = min(tags)
        u, v = left[tag], right[tag]
        if u.valid and v.valid and u.kind == a.kind and v.kind == b.kind:
            return v.change(u)
    return None


def shared(calls):
    return any(abs(x - y) <= Decimal(".001") for a, b in combinations(calls, 2)
               for x in a.marks for y in b.marks)


def sign(x):
    return "+" if x > 0 else "-" if x < 0 else "0"


@dataclass(frozen=True)
class Forecast:
    q: Call
    p: Call
    h: Call
    a: Call
    g: object
    deadline: Decimal

    def predict(self, substitute=None):
        b = self.p.change(self.q)
        x = self.a.change(self.h) if substitute is None else substitute
        z = self.h.change(self.g) if self.g else 0
        return ((x-b)/4, (z-b)/4, 0, -b/2, -b/4, (-b-x)/4)


def forecast(group, i, bad):
    p, a = group[i-1:i+1]
    if p.t == a.t:
        return "tie"
    before = group[:i-1]
    past_b = [r for r in before if r.role == p.role]
    past_a = [r for r in before if r.role == a.role]
    if not past_b or not past_a:
        return "no history"
    q, h = past_b[-1], past_a[-1]
    four = (q, p, h, a)
    if a.t - min(q.t, h.t) > 60 or q.end >= p.t or h.end >= a.t:
        return "history timing"
    if any(not c.valid or c.line in bad for c in four):
        return "invalid history"
    if p.kind != q.kind or a.kind != h.kind:
        return "changed history"
    if shared(four):
        return "shared mark"
    g = past_a[-2] if len(past_a) >= 2 else None
    if g and (not g.valid or g.line in bad or g.kind != h.kind or g.end >= h.t
              or a.t - g.t > 60 or shared(four + (g,))):
        g = None
    deadline = max(p.end, a.end) + QUARTER
    for later in group[i+1:]:
        if later.t > deadline:
            break
        if later.role == p.role:
            return "already returning"
    return Forecast(q, p, h, a, g, deadline)


@dataclass
class Case:
    f: Forecast
    target: Call
    errors: tuple
    alternate: object
    stable: bool
    y_swap: object
    isolated: bool


def score(group, i, f, paired, bad):
    r = next((c for c in group[i+1:] if c.role == f.p.role), None)
    if not r or r.t > f.deadline + 10:
        return "no return"
    if not r.valid or r.line in bad:
        return "invalid return"
    if r.kind != f.p.kind:
        return "changed return"
    y = r.change(f.p)
    errors = tuple(abs(y - pred) for pred in f.predict())
    x2 = swap(paired, f.h, f.a)
    alt = abs(y - f.predict(x2)[0]) if x2 is not None else None
    stable = x2 is not None and sign(x2) == sign(f.a.change(f.h))
    used = [f.q, f.p, f.h, f.a, r] + ([f.g] if f.g else [])
    isolated = all(min(a.end, b.end) < max(a.t, b.t) for a, b in combinations(used, 2))
    return Case(f, r, errors, alt, stable, swap(paired, f.p, r), isolated)


def report(label, cases):
    days = [[c for c in cases if c.f.a.tag == t] for t in TAGS]
    days = [d for d in days if d]
    if not days:
        print(label, "0")
        return
    scores = [mean(mean(c.errors[i] for c in day) for day in days) for i in range(6)]
    print(label, len(cases), len(days), *(f"{v:.4f}" for v in scores),
          f"{scores[1]-scores[0]:+.4f}")
    return scores[1]-scores[0]


def diagnostics(cases, paired):
    print("After scoring: groups / unique rows / clicks")
    used = {u for c in cases for u in (c.f.g, c.f.h, c.f.a, c.f.q, c.f.p, c.target) if u}
    print(len({c.group for c in used}), len(used), sum(len(c.marks) for c in used))
    with_g = {c.f.a.tag for c in cases if c.f.g}
    without_g = {c.f.a.tag for c in cases if not c.f.g}
    common = with_g & without_g
    print("common dates", sorted(common))
    report("G present", [c for c in cases if c.f.a.tag in common and c.f.g])
    report("G missing", [c for c in cases if c.f.a.tag in common and not c.f.g])
    for label, pairs in (("x", [(c.f.h, c.f.a) for c in cases]),
                         ("y", [(c.f.p, c.target) for c in cases])):
        support = Counter()
        for u, v in pairs:
            changed = swap(paired, u, v)
            if changed is None:
                continue
            support[u.tag] += 1
            if sign(changed) != sign(v.change(u)):
                print(label, "switch", u.line, v.line, "%.4f %.4f" % (v.change(u), changed))
        print(label, dict(support))
    c = max(cases, key=lambda row: row.errors[0] - row.errors[2])
    f = c.f
    print("worst vs repeat Q P G H A return", f.q.line, f.p.line, f.g.line if f.g else "-",
          f.h.line, f.a.line, c.target.line)
    print("x y fresh old", "%.4f %.4f %.4f %.4f" %
          (f.a.change(f.h), c.target.change(f.p), *f.predict()[:2]))


def run(path):
    calls = {i: read(i, r) for i, r in enumerate(rows(path, SOURCE), 2)}
    paired, bad = views(calls)
    chosen = [r for r in calls.values() if r.tag in TAGS]
    chosen.sort(key=lambda c: (c.group, c.t, c.line))
    print("rows, selected", len(calls), len(chosen))
    stops, later, cases = Counter(), defaultdict(Counter), []
    for _, it in groupby(chosen, key=lambda c: c.group):
        group = list(it)
        stops["groups"] += 1
        for i in range(1, len(group)):
            if group[i].role == group[i-1].role:
                stops["same role"] += 1
                continue
            f = forecast(group, i, bad)
            if isinstance(f, str):
                stops[f] += 1
                continue
            prefix = [c for c in group if c.t <= f.deadline]
            assert forecast(prefix, i, bad) == f
            insert = replace(f.p, marks=(f.deadline,))
            assert forecast(prefix + [insert], i, bad) == "already returning"
            outcome = score(group, i, f, paired, bad)
            bucket = later[sign(f.a.change(f.h))]
            if isinstance(outcome, str):
                bucket[outcome] += 1
            else:
                cases.append(outcome)
                bucket["scored"] += 1
    print("screen", dict(stops))
    for s, counts in later.items():
        print(s, sum(counts.values()), dict(counts))
    print("tag/subset n days fresh old repeat regression B reversed gain")
    gains = []
    for t in TAGS:
        gain = report(t, [c for c in cases if c.f.a.tag == t])
        if gain is not None:
            gains.append(gain)
    report("all", cases)
    if len(gains) > 1:
        loo = [(sum(gains)-v)/(len(gains)-1) for v in gains]
        print("omit one: %+.4f to %+.4f" % (min(loo), max(loo)))
    report("development", [c for c in cases if c.f.a.tag in TAGS[:7]])
    report("no061", [c for c in cases if c.f.a.tag != "sw061b"])
    report("same across", [c for c in cases if c.f.a.kind == c.f.p.kind])
    report("G", [c for c in cases if c.f.g])
    report("focal P", [c for c in cases if c.f.p.focal])
    report("no overlap", [c for c in cases if c.isolated])
    report("extra delay", [c for c in cases if c.target.t > c.f.deadline + QUARTER])
    both = [c for c in cases if c.alternate is not None]
    report("x paired", both)
    report("x swapped", [replace(c, errors=(c.alternate,) + c.errors[1:]) for c in both])
    report("x stable", [c for c in both if c.stable])
    ys = [c for c in cases if c.y_swap is not None]
    print("y paired / sign changed", len(ys),
          sum(sign(c.y_swap) != sign(c.target.change(c.f.p)) for c in ys))
    print("fresh win/tie/loss", dict(Counter(sign(c.errors[1]-c.errors[0]) for c in cases)))
    print("losses Q P G H A return fresh old")
    for c in cases:
        f = c.f
        if c.errors[0] > c.errors[1]:
            print(f.q.line, f.p.line, f.g.line if f.g else "-", f.h.line, f.a.line,
                  c.target.line, "%.4f %.4f" % c.errors[:2])
    diagnostics(cases, paired)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
