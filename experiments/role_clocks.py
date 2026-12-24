"""Role changes at observed starts. See role-clocks-plan.md. Standard library only."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import exp, log, log1p, sqrt
from pathlib import Path
from random import Random
from statistics import mean

HERE = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"
RAW = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CONTEXT = "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda"
DATES = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
REFERENCE = "c353bc75f09ca688cf8ad9e734d25ab4993f0f0e62268f78d5649d46d617fa48"


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


@dataclass(frozen=True)
class Mark:
    row: int
    start: float
    duration: float
    count: int
    last: float
    role: int

    @property
    def end(self):
        return self.start + self.duration


def segments(source, context, audit):
    groups = defaultdict(list)
    for i, (r, c) in enumerate(zip(source, context, strict=True), 2):
        if int(c["row"]) != i or r["Tag"] != c["tag"]:
            raise ValueError(f"Context mismatch on row {i}")
        groups[r["Tag"], r["REC"]].append((float(r["TsTo"]), i, r, c))
    audit["recordings"] = len(groups)
    for (tag, _), group in groups.items():
        times = Counter(t for t, *_ in group)
        clean = []
        for t, i, r, c in sorted(group):
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]
            reason = None
            if times[t] != 1:
                reason = "ties"
            elif r["Focal"] not in ("0.0", "1.0"):
                reason = "role"
            elif c["motion"] != "ok":
                reason = "motion"
            elif c["dual_credit"] != "0":
                reason = "credit"
            elif not 2 <= n <= 41 or min(gaps) <= 0:
                reason = "intervals"
            elif abs(sum(gaps) - float(r["Duration"])) > .0001:
                reason = "duration"
            if clean and (reason or t - clean[-1].start > 10):
                yield tag, clean
                clean = []
            if reason:
                audit[reason] += 1
                continue
            if (r["Whale"] == "1") != (r["Focal"] == "1.0"):
                raise ValueError(f"Role disagreement on row {i}")
            clean.append(Mark(i, t, sum(gaps), n, gaps[-1], int(r["Whale"])))
            audit["kept"] += 1
        if clean:
            yield tag, clean


@dataclass(frozen=True)
class Start:
    day: str
    tag: str
    segment: int
    row: int
    y: int
    base: tuple
    gaps: tuple
    u: float
    v: float | None
    third: bool
    previous_role: int


def at_start(history, t):
    """No target role, duration or later marks enter the predictors."""
    a, b, c = history[-3:]
    if a.end > b.start or b.end > c.start or c.end > t:
        return None
    repeat = b.role == c.role
    base = (c.role == 1, c.count, log(c.duration), len({a.role, b.role, c.role}),
            repeat, repeat and a.role == b.role)
    u = t - c.end
    gaps = (log1p(u), log1p(c.start - b.end), log(c.last))
    last = {mark.role: mark for mark in history}
    if len(last) != 2:
        return base, gaps, u, None, "one" if len(last) == 1 else "many"
    if any(m.end > t for m in history):
        return base, gaps, u, None, "running"
    other, = (m for role, m in last.items() if role != c.role)
    return base, gaps, u, t - other.end, "two"


def events(path):
    raw = read(path, RAW)
    ctx = read(HERE / "retag_context.csv", CONTEXT)
    days = {r["tag"]: r["date"] for r in read(HERE / "deployments.csv", DATES)}
    counts = Counter(r["Tag"] for r in raw)
    largest = {min((t for t in days if days[t] == day), key=lambda t: (-counts[t], t))
               for day in set(days.values())}
    audit = Counter(raw=len(raw), tags=len(days))
    rows = []
    for tag, seg in segments(raw, ctx, audit):
        audit["segments"] += 1
        audit["short_history"] += min(3, len(seg))
        for i in range(3, len(seg)):
            x = seg[i]
            sample = at_start(seg[:i], x.start)
            if sample is None:
                audit["overlap"] += 1
                continue
            base, gaps, u, v, group = sample
            audit[group] += 1
            third = group == "two" and all(x.role != p.role for p in seg[:i])
            rows.append(Start(days[tag], tag, seg[0].row, x.row,
                              int(x.role != seg[i-1].role), base, gaps, u, v, third, seg[i-1].role))
    print("screen", dict(sorted(audit.items())))
    return rows, largest


def rotate(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.segment, r.base[4]].append(r)
    shifted = {}
    for group in groups.values():
        for i, r in enumerate(group):
            shifted[r.row] = group[i-1].v
    print("rotation", len(groups), "groups,", sum(len(g) == 1 for g in groups.values()),
          "singletons,", sum(shifted[r.row] != r.v for r in rows), "changed values")
    return shifted


def design(r, model, rotated):
    if model == "history":
        return r.base
    if model == "pause":
        return r.base + r.gaps[:1]
    cols = r.base + r.gaps
    if model[0] in "UVR":
        cols += (exp(-r.u),)
    if model[0] in "VR":
        v = rotated[r.row] if model[0] == "R" else r.v
        cols += (log1p(v), exp(-v))
    if model.endswith("+I"):
        cols += tuple(g * r.base[4] for g in r.gaps)
    return cols


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def solve(a, b):
    # Positive definite ridge system. Forward elimination and back substitution.
    n = len(b)
    for k in range(n):
        for i in range(k+1, n):
            f = a[i][k] / a[k][k]
            for j in range(k+1, n):
                a[i][j] -= f * a[k][j]
            b[i] -= f * b[k]
    for k in reversed(range(n)):
        b[k] = (b[k] - dot(a[k][k+1:], b[k+1:])) / a[k][k]
    return b


def predict(rows, model, rotated):
    features = [design(r, model, rotated) for r in rows]
    days = Counter(r.day for r in rows)
    out = {}
    for day in sorted(days):
        train = [(r, x) for r, x in zip(rows, features) if r.day != day]
        weights = [1 / ((len(days)-1)*days[r.day]) for r, _ in train]
        y = [r.y for r, _ in train]
        intercept = dot(weights, y)
        columns = list(zip(*(x for _, x in train)))
        mu = [dot(weights, col) for col in columns]
        center = [[v-m for v in col] for col, m in zip(columns, mu)]
        sd = [sqrt(dot(weights, [v*v for v in col])) for col in center]
        scale = [s if s > 1e-10 else 1 for s in sd]
        z = [[v/s for v in col] for col, s in zip(center, scale)]
        wz = [[w*v for w, v in zip(weights, col)] for col in z]
        matrix = [[dot(a, b) + .05*(i == j) for j, b in enumerate(z)]
                  for i, a in enumerate(wz)]
        rhs = [dot(a, [v-intercept for v in y]) for a in wz]
        beta = solve(matrix, rhs)
        for r, x in zip(rows, features):
            if r.day == day:
                test = [(v-m)/s for v, m, s in zip(x, mu, scale)]
                out[r.row] = min(1., max(0., intercept + dot(test, beta)))
    return out


def compare(rows, left, right, scores, daily=False):
    bydate = defaultdict(list)
    for r in rows:
        bydate[r.day].append(r)
    losses = []
    for day, group in sorted(bydate.items()):
        a, b = [mean((r.y-scores[k][r.row])**2 for r in group) for k in (left, right)]
        losses.append((a, b, a-b))
        if daily:
            print(day, len(group), sum(r.y for r in group), sum(r.third for r in group),
                  f"{a:.7f} {b:.7f} {a-b:+.7f}")
    before, after, gains = zip(*losses)
    n = len(gains)
    wins = sum(d > 0 for d in gains)
    dropped = [(sum(gains)-d)/(n-1) for d in gains]
    ok = mean(gains) > 0 and wins > n/2 and min(dropped) > 0
    print(f"{left:4} -> {right:4} {mean(before):.7f} {mean(after):.7f} "
          f"{mean(gains):+.7f} {wins}/{n} [{min(dropped):+.7f},{max(dropped):+.7f}]",
          "consistent" if ok else "miss")
    return gains


def verify_parent(path, rows, scores):
    tests = {"now-base": ("history", "pause"), "add-base": ("history", "A"),
             "full-add": ("A", "A+I")}
    checks = set()
    for ref in read(path, REFERENCE):
        key = ref["test"]
        if ref["scope"] != "all" or key not in tests:
            continue
        subset = [r for r in rows if r.day == ref["date"]]
        if len(subset) != int(ref["n"]):
            raise ValueError("Parent count mismatch")
        for model, column in zip(tests[key], ("baseline", "expanded")):
            loss = mean((r.y-scores[model][r.row])**2 for r in subset)
            if abs(loss-float(ref[column])) > 1e-9:
                raise ValueError(f"Parent loss mismatch: {ref['date']} {model}")
        checks.add((key, ref["date"]))
    if len(checks) != 42:
        raise ValueError("Incomplete parent comparison")
    print("reference 42/42 parent date contrasts within 1e-9")


def panel(name, rows, reference=None):
    counts = Counter(r.day for r in rows)
    print(name, "starts", len(rows), "dates", len(counts), "switches", sum(r.y for r in rows),
          "tags", len({r.tag for r in rows}), "segments", len({r.segment for r in rows}),
          "same", sum(r.base[4] for r in rows), "third", sum(r.third for r in rows))
    if name == "two":
        print("descriptive only: switches / starts by prior B,C labels")
        for day in ["pooled"] + sorted(counts):
            groups = [[r for r in rows if r.base[4] == repeat and day in ("pooled", r.day)]
                      for repeat in (True, False)]
            print(day, *(f"{sum(r.y for r in g)}/{len(g)}" for g in groups))
    if len(counts) < 6 or len({r.y for r in rows}) < 2:
        print("abstain")
        return
    contrasts = [("A", "A+I"), ("A", "U"), ("U", "U+I")]
    if name == "parent":
        contrasts = [("history", "pause")] + contrasts
    elif name == "two":
        contrasts.extend([("U", "V"), ("R", "V"), ("V", "V+I")])
    else:
        contrasts = [("V", "V+I")]
    rotated = rotate(rows) if name == "two" else {}
    scores = {m: predict(rows, m, rotated) for m in sorted({m for ab in contrasts for m in ab})}
    if reference:
        verify_parent(reference, rows, scores)
    for a, b in contrasts:
        primary = name == "two" and a == "V"
        if primary:
            print("date n switched third V V+I gain")
        gains = compare(rows, a, b, scores, primary)
        if primary:
            rng = Random(1246)
            boot = sorted(mean(rng.choices(gains, k=len(gains))) for _ in range(10000))
            print(f"date bootstrap [{boot[249]:+.7f},{boot[9749]:+.7f}]")
            misses = sorted(rows, key=lambda r: -abs(r.y-scores[b][r.row]))
            print("largest errors: date, source row, y, V, V+I")
            for r in misses[:5]:
                print(r.day, r.row, r.y, f"{scores[a][r.row]:.6f} {scores[b][r.row]:.6f}")


def past_control(rows):
    """Replace only the other role's pause. Never wrap to later starts."""
    latest, past = {}, {}
    eligible = []
    for r in rows:  # chronological within each clean segment
        key = (r.segment, r.base[4])
        if key in latest:
            past[r.row] = latest[key]
            eligible.append(r)
        latest[key] = r.v
    days = {r.day for r in eligible}
    print("post hoc past-only starts", len(eligible), "switches", sum(r.y for r in eligible),
          "excluded first", len(latest), "dates", len(days))
    if len(days) < 6 or len({r.y for r in eligible}) < 2:
        print("abstain")
        return
    # Descriptive decomposition. Keep original held-out predictions
    # and date weights to distinguish selection from refitting.
    original = {m: predict(rows, m, {}) for m in ("V", "V+I")}
    counts = Counter(r.day for r in rows)
    for first in (True, False):
        group = [r for r in rows if (r.row not in past) == first]
        def gain(r):
            return ((r.y-original["V"][r.row])**2 - (r.y-original["V+I"][r.row])**2)
        share = sum(gain(r) / counts[r.day] for r in group) / len(counts)
        print("first" if first else "later", "contribution", f"{share:+.9f}")
    fits = {m: predict(eligible, m, {}) for m in ("U", "V", "V+I")}
    fits["lag"] = predict(eligible, "R", past)
    for left, right in [("U", "V"), ("lag", "V"), ("V", "V+I")]:
        compare(eligible, left, right, fits)


