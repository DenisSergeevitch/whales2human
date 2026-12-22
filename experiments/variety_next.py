"""T-546. Does one local voice's type variety forecast a switch by the wearer?"""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import accumulate, combinations
from pathlib import Path
from random import Random
from statistics import fmean

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

DEV = "106a 114b 119b 061b 078a 085a 090a".split()
SPENT = "091b 097a 100b 115b 133a 134a".split()
TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
CUT = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
       "078a": 35600, "085a": 34260}  # dive.py flags for selected tags
S = 10**9
TOL = S // 500


def checksums():
    hashes = {}
    for manifest in ("inputs.sha256", "recipient-pace.sha256"):
        lines = Path(__file__).with_name(manifest).read_text().splitlines()
        for line in lines:
            digest, path = line.split()
            hashes[path] = digest
    hashes[TABLE] = hashes["retag.csv"]
    return hashes


HASHES = checksums()


def checked(root, name):
    with (root / name).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[name]:
            raise ValueError(f"Check source version of {name}")
    return root / name


def rows(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


@dataclass
class Call:
    line: int
    tag: str
    rec: str
    role: int
    n: int
    start: int
    gaps: tuple
    label: str = ""
    problem: str = ""

    @property
    def end(self):
        return self.start + sum(self.gaps)


def parse(line, r):
    n = int(r["nClicks"])
    gaps = []
    for i in range(1, n):
        g = round(float(r.get(f"ICI{i}") or 0) * S)
        if g <= 0:
            break
        gaps.append(g)
    return Call(line, r.get("Tag", r["REC"])[2:6], r["REC"], int(r["Whale"]),
                n, round(float(r["TsTo"]) * S), tuple(gaps))


def disputes(calls):
    # All views before tag selection. The three-digit day identifies one date here.
    groups = defaultdict(list)
    for c in calls:
        if c.role == 1 and c.n >= 4 and len(c.gaps) == c.n - 1:
            groups[c.tag[:3], c.n].append(c)
    bad = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs(x-y) <= TOL for x, y in zip(a.gaps, b.gaps)):
                bad.update([a.line, b.line])
    return bad


def date(tag):
    day = int(tag[:3])
    year = 2014 if day in (106, 114, 119) else 2015 if day <= 100 else 2016
    return datetime.strptime(str(year) + tag[:3], "%Y%j").date()


