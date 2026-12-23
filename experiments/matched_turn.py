"""T-232. At the fourth incoming click, predict the wearer's next five-second turn."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

NS = 10**9
MS = 10**6
DIALOGUES = "S01/sperm-whale-dialogues.csv"
RETAGGED = "dswp-2014-2016-retagged-maor-2025.csv"
TRANSFER = "103a"
# One T-37 tag per day. Seconds to possible release, with another 30 s removed below.
TAGS = {"106a": (14, 30655), "114b": (14, 23390), "119b": (14, 31620),
        "061b": (15, 26830), "078a": (15, 35600), "085a": (15, 34260),
        "090b": (15, 32485), TRANSFER: (16, None)}


def verified(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {p: h for h, p in map(str.split, manifest.read_text().splitlines())}
    hashes[RETAGGED] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    hashes["S06/sw16_103aprh10.mat"] = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
    path = root / name
    if sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError("Wrong input version: " + name)
    return path


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    own: bool
    count: int
    gaps: tuple
    marks: tuple
    ipi: float
    wearer: str

    @property
    def start(self):
        return self.marks[0]

    def usable(self):
        return (len(self.marks) >= 4 and min(self.gaps[:3]) >= 15 * MS
                and self.marks[3] - self.start <= 2 * NS)


def read(root, source, days):
    data = defaultdict(list)
    with verified(root, source).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in days:
                continue
            own = int(r["Whale"]) == 1
            if source == RETAGGED and (float(r["Focal"]) != own or r["Tag"] != "sw" + tag):
                raise ValueError(f"Role or tag conflict at {line}")
            n = int(r["nClicks"])
            gaps = []
            for j in range(1, n):
                gap = round(Decimal(r.get(f"ICI{j}") or "0") * NS)
                if gap <= 0:
                    break
                gaps.append(gap)
            t = round(Decimal(r["TsTo"]) * NS)
            marks = tuple(accumulate(gaps, initial=t))
            pulse = [float(r.get(f"IPI{j}") or 0) for j in range(1, 5)]
            pulse = [x for x in pulse if 1 <= x <= 8]
            ipi = median(pulse) if len(pulse) >= 2 else np.nan
            data[tag].append(Call(line, r["REC"], own, n, tuple(gaps), marks, ipi, r.get("Name", "")))
    return data


def close(x, y, tolerance):
    return len(x) == len(y) and all(abs(a-b) <= tolerance for a, b in zip(x, y))


def disputed(data, tag):
    others = [b for key in data if key != tag and key[:3] == tag[:3]
              for b in data[key] if b.own and len(b.marks) == b.count]
    return {a.line for a in data[tag] if a.own and len(a.marks) == a.count >= 4
            and any(close(a.gaps, b.gaps, 2 * MS) for b in others)}


def conflicts(call, series, now):
    """Look only through the incoming fourth mark, including ties at that time."""
    for c in series:
        if c.line == call.line or c.start > now:
            continue
        if (len(c.marks) >= 4 and c.marks[3] <= now
                and abs(call.start - c.start) <= NS
                and close(c.gaps[:3], call.gaps[:3], 2 * MS)):
            return True
        if c.marks[-1] >= call.start - 2 * MS and c.start <= call.marks[3] + 2 * MS:
            if any(abs(x-y) <= 2 * MS for x in call.marks[:4] for y in c.marks if y <= now):
                return True
    return False


def sensors(root, tag):
    year, release = TAGS[tag]
    path = verified(root, f"S06/sw{year}_{tag}prh10.mat")
    fields = ["p", "pitch", "roll", "head"]
    d = loadmat(path, squeeze_me=True, variable_names=fields + ["fs"])
    if d["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    end = 10*(release-30) if release else None
    return np.column_stack([d[f] for f in fields])[:end]


def motion(x, onset, decision):
    """All four analyses use identical cases and trailing ten-sample directions."""
    i, j = onset // (NS // 10), decision // (NS // 10)
    if i < 159 or j+55 >= len(x) or not np.isfinite(x[i-159:j+56]).all():
        return None

    def axis(k):
        _, p, _, h = x[k-9:k+1].T
        u = np.array([np.cos(p) @ np.cos(h), np.cos(p) @ np.sin(h), np.sin(p).sum()])
        return u / np.linalg.norm(u)

    def turn(k, end):
        a, b = axis(k), axis(end)
        return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b))

    def window(k):
        depth, pitch, roll, _ = x[k]
        angles = [turn(k, k+50), turn(k-50, k), turn(k-100, k-50), turn(k-10, k)]
        return (*np.log1p(angles), depth, depth-x[k-50, 0], pitch,
                pitch-x[k-50, 1], np.sin(roll), np.cos(roll))

    quiet = max(turn(i-50, i), turn(i, j)) <= 5
    return quiet, [window(k) for k in (j, j-5, j+5, i-50)]


@dataclass
class Case:
    a: Call
    b: Call
    older: Call | None
    context: tuple
    quiet: bool
    windows: list
    no_wearer_mark: bool

    def distinct_pulses(self):
        # Do not count a rounding error at the strict 0.10 ms boundary.
        return abs(self.a.ipi - self.b.ipi) > .10 + 1e-12


def select(root, tag, data, original):
    """Order by decision time. A poor B prefix disqualifies the case, with no fallback."""
    calls = data[tag]
    raw = original.get(tag, [])
    bad = disputed(data, tag)
    bad_raw = disputed(original, tag) if raw else set()
    x = sensors(root, tag)
    if not raw and tag != TRANSFER:
        raise ValueError("Missing S01 deployment")

    def problem(c, now):
        if not c.usable():
            return "prefix"
        if c.line in bad:
            return "dual"
        if conflicts(c, calls, now):
            return "marks"
        if raw:
            other = [r for r in raw if abs(r.start - c.start) <= MS // 10
                     and close(r.gaps[:3], c.gaps[:3], MS // 10)]
            if len(other) != 1 or other[0].own != c.own:
                return "S01_link"
            if other[0].line in bad_raw:
                return "S01_dual"
            if conflicts(other[0], raw, now):
                return "S01_marks"
        return None

    count = Counter()
    used = []
    next_time = 0
    incoming = [a for a in calls if not a.own]
    own_marks = sorted(t for r in calls if r.own for t in r.marks)
    count["short_A"] = sum(len(a.marks) < 4 for a in incoming)
    for a in sorted((a for a in incoming if len(a.marks) >= 4), key=lambda c: c.marks[3]):
        t = a.marks[3]
        past = [r for r in calls if r.rec == a.rec and 0 < a.start - r.start <= 30*NS]
        prior = sorted((r for r in past if r.own), key=lambda r: -r.start)
        if not prior or a.start - prior[0].start > 12*NS:
            count["no_B"] += 1
            continue
        b = prior[0]
        reason = problem(a, t) or problem(b, t)
        if reason:
            count[reason] += 1
        elif b.marks[3] + 100*MS > a.start:
            count["too_late"] += 1
        elif (m := motion(x, a.start, t)) is None:
            count["coverage"] += 1
        elif t < next_time:
            count["spacing"] += 1
        else:
            older = next((o for o in prior[1:] if o.usable()
                          and o.marks[3] + 100*MS <= b.start and not problem(o, t)), None)
            recent = Counter(r.own for r in past if a.start - r.start <= 10*NS)
            context = (recent[True], recent[False], (a.start - b.start) / NS)
            clear = bisect_left(own_marks, a.start) == bisect_right(own_marks, t)
            used.append(Case(a, b, older, context, *m, clear))
            next_time = t + 5*NS
    if sum(count.values()) + len(used) != len(incoming):
        raise ValueError("Incomplete accounting")
    print(tag, "REC/calls/clicks/placed/A/dual", len({c.rec for c in calls}), len(calls),
          sum(c.count for c in calls), sum(len(c.marks) for c in calls), len(incoming), len(bad),
          dict(count), "kept", len(used), "in", len({c.a.rec for c in used}), "REC")
    return used


def logs(c):
    return np.log(np.array(c.gaps[:3]) / NS) if c else np.full(3, np.nan)


def similarity(a, b):
    return -np.sqrt(np.mean((a-b)**2, axis=-1))


def ridge(x, y, train, test):
    """Return predictions and the last coefficient in original feature units."""
    center = x[train].mean(axis=0)
    scale = x[train].std(axis=0)
    z = (x-center) / np.where(scale > 1e-12, scale, 1)
    z[:, scale <= 1e-12] = 0
    r = z[train]
    mean = y[train].mean()
    w = np.linalg.solve(r.T @ r + 10*np.eye(x.shape[1]), r.T @ (y[train]-mean))
    return mean + z[test] @ w, w[-1] / scale[-1] if scale[-1] > 1e-12 else 0


def features(cases, window):
    tags = np.array([c.a.rec[2:6] for c in cases])
    y, *motion_features = np.array([c.windows[window] for c in cases]).T
    movement = np.column_stack((*motion_features, [c.context for c in cases]))
    a = np.array([logs(c.a) for c in cases])
    b = np.array([logs(c.b) for c in cases])
    return tags, y, movement, a, b


def forecast(cases, window=0, by_wearer=False, curved=False):
    tags, y, movement, a, b = features(cases, window)
    history = np.column_stack((movement, a, b))
    if curved:
        history = np.column_stack((history, (a+np.log(10))**2, (b+np.log(10))**2))
    full = np.column_stack((history, similarity(a, b)))
    pred = np.empty((len(cases), 4))
    pred[:, 0] = movement[:, 0]
    slope = np.empty(len(cases))
    groups = np.array([c.a.wearer for c in cases]) if by_wearer else tags
    for group in np.unique(groups):
        test = groups == group
        train = ~test & (tags != TRANSFER)
        pred[test, 1], _ = ridge(movement, y, train, test)
        pred[test, 2], _ = ridge(history, y, train, test)
        pred[test, 3], slope[test] = ridge(full, y, train, test)
    _, coef = ridge(full, y, tags != TRANSFER, tags == TRANSFER)
    return tags, y, pred, slope, coef


def daily(tags, values):
    return np.array([values[tags == t].mean(axis=0) for t in np.unique(tags)])


def report(label, tags, losses):
    if len(tags):
        errors = daily(tags, losses).mean(axis=0)
        gain = errors[2] - errors[3]
        wins = np.sum(losses[:, 3] < losses[:, 2])
        ties = np.sum(losses[:, 3] == losses[:, 2])
        print(label, len(tags), "wins", wins, "ties", ties,
              *(f"{s:.8f}" for s in errors), f"gain {gain:+.8f} ({100*gain/errors[2]:+.3f}%)")
    else:
        print(label, "no cases")


def rotate(groups, tags, b, decoy, actual):
    rng = np.random.default_rng(3801)
    idx = np.tile(np.arange(len(tags)), (999, 1))
    movable = 0
    for group in groups.values():
        if len(group) >= 2:
            movable += len(group)
            offset = rng.integers(len(group), size=(999, 1))
            idx[:, group] = np.array(group)[(np.arange(len(group))-offset) % len(group)]
    rotated = daily(tags, decoy(b[idx]).T).mean(axis=0)
    hits = np.sum(rotated <= actual+1e-12)
    print("movable", movable, "mean MSE", rotated.mean(), "as good", hits,
          "tail", (1+hits)/1000)


def challenges(cases, tags, y, pred, slope):
    """Replace only the similarity term. Retain the real gaps and all fitted weights."""
    a = np.array([logs(c.a) for c in cases])
    b = np.array([logs(c.b) for c in cases])
    old = np.array([logs(c.older) for c in cases])
    same = similarity(a, b)
    fixed = pred[:, 3] - slope*same

    def decoy(other):
        return (y - (fixed + slope*similarity(a, other)))**2

    losses = (pred-y[:, None])**2
    pulse = np.array([c.distinct_pulses() for c in cases])
    quiet = np.array([c.quiet for c in cases])
    prev = np.isfinite(old[:, 0])
    clear = np.array([c.no_wearer_mark for c in cases])
    for label, take in (("quiet", quiet), ("pulse", pulse), ("older subset", prev),
                        ("no wearer mark", clear)):
        report(label, tags[take], losses[take])
    if prev.any():
        older = decoy(old)[prev]
        delta = older - losses[prev, 3]
        print("older match MSE", daily(tags[prev], older).mean())
        # Equal date weights. Flip every pair in a recording together.
        records = np.array([c.a.rec for c in cases])[prev]
        sizes = Counter(tags[prev])
        weights = np.array([1 / sizes[t] for t in tags[prev]])
        totals = np.array([(delta*weights)[records == r].sum() for r in np.unique(records)])
        signs = np.random.default_rng(3802).choice([-1, 1], (999, len(totals)))
        hits = np.sum(signs @ totals >= totals.sum() - 1e-12)
        print("latest vs older", len(totals), "REC, latest wins", sum(delta > 0),
              "sign tail", (hits+1)/1000)

    print("MAE in degrees", *daily(tags, abs(np.expm1(pred)-np.expm1(y[:, None]))).mean(axis=0))
    groups, local = defaultdict(list), defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.a.rec].append(i)
        local[c.a.rec, c.a.marks[3] // (60*NS)].append(i)
    actual = daily(tags, losses[:, 3]).mean()
    print("rotate", end=" ")
    rotate(groups, tags, b, decoy, actual)
    print("local", end=" ")
    rotate(local, tags, b, decoy, actual)
    if tags[0] == TRANSFER and len(groups) > 1:
        for rec, rows in groups.items():
            remaining = np.delete(losses, rows, axis=0)
            print("omit", rec, "gain", (remaining[:, 2]-remaining[:, 3]).mean())


def specificity(cases):
    """Give the earlier prefix its own fitted weight on identical cases."""
    sub = [c for c in cases if c.older]
    tags, y, movement, a, b = features(sub, 0)
    old = np.array([logs(c.older) for c in sub])
    base = np.column_stack((movement, a, b, old))
    earlier, latest = similarity(a, old), similarity(a, b)
    fits = (base, np.c_[base, earlier], np.c_[base, latest], np.c_[base, earlier, latest])
    errors = np.empty((len(sub), len(fits)))
    print("Older-call refit: n, individual, older, latest, both, latest joint slope")
    for tag in np.unique(tags):
        test = tags == tag
        train = ~test & (tags != TRANSFER)
        for col, design in enumerate(fits):
            guess, slope = ridge(design, y, train, test)
            errors[test, col] = (y[test] - guess)**2
        print(tag, test.sum(), *[f"{v:.8f}" for v in errors[test].mean(axis=0)], f"{slope:+.6f}")
    dev = tags != TRANSFER
    print("development", dev.sum(), *daily(tags[dev], errors[dev]).mean(axis=0))


def stress_tests(cases):
    by_day = {c.a.rec[2:6]: c.a.wearer for c in cases if c.a.rec[2:6] != TRANSFER}
    counts = Counter(by_day.values())

    def compare(label, **kwargs):
        tags, y, p, _, _ = forecast(cases, **kwargs)
        loss = (y[:, None]-p)**2
        dev = tags != TRANSFER
        report(label, tags[dev], loss[dev])
        if (~dev).any():
            report(label + " transfer", tags[~dev], loss[~dev])
        return tags[dev], loss[dev, 2]-loss[dev, 3]

    compare("curved", curved=True)
    tags, gains = compare("wearer", by_wearer=True)
    # Cluster the equal-date differences in the wearer-held-out fit.
    totals = Counter()
    for t, effect in zip(np.unique(tags), daily(tags, gains)):
        totals[by_day[t]] += effect
    signs = np.array(list(product((-1, 1), repeat=len(totals))))
    print("wearers", len(totals), "sign tail",
          np.mean(signs @ list(totals.values()) >= sum(totals.values())-1e-12))
    t, y, p, _, _ = forecast([c for c in cases if counts[c.a.wearer] == 1
                              and c.a.rec[2:6] != TRANSFER])
    report("exclude repeated wearer", t, (p-y[:, None])**2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    chosen = [tag for tag in TAGS if tag != TRANSFER or not args.development]
    data = read(args.root, RETAGGED, {t[:3] for t in chosen})
    original = read(args.root, DIALOGUES, {t[:3] for t in chosen if t != TRANSFER})
    cases = [c for t in chosen for c in select(args.root, t, data, original)]
    tags, y, pred, slope, coef = forecast(cases)
    losses = (pred-y[:, None])**2
    print("MSE columns: repeat, movement, separate, match. Full raw slope", coef)
    for t in chosen:
        mask = tags == t
        report(t, tags[mask], losses[mask])
        if mask.any():
            print("  raw slope", slope[mask][0])
    shifts = [forecast(cases, k)[1:3] for k in range(1, 4)]
    for name, subset in (("development", tags != TRANSFER), ("transfer", tags == TRANSFER)):
        if not subset.any():
            continue
        report(name, tags[subset], losses[subset])
        sub = [c for c, use in zip(cases, subset) if use]
        challenges(sub, tags[subset], y[subset], pred[subset], slope[subset])
        for label, (target, guesses) in zip(("early", "late", "past"), shifts):
            report(label, tags[subset], ((guesses-target[:, None])**2)[subset])
        if name == "development":
            gains = daily(tags[subset], (losses[:, 2]-losses[:, 3])[subset])
            flips = np.array(list(product((-1, 1), repeat=len(gains)))) @ gains
            print("sign tail", np.mean(flips >= gains.sum()-1e-12))
    for drop in np.unique(tags[tags != TRANSFER]):
        t, target, guesses, _, _ = forecast([c for c in cases if c.a.rec[2:6] != drop])
        err = (guesses-target[:, None])**2
        for keep in (t != TRANSFER, t == TRANSFER):
            if keep.any():
                report("omit " + drop + (" transfer" if t[keep][0] == TRANSFER else ""),
                       t[keep], err[keep])
    specificity(cases)
    stress_tests(cases)
    if args.details:
        print("tag A B older index quiet pulse match observed_deg repeat movement separate match_deg gain")
        for i, c in enumerate(cases):
            print(tags[i], c.a.line, c.b.line, c.older.line if c.older else "-",
                  c.a.marks[3] // (NS // 10), int(c.quiet), int(c.distinct_pulses()),
                  f"{similarity(logs(c.a), logs(c.b)):.9f}",
                  *(f"{np.expm1(x):.9f}" for x in (y[i], *pred[i])),
                  f"{losses[i, 2]-losses[i, 3]:+.9f}")


if __name__ == "__main__":
    main()
