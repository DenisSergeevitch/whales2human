"""T-212. Does a stretched five-click prefix predict a larger recipient turn?"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# Use the reviewed T-49 reader and link rules unchanged, including under -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from convergence import DAY, RELEASE, SEC, Call, flags, gaps, index, links, read, ticks


@dataclass(frozen=True)
class Opening:
    a: Call  # tentative caller
    b: Call  # possible recipient
    isolated: bool

    @property
    def day(self):
        return DAY[self.b.tag[:3]]

    @property
    def rows(self):
        return f"{self.a.line}/{self.b.line}"

    @property
    def stretch(self):
        span = sum(self.a.ici[:4])
        return 1000 * (sum(self.b.ici[:4]) - span) / span  # ms/s


def screen(pairs, calls, labels):
    """Keep one corroborated wearer credit, before examining movement."""
    counts = Counter()
    degree = Counter(x.line for pair in pairs for x in pair)
    clean = []
    for pair in pairs:
        a, b = sorted(pair, key=lambda c: c.role)
        collision, copy, other = map(any, zip(*(flags(x, calls[x.tag]) for x in pair)))
        if max(degree[a.line], degree[b.line]) > 1:
            reason = "shared"
        elif a.fast != b.fast:
            reason = "tempo"
        elif collision or copy:
            reason = "collision" if collision else "copy"
        elif not (a.role == 1 < b.role):
            reason = "double" if a.role == b.role == 1 else "no-single-credit"
        elif any(labels[x.tag, x.t, x.ici[:4]] != [float(x.role == 1)] for x in pair):
            reason = "uncorroborated"
        else:
            clean.append(Opening(a, b, not other))
            reason = "linked"
        counts[a.tag[:3], reason] += 1
    print("link screen", dict(counts))
    return clean


def sign_checks(clean, details):
    # End gaps share no clicks. The second comparison uses neither onset
    # of the middle call in the *difference* between the outer offsets.
    groups = defaultdict(list)
    for e in clean:
        groups[e.a.tag, e.b.tag].append(e)
    for direction, g in sorted(groups.items()):
        g.sort(key=lambda e: e.b.t)
        first, last, bracket = [], [], []
        for i, e in enumerate(g):
            first.append(e.b.ici[0] - e.a.ici[0])
            last.append(e.b.ici[3] - e.a.ici[3])
            if 0 < i < len(g)-1:
                left, right = g[i-1], g[i+1]
                if max(e.b.t-left.b.t, right.b.t-e.b.t) <= 30*SEC:
                    change = (right.b.t-right.a.t) - (left.b.t-left.a.t)
                    bracket.append((e.stretch, change))
                    if details:
                        print("bracket", left.rows, e.rows, right.rows,
                              f"{e.stretch:+.7f} ms/s {1000*change/SEC:+.7f} ms")
        for label, data in [("ends", list(zip(first, last))), ("bracket", bracket)]:
            products = [x*y for x, y in data]
            print(*direction, label, "same/opposite/zero",
                  sum(p > 0 for p in products), sum(p < 0 for p in products),
                  products.count(0), "out of", len(g))


def load_trace(path, tag):
    mat = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch", "head"])
    if mat["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    p, h = mat["pitch"], mat["head"]
    data = np.column_stack((mat["p"], np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)))
    data[0, 0] = data[1, 0]
    return data[:10*(RELEASE[tag]-30)] if tag in RELEASE else data


def space(clean, traces):
    last = {}
    counts = Counter()
    kept = []
    for e in clean:
        pair = (e.a, e.b)
        if any(index(c) < 2050 for c in pair):
            reason = "history"
        elif any(index(c)+60 >= len(traces[c.tag]) for c in pair):
            reason = "followup"
        elif any(not np.isfinite(traces[c.tag][index(c)-2050:index(c)+61]).all() for c in pair):
            reason = "nonfinite"
        elif any(c.t - last.get(c.tag, -6*SEC) < 6*SEC for c in pair):
            reason = "spacing"
        else:
            kept.append(e)
            last.update({c.tag: c.t for c in pair})
            reason = "kept"
        counts[e.day, reason] += 1
    print("motion screen", dict(counts))
    return kept


def angle(u, v):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v), axis=-1), (u*v).sum(axis=-1)))


LAGS = np.r_[0, 10:181:5]


def samples(trace, k):
    window = trace[k[:, None]-np.arange(10)]
    axis = window[:, :, 1:].mean(axis=1)
    norm = np.linalg.norm(axis, axis=1)
    if np.any(norm < 1e-8):
        raise ValueError("Indeterminate orientation")
    return axis / norm[:, None], np.maximum(0, np.median(window[:, :, 0], axis=1))


def features(trace, starts, time, shift):
    end = time - SEC*LAGS
    k = end // (SEC//10) + shift
    axis, depth = samples(trace, k)
    prev, earlier_depth = samples(trace, k-50)
    old, _ = samples(trace, k-100)
    count = np.searchsorted(starts, end) - np.searchsorted(starts, end-10*SEC)
    pitch = np.degrees(np.arcsin(axis[:, 2].clip(-1, 1)))
    fields = np.column_stack((angle(prev, axis)/5, angle(old, prev)/5, pitch/10,
                              depth/5, (depth-earlier_depth)/2, count/3))
    return axis, fields, k


@dataclass(frozen=True)
class Trial:
    event: Opening
    last: float
    alone: float
    history: float
    actual: float

    @property
    def cue(self):
        return min(1., max(0., self.event.stretch))


def predict(e, traces, starts, earlier=0, shift=0):
    a, b = e.a, e.b
    av, x, _ = features(traces[a.tag], starts[a.tag], a.t-earlier*SEC, 0)
    bv, y, k = features(traces[b.tag], starts[b.tag], b.t+(2-earlier)*SEC, shift)
    joint = np.column_stack((x, y, angle(av, bv)/20))
    # Fit only to earlier movements, all ending at least 5 s before k[0].
    turns = angle(bv[1:], samples(traces[b.tag], k[1:]+50)[0])

    def estimate(matrix):
        dist = np.abs(matrix[1:] - matrix[0]).sum(axis=1)
        nearest = np.argsort(dist, kind="stable")[:7]
        return np.median(turns[nearest])

    alone, history = estimate(y), estimate(joint)
    observed = angle(bv[:1], samples(traces[b.tag], k[:1]+50)[0])[0]
    return Trial(e, 5*y[0, 0], alone, history, observed)


def arrays(trials):
    counts = Counter(t.event.day for t in trials)
    weight = np.array([1/(len(counts)*counts[t.event.day]) for t in trials])
    residual = np.array([t.actual - t.history for t in trials])
    cue = np.array([t.cue for t in trials])
    return weight, residual, cue


def report(trials, name):
    if not trials:
        print(name, "empty")
        return
    w, r, z = arrays(trials)
    diff = abs(r) - abs(r - 2*z)
    alternatives = np.array([[t.actual-t.alone, t.actual-t.last] for t in trials])
    scores = w @ abs(np.column_stack((r, r-2*z, alternatives, r-2)))
    # Absolute loss is piecewise linear. Check zero and every feasible kink.
    slopes = np.r_[0., r[(z > 0) & (r > 0)] / z[(z > 0) & (r > 0)]]
    losses = abs(r - slopes[:, None]*z) @ w
    best = np.argmin(losses)
    print(name, len(trials), int(sum(z > 0)), int(sum(diff > 0)), int(sum(diff < 0)),
          int(sum(diff == 0)), *(f"{v:.7f}" for v in [*scores, w @ diff, slopes[best],
                                                       scores[0]-losses[best]]))


def rotations(trials):
    w, r, z = arrays(trials)
    groups = defaultdict(list)
    for i, t in enumerate(trials):
        e = t.event
        groups[e.day, e.a.tag, e.b.tag, (e.b.t+2*SEC)//(300*SEC)].append(i)
    rng = np.random.default_rng(841)
    simulated = np.zeros(9999)
    movable = 0
    # Additional exact check. Split the product of block shifts in two
    # and count pairs meeting the observed gain by binary search.
    halves = [np.zeros(1), np.zeros(1)]
    for _, g in sorted(groups.items()):
        if np.ptp(z[g]) > 0:
            movable += len(g)
        gains = [w[g] @ (abs(r[g]) - abs(r[g]-2*np.roll(z[g], j))) for j in range(len(g))]
        simulated += rng.choice(gains, size=len(simulated))
        j = 0 if len(halves[0]) <= len(halves[1]) else 1
        halves[j] = (halves[j][:, None] + gains).ravel()
    observed = w @ (abs(r) - abs(r-2*z))
    tail = 1 + int(sum(simulated >= observed-1e-12))
    print("blocks, movable, mean saving, upper tail", len(groups), movable,
          f"{simulated.mean():.7f}", f"{tail}/10000")
    x, y = halves
    total = len(x)*len(y)
    count = total - np.searchsorted(np.sort(y), observed-1e-12-x).sum()
    print("post hoc exact tail", f"{count}/{total} = {count/total:.7f}",
          f"mean saving {x.mean()+y.mean():.7f}")


def limits(trials):
    """Post hoc bounds, holding the opportunities and history forecasts fixed."""
    w, r, z = arrays(trials)
    last_err = np.array([t.actual-t.last for t in trials])
    print(f"gain ceiling, any outcomes {w @ (2*z):.7f}  "
          f"last + cue MAE {w @ abs(last_err-2*z):.7f}")

    # L1 isotonic fit to residuals on positive stretches. A solution exists
    # with levels at zero or observed positive residuals (piecewise linear).
    # At each distinct stretch use only same-or-lower preceding levels.
    s = np.array([t.event.stretch for t in trials])
    levels = np.unique(np.r_[0., r[(s > 0) & (r > 0)]])
    loss = np.zeros_like(levels)
    for value in sorted(set(s[s > 0])):
        g = s == value
        loss = np.minimum.accumulate(loss) + w[g] @ abs(r[g, None] - levels)
    print(f"monotone gain bound {w[s > 0] @ abs(r[s > 0])-loss.min():.7f}")

    deleted = []
    for i, t in enumerate(trials):
        v, u, x = arrays(trials[:i] + trials[i+1:])
        deleted.append((v @ (abs(u)-abs(u-2*x)), t.event.rows))
    print("deletion extremes", *(f"{gain:+.7f} at {pair}" for gain, pair in
                                  (min(deleted), max(deleted))))


def pulse_audit(root, calls, trials, details):
    """Retrospective T-90 consistency screen. No pulse data enter the forecast."""
    pulse = defaultdict(list)
    with (root / "Assayag/roles.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["Tag"][2:]
            if tag in calls and int(row["nClicks"]) >= 5:
                values = [float(row[f"IPI{i}"]) for i in range(1, 6)]
                valid = [v for v in values if 1 <= v <= 7]
                key = tag, ticks(row["TsTo"]), gaps(row, 5)
                pulse[key].append((float(row["Focal"]), median(valid) if len(valid) >= 3 else None))

    def ipi(c):
        values = pulse[c.tag, c.t, c.ici[:4]]
        if len(values) == 1 and values[0][0] == (c.role == 1):
            return values[0][1]

    def reference(c):
        others = [ipi(x) for x in calls[c.tag] if x != c and x.eligible and x.role == 1
                  and ipi(x) is not None]
        return median(others) if len(others) >= 10 else None

    counts = Counter()
    for t in trials:
        e = t.event
        a, b = reference(e.a), reference(e.b)
        x, y = ipi(e.a), ipi(e.b)
        if None in (a, b, x, y):
            status = "missing"
        elif abs(a-b) <= .20:
            status = "close"
        elif max(abs(x-a), abs(y-a)) <= .10:
            status = "supports-A"
        else:
            status = "unresolved"
        delta = sum(e.b.ici[:4]) - sum(e.a.ici[:4])
        stable = abs(delta)*120000 > 4*SEC
        counts[status, t.cue > 0, stable] += 1
        if details:
            print("audit", e.rows, status, "sign-stable" if stable else "uncertain")
    print("pulse check, cue positive, sign stable", dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    sensors, calls, labels = read(args.root)
    clean = screen(links(calls), calls, labels)
    sign_checks(clean, args.details)
    tags = sorted({c.tag for e in clean for c in (e.a, e.b)})
    traces = {tag: load_trace(sensors[tag], tag) for tag in tags}
    starts = {tag: sorted(c.t for c in calls[tag]) for tag in tags}
    kept = space(clean, traces)
    trials = [predict(e, traces, starts) for e in kept]
    print("group n positive better worse ties | MAE history stretch B-only last always | gain best-slope best-gain")
    report(trials, "all")
    for day in sorted({e.day for e in kept}):
        sub = [t for t in trials if t.event.day == day]
        report(sub, day)
        print("negative/zero", sum(t.event.stretch < 0 for t in sub),
              sum(t.event.stretch == 0 for t in sub))
        report([t for t in trials if t.event.day != day], "omit "+day)
    rotations(trials)
    report([t for t in trials if t.event.isolated], "isolated")
    report([t for t in trials if t.last <= 5], "small prior turn")
    for shift in (-2, 2):
        report([predict(e, traces, starts, shift=shift) for e in kept], f"B {shift/10:+.1f} s")
    report([predict(e, traces, starts, earlier=10) for e in kept], "pre-call")
    if args.details:
        print("rows A B isolated ms/s prior B-only history adjusted actual gain span-difference-ms")
        for t in trials:
            e = t.event
            adjusted = t.history + 2*t.cue
            gain = abs(t.history-t.actual) - abs(adjusted-t.actual)
            print(e.rows, e.a.tag, e.b.tag, int(e.isolated),
                  *(f"{v:.10f}" for v in [e.stretch, t.last, t.alone, t.history,
                                           adjusted, t.actual, gain]),
                  f"{1000*(sum(e.b.ici[:4])-sum(e.a.ici[:4]))/SEC:.7f}")
    print("Post hoc checks")
    limits(trials)
    pulse_audit(args.root, calls, trials, args.details)


if __name__ == "__main__":
    main()