def read_calls(root):
    catalog = {r["codaNUM2018"]: r for _, r in rows(root, "S01/DominicaCodas.csv")}
    original = defaultdict(list)
    for i, r in rows(root, "S01/sperm-whale-dialogues.csv"):
        c = parse(i, r)
        original[c.tag].append(c)
    old_bad = disputes(c for group in original.values() for c in group)
    source = [(parse(i, r), r) for i, r in rows(root, TABLE)]
    bad = disputes(c for c, _ in source)
    print("S01 catalog, dialogue, S19A rows", len(catalog), sum(map(len, original.values())), len(source))
    print("disputed rows S01 / S19A", len(old_bad), len(bad))
    groups = defaultdict(list)
    for c, r in source:
        groups[c.tag].append(c)
        matches = [p for p in original[c.tag] if abs(p.start-c.start) <= S//10000]
        if c.rec == "sw061b00":
            c.rec, = {p.rec for p in matches}
        ref = catalog.get(r["codaNUM2018"])
        if c.role < 1 or r["Focal"] != ("1.0" if c.role == 1 else "0.0") or len(c.gaps) != c.n-1:
            c.problem = "role/gaps"
        elif c.line in bad or any(p.line in old_bad for p in matches):
            c.problem = "disputed"
        elif c.tag in CUT and c.end >= (CUT[c.tag]-30)*S:
            c.problem = "release"
        elif not ref or int(ref["nClicks"]) != c.n or "NOISE" in ref["CodaType"]:
            c.problem = "untyped"
        elif (datetime.strptime(ref["Date"].replace("-", "/"), "%d/%m/%Y").date() != date(c.tag)
              or any(abs(round(float(ref[f"ICI{i}"]) * S)-g) > TOL
                     for i, g in enumerate(c.gaps, 1))):
            c.problem = "catalog"
        else:
            c.label = ref["CodaType"]
    for calls in groups.values():
        calls.sort(key=lambda c: (c.start, c.line))
        marks = sorted((t, c.line, c) for c in calls for t in accumulate(c.gaps, initial=c.start))
        for (t, _, a), (u, _, b) in zip(marks, marks[1:]):
            if u-t <= TOL and a != b:
                for c in (a, b):
                    c.problem = c.problem or "competing"
    return groups


def motion(root, tag):
    suffix = "13" if tag == "134a" else "10"
    name = f"S06/sw{date(tag):%y}_{tag}prh{suffix}.mat"
    m = loadmat(checked(root, name), squeeze_me=True, variable_names=["p", "pitch", "fs"])
    rate = int(round(m["fs"] * 2))
    if rate != (25 if suffix == "13" else 20):
        raise ValueError(name)

    def prior(t):
        i, j = (u * rate // (2*S) for u in (t, t-5*S))
        if j < 0 or i >= len(m["p"]):
            return None
        values = m["p"][i], m["pitch"][i], float(m["p"][i])-float(m["p"][j])
        return values if np.isfinite(values).all() else None
    return prior


@dataclass
class Turn:
    a: list
    b: list
    target: Call
    activity: int
    movement: tuple

    @property
    def delay(self):
        return (self.target.start-self.a[-1].end)/S - .5


def collect(root, tag, calls):
    prior = motion(root, tag)
    starts = Counter(c.start for c in calls)
    reasons, turns = Counter(), []
    for i, cue in enumerate(calls):
        if cue.role == 1:
            continue
        issue = cue.end + S//2
        nxt = calls[i+1] if i+1 < len(calls) else None
        if cue.problem:
            reasons[cue.problem] += 1
            continue
        if starts[cue.start] > 1 or (nxt and nxt.start <= issue):
            reasons["tied/started"] += 1
            continue
        recent = [c for c in calls[:i] if cue.start-c.start <= 30*S]
        b = [c for c in recent if c.role == 1][-4:]
        a = [c for c in calls[:i+1] if c.role == cue.role and cue.start-c.start <= 60*S][-4:]
        if not b or len(a) < 4:
            reasons["short history"] += 1
        elif any(c.problem or c.rec != cue.rec or c.end > cue.end for c in a+b):
            reasons["bad history"] += 1
        elif (values := prior(issue)) is None:
            reasons["motion"] += 1
        elif not nxt or nxt.start > issue + 6*S or nxt.rec != cue.rec:
            reasons["no follow-up"] += 1
        elif nxt.role != 1:
            reasons["other next"] += 1
        elif nxt.problem or starts[nxt.start] > 1:
            reasons["bad target"] += 1
        else:
            turns.append(Turn(a, b, nxt, sum(c.role != 1 for c in recent), values))
    count_b = sum(c.role == 1 for c in calls)
    assert len(turns) + sum(reasons.values()) + count_b == len(calls)
    print(tag, date(tag), "rows/clicks/REC/B", len(calls), sum(c.n for c in calls),
          len({c.rec for c in calls}), count_b, "scored", len(turns), dict(reasons))
    print("  all rows", dict(Counter(c.problem or "ok" for c in calls)))
    return turns


def variety(history, field):
    if len(history) < 2:
        return 0.
    return fmean(getattr(a, field) != getattr(b, field) for a, b in combinations(history, 2))


def features(turn, field):
    def label(c):
        return getattr(c, field)

    def switch(history):
        return len(history) > 1 and label(history[-1]) != label(history[-2])

    a, b = turn.a[-1], turn.b[-1]
    x = [b.n, sum(b.gaps)/S, (a.end-b.start)/S + .5, len(turn.b), variety(turn.b, field),
         switch(turn.b), a.n, sum(a.gaps)/S, label(a) == label(b), switch(turn.a),
         (a.start-turn.a[0].start)/S, turn.activity, *turn.movement]
    return x, int(label(turn.target) != label(b)), variety(turn.a, field), switch(turn.a)


def fit(x, y, test):
    """Training-only scaling, Newton steps with a free intercept."""
    if len(set(y)) < 2:
        raise ValueError("Need both switches and repeats in train")
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(x)), (x-center)/scale))
    penalty = np.diag([0] + [10]*x.shape[1])
    beta = np.zeros(design.shape[1])
    for _ in range(50):
        p = expit(design @ beta)
        h = (design.T * (p*(1-p))) @ design + penalty
        step = np.linalg.solve(h, design.T @ (p-y) + penalty @ beta)
        beta -= step
        if np.max(abs(step)) < 1e-10:
            return beta[0] + ((test-center)/scale) @ beta[1:]
    raise ArithmeticError("Fit did not converge")


