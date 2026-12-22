"""Do two tag wearers draw level? See convergence-plan.md for the fixed rule."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat

# Development dates only. Integer timing in the precision of S01.
DAY = dict(zip("106 114 119 061 078 085 090".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
SEC = 10_000_000
MS = SEC // 1000
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
ROLES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version of {path.name}")


def ticks(value):
    return round(Decimal(value) * SEC)


def gaps(row, n):
    return tuple(ticks(row[f"ICI{k}"]) for k in range(1, n))


@dataclass(frozen=True)
class Call:
    tag: str
    line: int
    role: int
    t: int
    ici: tuple

    @property
    def fast(self):
        return sum(self.ici[:4]) < SEC // 2

    @property
    def eligible(self):
        return len(self.ici) >= 4 and min(self.ici[:4]) >= 15 * MS and sum(self.ici[:4]) <= 2 * SEC


def read(root):
    sensors, calls, labels = {}, defaultdict(list), defaultdict(list)
    study_manifest = run_path(str(Path(__file__).with_name("check_inputs.py")))["study_manifest"]
    for name, digest in study_manifest().items():
        if name.startswith("S06/"):
            sensors[Path(name).name[5:9]] = root / name
        elif name == "S01/sperm-whale-dialogues.csv":
            source = root / name
        else:
            continue
        check(root / name, digest)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] in DAY:
                calls[tag].append(Call(tag, line, int(r["Whale"]), ticks(r["TsTo"]), gaps(r, int(r["nClicks"]))))
    path = root / "Assayag/roles.csv"
    check(path, ROLES)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["Tag"][2:]
            if tag in calls and int(r["nClicks"]) >= 5:
                labels[tag, ticks(r["TsTo"]), gaps(r, 5)].append(float(r["Focal"]))
    return sensors, calls, labels


def matches(a, b, tol):
    return all(abs(x-y) <= tol for x, y in zip(a.ici[:4], b.ici[:4]))


def links(calls):
    """Retrospective match by four intervals and onset, ignoring role and sensors."""
    retained = []
    for day in DAY:
        tags = sorted(t for t in calls if t[:3] == day)
        rows = [x for t in tags for x in calls[t]]
        print(DAY[day], "rows, marks, usable prefixes", len(rows), sum(1+len(x.ici) for x in rows),
              sum(x.eligible for x in rows))
        for a, b in combinations(tags, 2):
            candidates = [(x, y) for x in calls[a] if x.eligible
                          for y in calls[b] if y.eligible and matches(x, y, MS)]
            bins = Counter((y.t-x.t+SEC//2)//SEC for x, y in candidates)
            peak = max(bins.values(), default=0)
            print(a, b, "possible", len(candidates), "peak", peak, end=" ")
            if peak < 5 or list(bins.values()).count(peak) != 1:
                print("no anchor")
                continue
            center = bins.most_common(1)[0][0]
            aligned = sorted(((x, y) for x, y in candidates if (y.t-x.t+SEC//2)//SEC == center),
                             key=lambda p: p[0].t)
            offsets = np.array([(y.t-x.t)/SEC for x, y in aligned])
            decoy = [bins[center+i] for i in range(-10, 11) if i]
            print(f"bin {center}, displaced total/max {sum(decoy)}/{max(decoy)}, "
                  f"offset range {min(offsets):.6f}..{max(offsets):.6f} s, "
                  f"last-first {offsets[-1]-offsets[0]:+.6f} s "
                  f"in {(aligned[-1][0].t-aligned[0][0].t)/SEC:.1f} s")
            retained.extend(aligned)
    return sorted(retained, key=lambda p: (DAY[p[0].tag[:3]], p[0].t, p[0].line))


def flags(x, rows):
    """Only clicks already observed by the local decision, regardless of role."""
    prefix = list(accumulate(x.ici[:4], initial=x.t))
    conflict = copy = overlap = False
    for y in rows:
        if y == x or y.t > x.t+2*SEC:
            continue
        if (abs(x.t-y.t) <= SEC and len(y.ici) >= 4 and y.t+sum(y.ici[:4]) <= x.t+2*SEC
                and matches(x, y, 2*MS)):
            copy = True
        for mark in accumulate(y.ici, initial=y.t):
            if mark > x.t+2*SEC:
                break
            overlap |= mark >= x.t
            conflict |= any(abs(mark-c) <= 2*MS for c in prefix)
    return conflict, copy, overlap


def load_trace(path, tag):
    data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
    if data["fs"] != 10:
        raise ValueError("Expected 10 Hz data")
    raw = np.column_stack((data["p"], np.degrees(data["pitch"])))
    raw[0, 0] = raw[1, 0]
    return raw[:10*(RELEASE[tag]-30)] if tag in RELEASE else raw


def index(call):
    return call.t // (SEC//10) + 20


def select(pairs, calls, labels, sensors):
    traces = {t: load_trace(sensors[t], t) for t in {x.tag for p in pairs for x in p}}
    degree = Counter(x.line for p in pairs for x in p)
    last, counts, kept = {}, defaultdict(Counter), []
    for a, b in pairs:
        pair = (a, b)
        conflict, copy, overlap = map(any, zip(*(flags(x, calls[x.tag]) for x in pair)))
        if max(degree[x.line] for x in pair) > 1:
            reason = "ambiguous"
        elif a.fast != b.fast:
            reason = "tempo"
        elif conflict:
            reason = "collision"
        elif copy:
            reason = "copy"
        # Earliest control median ends at t-200, plus two samples of clock guard.
        elif any(index(x) < 2011 for x in pair):
            reason = "short-history"
        elif any(index(x)+60 >= len(traces[x.tag]) for x in pair):
            reason = "short-followup"
        elif any(not np.isfinite(traces[x.tag][index(x)-2011:index(x)+61]).all() for x in pair):
            reason = "nonfinite"
        elif any(x.t - last.get(x.tag, -6*SEC) < 6*SEC for x in pair):
            reason = "spacing"
        else:
            reason = "kept"
            for x in pair:
                last[x.tag] = x.t
            agreed = all(labels[x.tag, x.t, x.ici[:4]] == [float(x.role == 1)] for x in pair)
            kept.append((a, b, overlap, agreed))
        counts[a.tag[:3]][reason, a.fast] += 1
    for day, result in counts.items():
        print(DAY[day], "losses + retained (fast, slow)", " ".join(
            f"{r} {result[r, True]},{result[r, False]}" for r in sorted({r for r, _ in result})))
    audit = Counter()
    for a, b, _, _ in kept:
        for x in (a, b):
            found = labels[x.tag, x.t, x.ici[:4]]
            if len(found) == 1:
                audit["agree" if found[0] == (x.role == 1) else "disagree"] += 1
            else:
                audit["multiple" if found else "absent"] += 1
    print("Assayag view audit", dict(audit))
    differences = [max(abs(x-y) for x, y in zip(a.ici[:4], b.ici[:4])) for a, b, _, _ in kept]
    print("Retained gap vectors identical / all gaps within <0.1 ms",
          differences.count(0), sum(d < MS//10 for d in differences))
    return traces, kept


# One current origin and 35 earlier origins. Only the past outcomes enter the baseline.
LAGS = np.r_[0, 10:181:5]


@dataclass
class Movement:
    now: np.ndarray
    future: np.ndarray
    linear: float
    features: np.ndarray
    before: np.ndarray


def history(x, trace, starts, lookback, shift):
    k = index(x) - 10 * (LAGS+lookback) + shift

    def measure(offset, field=0):
        return np.median(trace[k[:, None]+offset-np.arange(10), field], axis=1)

    past, recent, now, future = (np.maximum(measure(o), 0) for o in (-100, -50, 0, 50))
    end = x.t - SEC*(LAGS+lookback)
    activity = np.searchsorted(starts, end) - np.searchsorted(starts, end-10*SEC)
    features = np.column_stack((now/5, (now-recent)/1.5, (recent-past)/1.5,
                                measure(0, 1)/10, activity/3))
    closing_before = (measure(-70), measure(-20))
    return Movement(now, future, max(0, 2*now[0]-recent[0]), features, np.maximum(closing_before, 0)[:, 0])


@dataclass(frozen=True)
class Trial:
    day: str
    block: int
    fast: bool
    clean: bool
    focal: bool
    prior: float
    gap: float
    actual: float
    base: float
    adjusted: float
    linear: float
    rows: str


def forecast(kept, traces, starts, lookback=0, shift=0):
    out = []
    for a, b, overlap, agreed in kept:
        p, q = (history(x, traces[x.tag], starts[x.tag], lookback, delta)
                for x, delta in ((a, 0), (b, shift)))
        gap = abs(p.now - q.now)
        closure = gap - abs(p.future - q.future)
        state = np.column_stack((p.features, q.features, gap/2))
        distances = abs(state[1:]-state[0]).sum(axis=1)
        nearest = 1 + np.argsort(distances, kind="stable")[:5]
        base = min(gap[0], np.median(closure[nearest]))
        prior = abs(p.before-q.before)
        out.append(Trial(DAY[a.tag[:3]], (a.t+2*SEC)//(300*SEC), a.fast, not overlap,
                         agreed and ((a.role == 1) != (b.role == 1)), prior[0]-prior[1],
                         gap[0], closure[0], base, min(gap[0], base+.5),
                         gap[0]-abs(p.linear-q.linear), f"{a.line}/{b.line}"))
    return out


def errors(t):
    return np.abs(t.actual - np.array([t.base, t.adjusted if t.fast else t.base, 0, t.linear, t.adjusted]))


def score(trials, label, verbose=False):
    by_date = defaultdict(list)
    for t in trials:
        by_date[t.day].append(errors(t))
    if not by_date:
        print(label, "empty")
        return
    rows = np.array([np.mean(group, axis=0) for group in by_date.values()])
    average = rows.mean(axis=0)
    print(label, len(trials), sum(t.fast for t in trials), len(rows),
          *(f"{x:.6f}" for x in [*average, average[0]-average[1]]))
    if verbose:
        for d in by_date:
            group = [t for t in trials if t.day == d]
            score(group, d)
            for flag in [True, False]:
                g = [t for t in group if t.fast == flag]
                delta = np.array([errors(t)[0]-errors(t)[4] for t in g])
                print(" fast" if flag else " slow", len(g), "prior/future closure",
                      sum(t.prior > 0 for t in g), sum(t.actual > 0 for t in g),
                      "universal correction better/tied/worse", sum(delta>0), sum(delta==0), sum(delta<0))
            score([t for t in trials if t.day != d], "omit "+d)
        diff = rows[:, 0]-rows[:, 1]
        signs = np.array(list(product((-1, 1), repeat=len(rows))))
        print("sign flips >= observed", sum(signs @ diff >= diff.sum()-1e-12), "/", len(signs))


def rotations(trials):
    blocks = defaultdict(list)
    counts = Counter(t.day for t in trials)
    for t in trials:
        blocks[t.day, t.block].append(t)
    savings = []
    movable = 0
    for (day, _), group in blocks.items():
        flags = [t.fast for t in group]
        unit = np.array([errors(t)[0]-errors(t)[4] for t in group]) / (len(counts)*counts[day])
        shifts = len(group) if len(set(flags)) > 1 else 1
        movable += len(group) if shifts > 1 else 0
        savings.append([unit @ np.roll(flags, i) for i in range(shifts)])
    observed = sum(s[0] for s in savings)
    n = math.prod(map(len, savings))
    if n <= 100000:
        tail = sum(sum(s) >= observed-1e-12 for s in product(*savings))
        total = n
    else:
        rng = np.random.default_rng(20261220)
        scores = sum(rng.choice(s, 9999) for s in savings)
        tail, total = 1+sum(scores >= observed-1e-12), 10000
    print("300 s blocks, movable, distinct shift choices, tail", len(blocks), movable, n,
          f"{tail}/{total} = {tail/total:.6f}")


def follow_up(kept, trials, traces, details):
    """Two additional diagnostics fixed in convergence-checks.md after scoring."""
    def report(group, name):
        differences = defaultdict(list)
        for t in group:
            old = errors(t)
            linear_cue = min(t.gap, t.linear + .5*t.fast)
            differences[t.day].append([old[0]-old[1], old[3], abs(linear_cue-t.actual)])
        daily = [np.mean(v, axis=0) for v in differences.values()]
        gain, linear, corrected = np.mean(daily, axis=0)
        print(name, "n, fast", len(group), sum(t.fast for t in group),
              f"history gain {gain:+.6f}, linear {linear:.6f} -> {corrected:.6f} ({linear-corrected:+.6f})")

    print("Follow-up")
    report(trials, "all")
    focal = [t for t in trials if t.focal]
    report(focal, "one focal")
    for day in sorted({t.day for t in trials}):
        report([t for t in trials if t.day != day], "omit "+day)
        group = [t for t in focal if t.day == day]
        if group:
            report(group, "one focal "+day)

    def depths(x):
        return np.array([max(0, np.median(traces[x.tag][k-9:k+1, 0]))
                         for k in index(x)+np.array([-70, -20, 0, 50])])

    counts = Counter()
    if details:
        print("fast rows | focal and non-focal depths at t-7, -2, 0, +5 s | toward | order reversed")
    for t, (a, b, _, _) in zip(trials, kept):
        if not (t.fast and t.focal):
            continue
        f, n = (depths(a), depths(b)) if a.role == 1 else (depths(b), depths(a))
        dz = f-n
        toward = np.sign(dz[2]) * np.array([f[2]-f[3], n[3]-n[2]])
        crossed = dz[2]*dz[3] < 0
        counts["fast"] += 1
        counts["crossed"] += int(crossed)
        counts["already closer by t"] += int(abs(dz[2]) < abs(dz[1]))
        if t.actual > 0:
            counts["closed"] += 1
            counts["focal toward"] += int(toward[0] > 0)
            counts["non-focal toward"] += int(toward[1] > 0)
        if details:
            print(t.rows, *(f"{x:.6f}" for x in [*f, *n, *toward]), int(crossed))
    print("single-focal fast (toward counts among cases that closed)", dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    sensors, calls, labels = read(args.root)
    traces, kept = select(links(calls), calls, labels, sensors)
    starts = {tag: sorted(x.t for x in rows) for tag, rows in calls.items()}
    trials = forecast(kept, traces, starts)
    print("Focal counts (role 1 views, labels agree)", Counter(
        ((a.role == 1)+(b.role == 1), ok) for a, b, _, ok in kept))
    print("n fast days | MAE (m) history cue hold linear always | gain")
    score(trials, "all", True)
    rotations(trials)
    score([t for t in trials if t.fast], "fast")
    score([t for t in trials if not t.fast], "slow")
    score([t for t in trials if t.clean], "no overlap")
    score([t for t in trials if t.focal], "one focal")
    score([t for t in trials if t.prior <= 0], "no prior closure")
    for shift in (-2, 2):
        score(forecast(kept, traces, starts, shift=shift), f"right {shift/10:+}s")
    score(forecast(kept, traces, starts, lookback=10), "past")
    follow_up(kept, trials, traces, args.details)
    if args.details:
        print("day rows roles matched fast clean prior gap closure history cue linear gain")
        for t, (a, b, _, ok) in zip(trials, kept):
            print(t.day, t.rows, f"{a.role}/{b.role}", int(ok), int(t.fast), int(t.clean),
                  *(f"{v:.8f}" for v in (t.prior, t.gap, t.actual, t.base,
                                         t.adjusted if t.fast else t.base, t.linear, errors(t)[0]-errors(t)[1])))


if __name__ == "__main__":
    main()