def by_context(rows):
    """Retrospective check on the pooled raw frequencies, not a forecast."""
    cells = defaultdict(lambda: [[], []])
    for r in rows:
        key = (r.day, r.segment, r.previous_role)
        cells[key][r.base[4]].append(r.y)
    daily = defaultdict(list)
    pooled = defaultdict(lambda: [[], []])

    def difference(mixed, same):
        return Fraction(sum(mixed), len(mixed)) - Fraction(sum(same), len(same))

    for (day, _, _), (mixed, same) in cells.items():
        if mixed and same:
            daily[day].append(difference(mixed, same))
            pooled[day][0].extend(mixed)
            pooled[day][1].extend(same)
    print("post hoc: within segment and last role, mixed minus same")
    for day, diffs in sorted(daily.items()):
        print(day, len(diffs), f"{float(mean(diffs)):+.6f}")
    if daily:
        gains = [mean(values) for values in daily.values()]
        total = sum(len(m)+len(s) for m, s in pooled.values())
        print(total, "starts", sum(map(len, daily.values())), "of", len(cells), "cells",
              f"{sum(x>0 for x in gains)}/{len(gains)} positive, {gains.count(0)} tied,",
              f"mean {float(mean(gains)):+.6f}")
        print("same rows, equal dates without cell weighting",
              f"{float(mean(difference(*v) for v in pooled.values())):+.6f}")
        deleted = [(sum(gains)-x)/(len(gains)-1) for x in gains]
        print(f"delete one date [{float(min(deleted)):+.6f},{float(max(deleted)):+.6f}]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--parent-dates", type=Path, help="optional pinned #1246 date CSV")
    parser.add_argument("--parent-only", action="store_true")
    args = parser.parse_args()
    rows, tags = events(args.table)
    if len(rows) != 970 or sum(r.y for r in rows) != 401:
        raise ValueError("Parent sample did not reproduce")
    panel("parent", rows, args.parent_dates)
    if args.parent_only:
        return
    two = [r for r in rows if r.v is not None]
    panel("two", two)
    panel("one-tag", [r for r in two if r.tag in tags])
    if two:
        largest = Counter(r.day for r in two).most_common(1)[0][0]
        panel("omit-" + largest, [r for r in two if r.day != largest])
        by_context(two)
        past_control(two)


if __name__ == "__main__":
    main()