def predict(turns, field, omit=None):
    x, y, v, switched = map(np.array, zip(*(features(t, field) for t in turns)))
    tags = np.array([t.target.tag for t in turns])
    base = np.empty(len(y))
    offset = np.empty(len(y))
    dev = np.isin(tags, DEV)
    for tag in sorted(set(tags)):
        if tag == omit:
            continue
        test = tags == tag
        train = dev & ~test & (tags != omit)
        if omit and len(set(y[train])) < 2:
            print("refit excluding", omit, "impossible for", tag, "training switches", sum(y[train]))
            continue
        base[test] = fit(x[train], y[train], x[test])
        for s in (True, False):
            same = switched == s
            ref = v[train & same]
            mu = ref.mean() if len(ref) else v[train].mean()
            offset[test & same] = np.log(2)*(v[test & same] - mu)
        if omit:
            a = (expit(base[test]) - y[test])**2
            b = (expit(base[test] + offset[test]) - y[test])**2
            print("refit excluding", omit, tag, f"{a.mean():.8f} {b.mean():.8f} {(a-b).mean():+.8f}")
    if not omit:
        return tags, y, base, offset, switched, v


def summarize(label, tags, y, base, offset, blocks=None):
    days = sorted(set(tags))
    if not days:
        print(label, "no cases")
        return
    w = np.array([1/(len(days)*sum(tags == t)) for t in tags])
    history = (expit(base)-y)**2
    updated = (expit(base+offset)-y)**2
    diff = history - updated
    gain = w @ diff
    print(label, "turns dates switches better worse", len(y), len(days), sum(y),
          sum(diff > 0), sum(diff < 0), "Brier and saving",
          f"{w @ history:.8f} {w @ updated:.8f} {gain:+.8f}")
    if blocks is None:
        return
    daily = [diff[tags == t].mean() for t in days]
    for tag, value in zip(days, daily):
        mask = tags == tag
        if len(days) == 1:
            break
        drop = np.average(diff[~mask], weights=w[~mask])
        print(" ", tag, sum(mask), sum(y[mask]), f"{history[mask].mean():.8f}",
              f"{updated[mask].mean():.8f} {value:+.8f} without {drop:+.8f}")
    if len(days) > 1:
        rng = Random(27)
        boot = [fmean(rng.choices(daily, k=len(days))) for _ in range(10000)]
        print("95% date bootstrap", np.quantile(boot, [.025, .975]))
    groups = defaultdict(list)
    for i, key in enumerate(blocks):
        groups[key].append(i)
    movable = [ix for ix in groups.values() if np.ptp(offset[ix]) > 0]
    rng = Random(27)
    null = []
    for _ in range(999):
        shuffled = offset.copy()
        for ix in movable:
            shuffled[ix] = np.roll(offset[ix], rng.randrange(len(ix)))
        null.append(w @ (history - (expit(base+shuffled)-y)**2))
    print("movable rows / blocks, shift mean, upper tail", sum(map(len, movable)),
          len(movable), f"{fmean(null):+.8f}", (1+sum(g >= gain-1e-12 for g in null))/1000)


def score(turns, field, details):
    tags, y, base, offset, switch, v = predict(turns, field)
    print(field)
    for name, group in [("development", DEV), ("103a", ["103a"]), ("spent", SPENT),
                        ("pooled later", SPENT+["103a"])]:
        mask = np.isin(tags, group)
        args = [a[mask] for a in (tags, y, base, offset)]
        blocks = [(tags[i], turns[i].target.rec, turns[i].a[-1].role, switch[i])
                  for i in np.flatnonzero(mask)]
        summarize(name, *args, blocks if field == "label" and name != "pooled later" else None)
        if field == "label":
            clear = mask & np.array([t.delay > .5 for t in turns])
            summarize("  extra clearance", tags[clear], y[clear], base[clear], offset[clear])
    if details:
        print("tag A lines / B lines / next, seconds after issue, A switch, variety, outcome, baseline, update, gain")
        for i, t in enumerate(turns):
            p, q = expit(base[i]), expit(base[i]+offset[i])
            print(tags[i], [c.line for c in t.a], [c.line for c in t.b], t.target.line,
                  f"{t.delay:.6f}", int(switch[i]), f"{v[i]:.6f}", y[i],
                  f"{p:.9f} {q:.9f} {(p-y[i])**2-(q-y[i])**2:+.9f}")



