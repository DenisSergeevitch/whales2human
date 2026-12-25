"""Which recent role starts next? See trio-replies-plan.md for limits and decisions."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from math import dist, log
from pathlib import Path
from statistics import median

import numpy as np
from scipy.special import expit

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
LATE = dict.fromkeys("091b 097a 100b 115b 133b 134a".split())
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEC = 10**9
MS = SEC // 1000


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(enumerate(csv.DictReader(file), 2))


def ns(field):
    value = Decimal(field) * SEC
    return int(value) if int(value) == value else value


def intervals(r):
    return tuple(ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))


def clocks(data):
    """Check all development deployments shared by S19A and the S06 inventory."""
    names = [name for _, name in map(str.split, Path(__file__).with_name(
        "inputs.sha256").read_text().splitlines()) if name.startswith("S06/")]
    tags = defaultdict(list)
    for name in sorted(names):
        tag = name.split("_")[-1][:4]
        if tag[:3] in {v[:3] for v in DEV} and any(r["Tag"] == "sw"+tag for _, r in data):
            tags[tag[:3]].append(tag)
    matches = defaultdict(list)
    for _, r in data:
        if 3 <= int(r["nClicks"]) <= 41 and len(tags.get(r["Tag"][2:5], [])) >= 3:
            matches[r["Tag"][2:]].append((ns(r["TsTo"]), intervals(r)))
    print("S06 development inventory x S19A", {k: v for k, v in tags.items()})
    for day, group in tags.items():
        if len(group) < 3:
            continue
        for x, y in combinations(group, 2):
            offsets = sorted(b-a for a, ix in matches[x] for b, iy in matches[y]
                             if len(ix) == len(iy) and max(abs(i-j) for i, j in zip(ix, iy)) <= 2*MS)
            best = []
            for j, t in enumerate(offsets):
                band = [d for d in offsets[j:] if d-t <= 3*SEC]
                if len(band) > len(best):
                    best = band
            shift = f"{median(best)/SEC:.3f}" if len(best) >= 5 else "unresolved"
            print("clock", x, y, "pairs", len(offsets), "in-band", len(best), "offset", shift)


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    times: tuple

    @property
    def t(self):
        return self.times[0]

    @property
    def gaps(self):
        return tuple(v-u for u, v in zip(self.times, self.times[1:]))

    @property
    def valid(self):
        return len(self.times) >= 5 and all(15*MS <= g <= 600*MS for g in self.gaps[:4])

    @property
    def span(self):
        return (self.times[4]-self.t)/SEC

    @property
    def shape(self):
        return tuple((v-self.t)/(self.times[4]-self.t) for v in self.times[1:4])


@dataclass
class Trial:
    a: Call
    b: Call
    c: Call
    base: tuple
    # Retrospective fields only
    outcome: str = ""
    marked: str = ""
    target: Call | None = None

    @property
    def tag(self):
        return self.a.rec[2:6]

    def similarity(self, shape):
        return dist(shape, self.c.shape) - dist(shape, self.b.shape)


def features(a, b, c, history):
    def one(candidate):
        prior = [p for p in history if p.role == candidate.role]
        last = prior[-1].t
        interval = (last-prior[-2].t)/SEC if len(prior) > 1 else 60.
        return (log((a.times[4]-last)/SEC), log(len(prior)), log(interval),
                log((a.times[4]-candidate.t)/SEC), log(candidate.span),
                abs(log(candidate.span/a.span)), int(candidate == b),
                int(candidate.role == 1), int(candidate.role == 2))
    return tuple(x-y for x, y in zip(one(b), one(c)))


def contested(x, times, marks, deadline):
    return any(abs(t-u) <= 2*MS and u <= deadline and row != x.line
               for t in times for u, row in marks)


def forecast(a, calls, marks):
    """Only starts and marks visible at the fifth click may enter this decision."""
    d = a.times[4]
    if contested(a, a.times[:5], marks, d):
        return "clash"
    if any(x != a and a.t <= x.t <= d for x in calls):
        return "interrupted"
    if any(d-600*MS <= u <= d and row != a.line for u, row in marks):
        return "recent-click"
    history = [x for x in calls if a.t-60*SEC <= x.t < a.t]
    refs = {}
    for x in history:
        if x.role != a.role and x.valid and x.times[4] < a.t:
            refs[x.role] = x
    if len(refs) < 2:
        return "short-history"
    b, c = sorted(refs.values(), key=lambda x: -x.t)[:2]
    starts = Counter(x.t for x in history)
    if any(starts[p.t] > 1 or contested(p, p.times[:5], marks, d) for p in (b, c)):
        return "template-clash"
    if any(max(abs(i-j) for i, j in zip(x.gaps[:4], y.gaps[:4])) <= 2*MS
           for x, y in combinations((a, b, c), 2)):
        return "copy"
    return Trial(a, b, c, features(a, b, c, history))


def outcome(case, calls, marks):
    a, b, c = case.a, case.b, case.c
    d = a.times[4]
    future = [x for x in calls if d < x.t <= d+3*SEC]
    seen = {x.role for x in future if x.t-d >= 300*MS}
    case.marked = ("B" if b.role in seen else "") + ("C" if c.role in seen else "") or "unknown"
    case.target = y = future[0] if future else None
    if any(x.role != a.role and x.t <= d < x.times[-1] for x in calls):
        return "crossing"
    if not y:
        return "unmarked"
    if y.t-d < 300*MS:
        return "early"
    if contested(y, (y.t,), marks, d+3*SEC):
        return "target-clash"
    return {b.role: "B", c.role: "C", a.role: "A"}.get(y.role, "outside")


def collect(data, tags, name, reverse=False):
    recs, counts, issued, pools = defaultdict(list), Counter(), [], defaultdict(list)
    for line, r in data:
        rec, tag = r["REC"], r["REC"][2:6]
        if tag not in tags:
            continue
        counts["rows"] += 1
        times = tuple(accumulate(intervals(r), initial=ns(r["TsTo"])))
        assert all(t < u for t, u in zip(times, times[1:])) and int(r["Whale"]) > 0
        if tags[tag] and times[-1] >= (tags[tag]-30)*SEC:
            counts["release"] += 1
            continue
        if reverse:
            times = tuple(-v for v in reversed(times))
        recs[rec].append(Call(line, rec, int(r["Whale"]), times))
        counts["clicks"] += len(times)
    pending = []
    for rec, calls in sorted(recs.items()):
        calls.sort(key=lambda c: (c.t, c.line))
        marks = [(t, x.line) for x in calls for t in x.times]
        for a in calls:
            if not a.valid:
                counts["opening"] += 1
                continue
            pools[rec, a.role].append(a)
            decision = forecast(a, calls, marks)
            if isinstance(decision, str):
                counts[decision] += 1
            else:
                pending.append((decision, calls, marks))
    previous = defaultdict(lambda: -10**20)
    for case, calls, marks in sorted(pending, key=lambda x: (x[0].a.times[4], x[0].a.line)):
        d = case.a.times[4]
        if d-previous[case.tag] <= 3*SEC:
            counts["overlap"] += 1
            continue
        previous[case.tag] = d
        case.outcome = outcome(case, calls, marks)
        issued.append(case)
    cases = [v for v in issued if v.outcome in ("B", "C")]
    print(name, "REC", len(recs), "screens", dict(counts))
    print(name, "issued", len(issued), "marked", dict(Counter(v.marked for v in issued)),
          "next", dict(Counter(v.outcome for v in issued)))
    print(name, "scored", len(cases), "REC", len({v.a.rec for v in cases}),
          "dates", len({v.tag for v in cases}))
    for tag in tags:
        one = [v for v in cases if v.tag == tag]
        print(name, tag, "issued", sum(x.tag == tag for x in issued), "scored", len(one),
              "REC", len({x.a.rec for x in one}))
    return issued, cases, pools


def pulse_audit(data, cases):
    index = defaultdict(list)
    for _, row in data:
        index[row["REC"], ns(row["TsTo"])].append(row)

    def test(case):
        samples = []
        for x in (case.a, case.b, case.c, case.target):
            hits = index[x.rec, x.t]
            if len(hits) != 1:
                return "missing-or-multiple"
            r = hits[0]
            if int(r["nClicks"]) != len(x.times) or len(x.times) > 41 or intervals(r) != x.gaps:
                return "intervals"
            ipi = [Decimal(r[f"IPI{k}"] or "0") for k in range(1, 41)]
            good = [i for i in ipi if i.is_finite() and i > 0 and i != 65535]
            if len(good) < 3:
                return "few-pulses"
            samples.append(median(good))
        sep, near = Decimal("0.10"), Decimal("0.05")
        if min(abs(i-j) for i, j in combinations(samples[:3], 2)) <= sep:
            return "unseparated"
        for k, label in enumerate("ABC"):
            if abs(samples[k]-samples[3]) <= near and all(
                abs(samples[m]-samples[3]) > sep for m in range(3) if m != k
            ):
                if k == 0:
                    return "like-A"
                return "supports" if label == case.outcome else "opposite"
        return "ambiguous"
    result = {v.a.line: test(v) for v in cases}
    print("pulse check", dict(Counter(result.values())))
    return result


def predict(x, y, test):
    rms = np.sqrt(np.mean(x*x, axis=0))
    rms[rms == 0] = 1.
    z = x/rms
    w = np.zeros(x.shape[1])
    for step in range(60):
        prob = expit(z @ w)
        gradient = z.T @ (prob-y) + 4*w
        if np.max(abs(gradient)) < 1.e-10:
            break
        hessian = (z.T * (prob*(1-prob))) @ z + 4*np.eye(len(w))
        w -= np.linalg.solve(hessian, gradient)
    else:
        raise ArithmeticError("Optimizer did not converge")
    return (test/rms) @ w, w[-1]


def design(cases):
    x = np.array([(*v.base, v.similarity(v.a.shape)) for v in cases], dtype=float)
    y = np.array([v.outcome == "B" for v in cases], dtype=float)
    return x, y, np.array([v.tag for v in cases])


def cross(x, y, groups):
    predict_b = np.zeros(len(x))
    coef = {}
    for g in np.unique(groups):
        test = groups == g
        predict_b[test], coef[str(g)] = predict(x[~test], y[~test], x[test])
    return predict_b, coef


def losses(y, preds, groups):
    raw = np.logaddexp(0., (1.-2*y[:, None])*preds)/log(2)
    result = np.array([raw[groups == g].mean(axis=0) for g in np.unique(groups)])
    return result


def report(name, cases, dev=None, pools=None):
    if not cases or (dev is None and len({c.tag for c in cases}) < 2):
        print(name, "cannot cross-validate")
        return {}
    x, y, groups = design(cases)
    if dev is None:
        baseline, _ = cross(x[:, :-1], y, groups)
        augmented, coefs = cross(x, y, groups)
    else:
        train, labels, _ = design(dev)
        baseline, _ = predict(train[:, :-1], labels, x[:, :-1])
        augmented, coef = predict(train, labels, x)
        coefs = {str(g): coef for g in np.unique(groups)}
    preds = np.column_stack((baseline, augmented))
    score = losses(y, preds, groups)
    hit = (preds >= 0) == y[:, None]
    gain = (score[:, 0]-score[:, 1]).mean()
    similar = x[:, -1] >= 0
    print(name, "tag n B shape base augmented base_bits aug_bits gain_bits shape_coef")
    for g, (b, a) in zip(np.unique(groups), score):
        mask = groups == g
        print(name, g, mask.sum(), int(y[mask].sum()), (similar[mask] == y[mask]).sum(),
              *hit[mask].sum(axis=0), f"{b:.6f} {a:.6f} {b-a:+.6f} {coefs[g]:+.6f}")
    print(name, "hits/total", len(cases), "B", int(y.sum()), "shape", (similar == y).sum(),
          "ties", (x[:, -1] == 0).sum(), "models", *hit.sum(axis=0),
          "fix", (~hit[:, 0] & hit[:, 1]).sum(), "break", (hit[:, 0] & ~hit[:, 1]).sum())
    print(name, "disagree", (~similar).sum(), "shape right", (y[~similar] == 0).sum())
    print(name, "mean bits", *[f"{v:.6f}" for v in score.mean(axis=0)], f"gain {gain:+.6f}")
    if pools is not None:
        if len(score) > 2:
            for g in np.unique(groups):
                m = groups != g
                bs = cross(x[m, :-1], y[m], groups[m])[0]
                aug = cross(x[m], y[m], groups[m])[0]
                sm = losses(y[m], np.column_stack((bs, aug)), groups[m])
                print("remove", g, "n", m.sum(), "refit gain", f"{(sm[:,0]-sm[:,1]).mean():+.6f}")
        rotations(cases, pools, x, y, groups, baseline, gain)
    return {v.a.line: expit(row) for v, row in zip(cases, preds)}


def rotations(cases, pools, x, y, groups, baseline, observed):
    subgroups = defaultdict(list)
    for i, v in enumerate(cases):
        key = v.a.rec, v.a.role
        subgroups[key].append((i, pools[key].index(v.a)))
    moves = []
    for key, items in sorted(subgroups.items()):
        group = pools[key]
        if len(group) < 2:
            continue
        ix = [i for i, _ in items]
        values = [[cases[i].similarity(group[(j+k) % len(group)].shape) for i, j in items]
                  for k in range(1, len(group))]
        moves.append((ix, np.asarray(values)))
    rng = np.random.default_rng(486)
    null = []
    z = x.copy()
    for _ in range(999):
        for ix, values in moves:
            z[ix, -1] = values[rng.integers(len(values))]
        pred, _ = cross(z, y, groups)
        score = losses(y, np.column_stack((baseline, pred)), groups)
        null.append((score[:, 0]-score[:, 1]).mean())
    print("rotation movable", sum(len(ix) for ix, _ in moves), "of", len(cases),
          "at-least", sum(g >= observed for g in null), "of", len(null),
          "q05/50/95", np.round(np.quantile(null, [.05, .50, .95]), 6))


def details(issued, predicted, audit, name):
    for v in issued:
        a, b, c, y = v.a, v.b, v.c, v.target
        probs = predicted.get(a.line, (float("nan"),)*2)
        print("decision", name, a.rec, a.line, b.line, c.line, y.line if y else "-",
              v.marked, v.outcome, f"{v.similarity(a.shape):+.8f}",
              *[f"{p:.10f}" for p in probs], audit.get(a.line, "-"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.data/"S01/sperm-whale-dialogues.csv", S01)
    retag = read(args.data/"S19A/retagged.csv", S19A)
    clocks(retag)
    print("S01 rows", len(data))
    issued, cases, pools = collect(data, DEV, "dev")
    pred = report("dev", cases, pools=pools)
    audit = pulse_audit(retag, cases)
    inverted, rev, _ = collect(data, DEV, "reverse", reverse=True)
    rp = report("reverse", rev)
    later, test, _ = collect(data, LATE, "spent")
    lp = report("spent", test, dev=cases)
    confirm = pulse_audit(retag, test)
    if args.details:
        print("columns panel REC A B C next marks outcome similarity_delta Pbase_B Paug_B IPI")
        details(issued, pred, audit, "dev")
        details(inverted, rp, {}, "reverse")
        details(later, lp, confirm, "spent")


if __name__ == "__main__":
    main()
