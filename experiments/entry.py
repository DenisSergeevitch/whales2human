"""T02. Forecast the next marked wearer onset from a fixed 400 ms prefix.

See entry-plan.md. Row numbers include the header. No downloads or notebooks.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise, product, takewhile
from math import comb, prod
from pathlib import Path
from random import Random

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

# One view per date. Other tags that day only screen for disputed credits.
DEV = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
RESERVE = "sw103a"
RELEASE = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
           "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}  # W02
S = 10**9  # integer nanoseconds for comparisons, not measurement precision
WINDOW = 400_000_000
GUARD = 200_000_000
MATCH = 2_000_000


def inventory():
    entries = {}
    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    for digest, path in map(str.split, manifest):
        if path in entries:
            raise ValueError(f"Duplicate input path {path} in inputs.sha256")
        entries[path] = digest
    return entries


def verified(root, name):
    path = root / name
    # Keep the original replay's local name for the shared S19A table.
    key = "retag.csv" if name == "retagged.csv" else name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != inventory()[key]:
            raise ValueError(f"Unexpected data version: {name}")
    return path


@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    role: int
    t: int
    gaps: tuple

    def prefix(self, elapsed):
        return tuple(takewhile(lambda t: t <= elapsed, accumulate(self.gaps)))

    def dense(self):
        return len(self.prefix(WINDOW)) >= 3


def read_marks(path, tags):
    days = defaultdict(list)
    prefixes = {t[:5] for t in tags}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r.get("Tag", r["REC"][:6])
            if tag[:5] not in prefixes:
                continue
            if RESERVE in tags and tag != RESERVE:
                continue
            role = int(r["Whale"])
            if tag != r["REC"][:6] or role < 1 or (
                "Focal" in r and float(r["Focal"]) != (role == 1)
            ):
                raise ValueError(f"Check source attribution at row {i}")
            gaps = tuple(round(float(r[f"ICI{k}"]) * S)
                         for k in range(1, int(float(r["nClicks"]))))
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Check click sequence at row {i}")
            days[tag[:5]].append(Mark(i, r["REC"], role, round(float(r["TsTo"]) * S), gaps))
    return days


def may_marks(root):
    import xlrd

    days = defaultdict(list)
    omitted = Counter()
    for path in inventory():
        if not path.startswith("S04/"):
            continue
        rec = verified(root, path).stem
        sheet = xlrd.open_workbook(str(root / path)).sheet_by_index(0)
        if rec == "sw140b_Coda_27" or "" in sheet.col_values(1)[1:]:
            omitted["disputed" if rec.endswith("_27") else "unlabelled"] += sheet.nrows - 1
            continue
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = [round(t * S) for t in row[4:] if t != ""]
            gaps = tuple(b - a for a, b in pairwise(times))
            if row[1] not in (0, 1) or not times or any(g <= 0 for g in gaps):
                raise ValueError(f"Check {rec} row {i+1}")
            days[rec[:5]].append(Mark(i+1, rec, 1 if row[1] else 2, times[0], gaps))
    print("omitted May marks", dict(omitted))
    return days


def disputed(day):
    bad = set()
    for a, b in combinations((m for m in day if m.role == 1 and m.gaps), 2):
        if a.rec[:6] == b.rec[:6] or len(a.gaps) != len(b.gaps):
            continue
        if all(abs(x - y) < MATCH for x, y in zip(a.gaps, b.gaps)):
            bad.update((a, b))
    return bad


def sensor_history(root, tag):
    year = "16" if tag == RESERVE else "14" if tag.startswith("sw1") else "15"
    path = verified(root, f"S06/sw{year}_{tag[2:]}prh10.mat")
    data = loadmat(path, variable_names=["fs", "p", "pitch"], squeeze_me=True)
    if data["fs"] != 10 or data["p"].shape != data["pitch"].shape:
        raise ValueError(f"Check 10 Hz sensor alignment for {tag}")

    def before(t):
        j = t * 10 // S - 10
        if j < 55 or j >= len(data["p"]) or t >= (RELEASE.get(tag, 10**6) - 30) * S:
            return None
        now = data["p"][j-4:j+1]
        then = data["p"][j-54:j-49]
        pitch = data["pitch"][j-4:j+1]
        if not np.isfinite([now, then, pitch]).all():
            return None
        depth = np.median(now)
        return depth, (depth - np.median(then)) / 5, np.median(pitch)

    return before


@dataclass(frozen=True)
class Trial:
    prior: Mark
    cue: Mark
    target: Mark
    history: tuple
    movement: tuple | None
    flags: str

    @property
    def tag(self):
        return self.cue.rec[:6]

    @property
    def wait(self):
        return self.target.t - self.cue.t - WINDOW

    @property
    def early(self):
        return self.wait <= S


def opportunities(marks, bad, before, counts):
    marks.sort(key=lambda m: (m.t, m.row))
    times = Counter(m.t for m in marks)
    clicks = [(m.t + dt, m.row) for m in marks for dt in accumulate(m.gaps, initial=0)]
    own = [m for m in marks if m.role == 1]
    others = [m for m in marks if m.role != 1]
    for i, a in enumerate(own):
        b = own[i + 1] if i + 1 < len(own) else None
        cue = next((m for m in others if m.t > a.t), None)
        if not cue or (b and b.t < cue.t):
            counts["no_cue"] += 1
            continue
        t = cue.t
        deadline = t + WINDOW
        # A previous call's annotation might extend past the forecast.
        observed = a.prefix(deadline - a.t)
        recent = [m for m in marks if t - 8*S <= m.t < t]
        prior = own[i-1] if i and a.t - own[i-1].t <= 16*S else None
        if times[a.t] > 1 or times[t] > 1:
            counts["tie"] += 1
        elif t - a.t > 8*S or not observed:
            counts["history"] += 1
        elif any(m in bad for m in recent) or prior in bad:
            counts["disputed_history"] += 1
        elif t - a.t - observed[-1] < GUARD:
            counts["overlap"] += 1
        elif b and b.t <= deadline:
            counts["already_started"] += 1
        elif not cue.prefix(WINDOW):
            counts["short_prefix"] += 1
        elif b is None or b.t > deadline + 8*S:
            counts["unknown"] += 1
        elif b in bad or times[b.t] > 1:
            counts["ambiguous_target"] += 1
        else:
            counts["scored"] += 1
            local = [m for m in recent if m.role != 1]
            last = next((m for m in reversed(local) if m.t + WINDOW <= t), None)
            history = ((deadline - a.t) / S, (deadline - a.t - observed[-1]) / S,
                       observed[0] / S, (a.t - prior.t) / S if prior else 16,
                       len(recent) - len(local), len(local), int(bool(last and last.dense())))
            flags = ""
            if b.t - deadline <= GUARD:
                flags += "F"  # little time left to respond
            if any(t < m.t <= deadline for m in others):
                flags += "C"  # competing start
            if abs(cue.gaps[0] - a.gaps[0]) <= MATCH:
                flags += "E"  # possible echo
            if any(t < m.t <= b.t for m in others):
                flags += "I"  # intervening start
            # Post-score check only. Never use later clicks to make a forecast.
            check = [(t + dt, cue.row) for dt in (0, *cue.prefix(WINDOW))] + [(b.t, b.row)]
            if any(row != other and abs(x - z) <= MATCH
                   for x, row in check for z, other in clicks):
                flags += "X"
            yield Trial(a, cue, b, history, before(t), flags)


def sample(root, tags, name, sensors=False):
    days = may_marks(root) if name == "S04" else read_marks(verified(root, name), tags)
    trials = []
    for tag in tags:
        day = days[tag[:5]]
        bad = disputed(day)
        recs = defaultdict(list)
        for m in day:
            if m.rec[:6] == tag:
                recs[m.rec].append(m)
        before = sensor_history(root, tag) if sensors else lambda t: None
        counts = Counter()
        for rec in sorted(recs):
            trials.extend(opportunities(recs[rec], bad, before, counts))
        view = [m for group in recs.values() for m in group]
        assert counts.total() == sum(m.role == 1 for m in view)
        print(tag, "views/selected/RECs/clicks/disputed/anchors",
              len(day), len(view), len(recs), sum(len(m.gaps)+1 for m in view),
              sum(m in bad for m in view), counts.total(), dict(sorted(counts.items())))
    assert len({x.target for x in trials}) == len(trials)
    return trials


def fit(X, y):
    """Fit on training rows only. Return a callable and standardized slopes."""
    mean, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd < 1e-12] = 1

    def design(x):
        return np.column_stack((np.ones(len(x)), (x - mean) / sd))

    A = design(X)

    def loss(w):
        logits = A @ w
        penalty = w.copy()
        penalty[0] = 0
        nll = np.logaddexp(0, logits).sum() - y @ logits
        return nll + penalty @ penalty / 2, A.T @ (expit(logits) - y) + penalty

    result = minimize(loss, np.zeros(A.shape[1]), jac=True, method="BFGS",
                      options={"gtol": 1e-8})
    if not np.all(np.abs(result.jac) < 1e-6):
        raise RuntimeError(result.message)
    return lambda x: expit(design(x) @ result.x), result.x[1:]


def predict(train, test, movement):
    def features(group):
        return np.array([x.history + (x.movement if movement else ()) for x in group])

    X, T = features(train), features(test)
    y = np.array([x.early for x in train], dtype=float)
    base, _ = fit(X, y)
    added, slopes = fit(np.column_stack((X, [x.cue.dense() for x in train])), y)
    # Save both possible predictions so rotations never change a fitted model.
    return np.column_stack([base(T)] + [
        added(np.column_stack((T, np.full(len(T), v)))) for v in (0, 1)
    ]), slopes[-1]


def rotations(rows, probs, y, weights, dense, gain):
    groups = defaultdict(list)
    for i, x in enumerate(rows):
        groups[x.cue.rec, x.cue.role].append(i)
    blocks = []
    for group in groups.values():
        previous = None
        for i in group:
            if previous is None or rows[i].cue.t - previous > 30*S:
                blocks.append([])
            blocks[-1].append(i)
            previous = rows[i].cue.t
    mixed = [g for g in blocks if len(set(dense[g])) > 1]
    # Effect of flipping a cue from 0 to 1 on weighted Brier loss.
    delta = weights * ((probs[:, 2] - y)**2 - (probs[:, 1] - y)**2)
    costs = [np.array([delta[g] @ (np.roll(dense[g], k) - dense[g])
                       for k in range(len(g))]) for g in mixed]
    rng = Random(20261220)
    draws = [sum(rng.choice(c) for c in costs) for _ in range(1999)]
    tail = sum(d <= 1e-12 for d in draws)
    print("mixed block sizes", list(map(len, mixed)), "MC tail", tail, "add-one", (tail+1)/2000)
    size = prod(map(len, costs))
    if size <= 100_000:
        changes = [sum(c) for c in product(*costs)]
        hits = sum(c <= 1e-12 for c in changes)
        print("exact tail", hits, "/", size,
              f"gain range {gain-max(changes):+.8f} {gain-min(changes):+.8f}")


def score(rows, *, movement=False, train=None, details=False, checks=False):
    if movement:
        rows = [x for x in rows if x.movement is not None]
        if train is not None:
            train = [x for x in train if x.movement is not None]
    if not rows:
        print("no covered outcomes")
        return
    tags = np.array([x.tag for x in rows])
    dense = np.array([int(x.cue.dense()) for x in rows])
    y = np.array([int(x.early) for x in rows])
    probs = np.empty((len(rows), 3))
    days = list(dict.fromkeys(tags.tolist()))
    slopes = {}
    for tag in days:
        other = train if train is not None else [x for x in rows if x.tag != tag]
        probs[tags == tag], slopes[tag] = predict(other, [x for x in rows if x.tag == tag], movement)
    pair = np.column_stack((probs[:, 0], probs[np.arange(len(rows)), 1 + dense]))
    miss = (pair >= 0.5) != y[:, None]
    losses = (pair - y[:, None])**2

    def report(key, mask):
        weights = np.zeros(len(rows))
        included = set(tags[mask])
        if not included:
            print(key, "empty")
            return
        for tag in included:
            subset = (tags == tag) & mask
            weights[subset] = 1 / (len(included) * subset.sum())
        b, a = weights @ losses
        counts = []
        for v in (1, 0):
            group = mask & (dense == v)
            counts.append(f"{y[group].sum()}/{group.sum()}")
        print(key, int(mask.sum()), *counts, f"{b:.8f} {a:.8f} {b-a:+.8f}",
              *miss[mask].sum(axis=0), f"{slopes[key]:+.6f}" if key in slopes else "-")
        return b-a, weights

    print("tag n early/dense early/sparse history added gain errors(H A) density_slope")
    effects = np.array([report(tag, tags == tag)[0] for tag in days])
    gain, weights = report("equal-date", np.ones(len(rows), dtype=bool))
    base, added = losses.mean(axis=0)
    print(f"pooled {base:.8f} {added:.8f} {base-added:+.8f}")
    if train is None:
        slope = predict(rows, rows[:1], movement)[1]
        print(f"all-development density slope {slope:+.8f}")
    if checks:
        n = int(np.count_nonzero(effects))
        wins = int(sum(effects > 0))
        sign = sum(comb(n, i) for i in range(wins, n+1)) / 2**n
        omit = (effects.sum() - effects) / (len(days)-1)
        print(f"positive dates {wins}/{n}, sign tail {sign}, omit range {omit.min():+.8f} {omit.max():+.8f}")
        for omit_flags in ("F", "C", "E", "FCE", "I"):
            keep = [set(x.flags).isdisjoint(omit_flags) for x in rows]
            report("exclude-" + omit_flags, np.array(keep))
        # Post-score check of influence from the two smallest development days.
        report("dates-with-more-than-two", np.array([(tags == t).sum() > 2 for t in tags]))
    elif train is not None:
        report("exclude-FCE", np.array([set(x.flags).isdisjoint("FCE") for x in rows]))
    if checks or train is not None:
        rotations(rows, probs, y, weights, dense, gain)
        report("exclude-X", np.array(["X" not in x.flags for x in rows]))
    if details:
        print("recording prior cue return dense early p_history p_added wait_ms flags errors")
        for r, d, outcome, (p, q), (e, f) in zip(rows, dense, y, pair, miss):
            print(r.cue.rec, r.prior.row, r.cue.row, r.target.row, d, outcome,
                  f"{p:.8f} {q:.8f} {r.wait / 1e6:.3f}", r.flags or "-",
                  ("H"*int(e) + "A"*int(f)) or "-")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true", help="print all forecasts and misses")
    parser.add_argument("--transfer", action="store_true", help="also evaluate sw103a")
    parser.add_argument("--may", action="store_true", help="separate two-date S04 check")
    parser.add_argument("--sensors", action="store_true", help="also repeat with S06")
    args = parser.parse_args()
    dev = sample(args.root, DEV, "S01/sperm-whale-dialogues.csv", args.sensors)
    score(dev, details=args.details, checks=True)
    largest = Counter(x.tag for x in dev).most_common(1)[0][0]
    print("refit without", largest)
    score([x for x in dev if x.tag != largest])
    if args.sensors:
        print("with preceding movement")
        score(dev, movement=True, details=args.details)
    if args.transfer:
        print("2016 transfer")
        test = sample(args.root, (RESERVE,), "retagged.csv", args.sensors)
        score(test, train=dev, details=args.details)
        if args.sensors:
            print("2016 transfer with preceding movement")
            score(test, train=dev, movement=True, details=args.details)
    if args.may:
        print("2018 follow-up")
        may = sample(args.root, ("sw140b", "sw143a"), "S04")
        score(may, train=dev, details=args.details)


if __name__ == "__main__":
    main()