def audit(root, data, turns):
    """Post-score diagnostics on development turns only (see plan addendum)."""
    tags, y, base, offset, switch, v = predict(turns, "label")
    w = np.array([1/(len(set(tags))*sum(tags == t)) for t in tags])
    history = (expit(base)-y)**2

    def gain(adjustment):
        return w @ (history - (expit(base+adjustment)-y)**2)

    own = np.array([variety(t.b, "label") for t in turns])
    own_offset = np.empty(len(y))
    by_block = defaultdict(list)
    for i, t in enumerate(turns):
        training = tags != tags[i]
        ref = own[training & (switch == switch[i])]
        own_offset[i] = np.log(2)*(own[i] - (ref.mean() if len(ref) else own[training].mean()))
        by_block[tags[i], t.target.rec, t.a[-1].role, switch[i]].append(i)
    print("post hoc: add B variety instead", f"{gain(own_offset):+.8f}")
    predict(turns, "label", omit="106a")
    training_counts = [t.b[-1].n for t in turns if t.target.tag != "106a"]
    print("106a training, last B counts", dict(Counter(training_counts)))
    print("prior B ongoing at A onset / issue",
          sum(t.b[-1].end > t.a[-1].start for t in turns),
          sum(t.b[-1].end > t.a[-1].end + S//2 for t in turns))

    (key, ix), = [(k, ix) for k, ix in by_block.items() if np.ptp(v[ix]) > 0]
    print("nonzero A variety", sum(v > 0), "movable stratum", *key, len(ix), "switches", sum(y[ix]))
    exact = []
    for k in range(len(ix)):
        shifted = offset.copy()
        shifted[ix] = np.roll(offset[ix], k)
        exact.append(gain(shifted))
    print("gains starting at observed", " ".join(f"{g:+.8f}" for g in exact))
    print("at least observed", sum(g >= exact[0]-1e-12 for g in exact), "/", len(exact))

    # Descriptive T-27 coverage, including the cue and allowing missed rows.
    counts = []
    for t in turns:
        a = t.a[-1]
        usable = [c for c in data[a.tag] if c.role == a.role and c.rec == a.rec
                  and c.start <= a.start and c.end <= a.end and not c.problem]
        counts.append([sum(a.start-c.start <= 60*S for c in usable), len(usable)])
    print("prior A calls within minute / whole REC, maxima and turns with 20",
          np.max(counts, axis=0), np.sum(np.array(counts) >= 20, axis=0))

    alt = {i: r["guy_coda_type"] for i, r in rows(root, TABLE)}
    for i in np.flatnonzero(y):
        t = turns[i]
        print("switch", t.b[-1].line, t.target.line, "types S01 / S19A",
              (t.b[-1].label, t.target.label), (alt[t.b[-1].line], alt[t.target.line]))
    case, = [t for t in turns if t.target.tag == "106a"]
    for c in case.a + case.b + [case.target]:
        other = [q.line for q in data["106b"] if c.n == q.n == len(q.gaps)+1
                 and all(abs(x-z) <= TOL for x, z in zip(c.gaps, q.gaps))]
        separation = min(abs(t-u) for t in accumulate(c.gaps, initial=c.start)
                         for q in data["106a"] if q != c for u in accumulate(q.gaps, initial=q.start))
        print("106a", c.line, "role", c.role, c.label, "106b matches", other,
              "nearest competing mark ms", separation / 1e6)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read_calls(args.root)
    sample = [t for tag in DEV + ["103a"] + SPENT for t in collect(args.root, tag, data[tag])]
    print("alternative view only")
    collect(args.root, "078c", data["078c"])
    assert len({t.target.line for t in sample}) == len(sample)
    score(sample, "label", args.details)
    score(sample, "n", args.details)
    audit(args.root, data, [t for t in sample if t.target.tag in DEV])
