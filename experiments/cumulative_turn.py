"""T-59. Can a change in within-click pulse spacing forecast tag turning?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
T = 10_000_000  # 0.1 microsecond ticks for times, 7 decimal places for IPIs in ms
MS = T // 1000
STEP = T // 10
DEVELOP = ("106a", "114b", "119a", "061b", "078a", "085a", "090b")
TRANSFER = "103a"
# First possible tag releases in seconds, from the W02 pressure replay.
STOP = dict(zip(DEVELOP, (30655, 23390, 33470, 26830, 35600, 34260, 32485)))
S19A = "S19A/retag.csv"
S01 = "S01/sperm-whale-dialogues.csv"


def checked(root, name):
    for manifest in ("inputs.sha256", "cumulative-turn.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            sha, filename = line.split()
            if filename == name:
                path = root / filename
                with path.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                        raise ValueError(f"Wrong SHA-256 for {filename}")
                return path
    raise ValueError(f"No recorded checksum for {name}")


@dataclass
class Call:
    row: int
    rec: str
    role: int
    marks: list[int]
    pulses: list[int]

    @property
    def t(self):
        return self.marks[0]

    @property
    def gaps(self):
        return [v - u for u, v in zip(self.marks[:2], self.marks[1:3])]

    def usable(self):
        return (
            len(self.gaps) == 2
            and all(15 * MS <= g <= 600 * MS for g in self.gaps)
            and T <= min(self.pulses) <= max(self.pulses) <= 8 * T
            and self.spread <= 15 * T // 100
        )

    @property
    def spread(self):
        return max(self.pulses) - min(self.pulses)


def read_calls(path, tags):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag not in tags:
                continue
            marks = [round(float(r["TsTo"]) * T)]
            for j in range(1, int(r["nClicks"])):
                gap = round(float(r.get(f"ICI{j}") or 0) * T)
                if gap <= 0:
                    break
                marks.append(marks[-1] + gap)
            ipi = [round(float(r.get(f"IPI{j}") or 0) * T) for j in (1, 2, 3)]
            role = int(r["Whale"])
            if "Focal" in r and (r["Tag"] != "sw" + tag or role < 1 or float(r["Focal"]) != (role == 1)):
                raise ValueError(f"Unexpected role or tag in row {i}")
            groups[tag].append(Call(i, r["REC"], role, marks, ipi))
    for group in groups.values():
        group.sort(key=lambda c: (c.t, c.row))
    return groups


def similar(a, b):
    return len(a.gaps) == len(b.gaps) == 2 and all(abs(x - y) <= 2 * MS for x, y in zip(a.gaps, b.gaps))


class Marks:
    """One view of one tag. Only use competing marks available by cutoff."""

    def __init__(self, calls):
        self.calls = calls
        self.times = [c.t for c in calls]
        self.clicks = sorted((t, c.row) for c in calls for t in c.marks)

    def near(self, t, radius):
        return self.calls[bisect_left(self.times, t - radius) : bisect_right(self.times, t + radius)]

    def match(self, c, cutoff):
        matches = self.near(c.t, 2 * MS)
        if len(matches) == 1:
            b = matches[0]
            if b.role == c.role and similar(c, b) and b.marks[2] <= cutoff:
                return b

    def problem(self, c, cutoff):
        for t in c.marks[:3]:
            lo = bisect_left(self.clicks, (t - 2 * MS,))
            hi = bisect_left(self.clicks, (min(cutoff, t + 2 * MS) + 1,))
            if any(row != c.row for _, row in self.clicks[lo:hi]):
                return "collision"
        for b in self.near(c.t, 100 * MS):
            if b.row != c.row and similar(c, b) and b.marks[2] <= cutoff:
                return "copy"
        return None


def rejection(a, b, cutoff, marks, second):
    if b is None or a.rec != b.rec or not T // 2 <= a.t - b.t <= 15 * T:
        return "history"
    if not (a.usable() and b.usable()):
        return "prefix"
    if b.marks[2] > a.t - 50 * MS:
        return "unfinished"
    for call in (a, b):
        issue = marks.problem(call, cutoff)
        if issue:
            return issue
        if second:
            match = second.match(call, cutoff)
            if not match or second.problem(match, cutoff):
                return "dialogues"
    return None


def sensors(path):
    data = loadmat(path, squeeze_me=True, variable_names=["fs", "pitch", "head", "p"])
    p, h, depth = (data[key] for key in ("pitch", "head", "p"))
    if data["fs"] != 10 or p.shape != h.shape or h.shape != depth.shape or p.ndim != 1:
        raise ValueError("Expected matched 10 Hz orientation and pressure")
    return np.column_stack((np.cos(p) * np.cos(h), np.cos(p) * np.sin(h), np.sin(p), depth))


def directions(sensor, end, steps):
    # Average trailing forward vectors, avoiding heading wrap at ±π.
    idx = end + 10 * np.arange(-steps, 1)[:, None] + np.arange(-4, 1)
    means = sensor[idx].mean(axis=1)
    v = means[:, :3]
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    dots = (v[1:] * v[:-1]).sum(axis=1)
    angles = np.degrees(np.arccos(np.clip(dots, -1, 1)))
    return angles, np.arcsin(v[-1, 2].clip(-1, 1)), means[:, 3]


def movement(sensor, anchor):
    turns, pitch, depth = directions(sensor, anchor, 6)
    return [
        *np.log1p([turns[-3:].sum(), turns[:3].sum(), turns[-1]]),
        pitch,
        depth[-1],
        (depth[-1] - depth[-4]) / 3,
    ]


@dataclass
class Case:
    tag: str
    current: Call
    previous: Call
    cutoff: int
    baseline: list[float]
    cue: float
    turn: float
    before: float
    placebo: list[float]


def cases(root, tag, calls, other):
    year = "16" if tag == TRANSFER else ("14" if tag in DEVELOP[:3] else "15")
    sensor = sensors(checked(root, f"S06/sw{year}_{tag}prh10.mat"))
    limit = 10 * STOP[tag] if tag in STOP else len(sensor)
    stop = min(len(sensor), limit) - 300
    if not calls or (tag in DEVELOP and not other):
        raise ValueError(f"Missing annotations for {tag}")
    marks = Marks(calls)
    second = Marks(other) if other else None
    incoming = [c for c in calls if c.role > 1]
    excluded = Counter()
    retained = []
    pending = []
    for i, a in enumerate(incoming):
        b = incoming[i - 1] if i else None
        cutoff = a.marks[min(2, len(a.marks) - 1)] + 50 * MS
        why = rejection(a, b, cutoff, marks, second)
        if why:
            excluded[why] += 1
        else:
            pending.append((cutoff, a, b))
    # a and b are the current and previous incoming calls. Neither labels the wearer.
    for cutoff, a, b in sorted(pending, key=lambda x: (x[0], x[1].row)):
        anchor = (a.t - T // 2) // STEP
        end = (cutoff + T // 2 + STEP - 1) // STEP + 30
        # Include 3.5 s placebo lag, 6 s of history and the trailing five-sample average.
        first = anchor - 35 - 60 - 4
        if first < 300 or end >= stop or not np.isfinite(sensor[first : end + 1]).all():
            excluded["coverage"] += 1
            continue
        if retained and cutoff - retained[-1].cutoff < 4 * T:
            excluded["spacing"] += 1
            continue
        history = [c for c in calls if a.t - 15 * T <= c.t < a.t]
        focal = sum(c.role == 1 for c in history)
        acoustic = [
            focal,
            len(history) - focal,
            (a.t - b.t) / T,
            sum(a.gaps) / T,
            sum(b.gaps) / T,
            median(b.pulses) / T,
            a.spread / T,
            b.spread / T,
        ]
        cue = min(0.5, abs(median(a.pulses) - median(b.pulses)) / T)
        past = movement(sensor, anchor)
        turn = directions(sensor, end, 3)[0].sum()
        earlier = movement(sensor, anchor - 35) + acoustic
        case = Case(tag, a, b, cutoff, past + acoustic, cue, turn, np.expm1(past[0]), earlier)
        retained.append(case)
    if len(incoming) != sum(excluded.values()) + len(retained):
        raise ValueError("A forecast was lost")
    print(
        f"{tag} calls {len(calls)} marks {len(marks.clicks)} incoming {len(incoming)}",
        "excluded",
        dict(sorted(excluded.items())),
        "retained",
        len(retained),
    )
    return retained


def ridge(x, y, train, test):
    """Back-transformed predictions and last slope in unstandardized input units."""
    center = x[train].mean(axis=0)
    scale = x[train].std(axis=0)
    scale[scale < 1e-12] = 1
    z = (x - center) / scale
    a = z[train]
    b = np.log1p(y[train])
    beta = np.linalg.solve(a.T @ a + 10 * np.eye(x.shape[1]), a.T @ (b - b.mean()))
    return np.expm1(b.mean() + z[test] @ beta).clip(0, 540), beta[-1] / scale[-1]


def folds(x, y, tags, transfer=False):
    if transfer:
        test = tags == TRANSFER
        return ridge(x, y, ~test, test)[0]
    pred = np.empty(len(y))
    for day in np.unique(tags):
        test = tags == day
        pred[test] = ridge(x, y, ~test, test)[0]
    return pred


def by_date(values, tags):
    return {str(tag): values[tags == tag].mean().item() for tag in np.unique(tags)}


def average(values, tags):
    return np.mean(list(by_date(values, tags).values()))


def rotate(events, x, y, tags, base_err, observed):
    # Keep local order. A singleton has only the identity shift.
    groups = defaultdict(list)
    for i, e in enumerate(events):
        groups[e.tag, e.current.rec].append(i)
    runs = []
    for group in groups.values():
        for j, i in enumerate(group):
            if j == 0 or events[i].cutoff - events[group[j - 1]].cutoff > 60 * T:
                runs.append([])
            runs[-1].append(i)
    mobile = [np.array(run) for run in runs if np.ptp(x[run, -1]) > 0]
    rng = np.random.default_rng(20261220)
    shifted = x.copy()
    scores = []
    for _ in range(999):
        for run in mobile:
            shifted[run, -1] = np.roll(x[run, -1], rng.integers(len(run)))
        scores.append(average(base_err - abs(y - folds(shifted, y, tags)), tags))
    hits = 1 + sum(s >= observed - 1e-12 for s in scores)
    print(
        f"rotations {len(runs)} runs, {len(mobile)} variable ({sum(map(len,mobile))} cases),"
        f" mean {np.mean(scores):.6f}, tail {hits}/1000"
    )


def report(events, details, transfer=False):
    tag = np.array([e.tag for e in events])
    cue = np.array([e.cue for e in events])
    y = np.array([e.turn for e in events])
    base = np.array([e.baseline for e in events])
    plus = np.column_stack((base, cue))
    train = tag != TRANSFER
    test = ~train if transfer else train
    if not test.any():
        raise ValueError("No eligible forecasts")
    selected = [e for e, keep in zip(events, test) if keep]
    records = {e.current.rec for e in selected}
    rows = {c.row for e in selected for c in (e.current, e.previous)}
    print("distinct REC", len(records), "distinct rows", len(rows))
    days, target = tag[test], y[test]
    p0, p1 = (folds(x, y, tag, transfer) for x in (base, plus))
    err0, err1 = abs(target - p0), abs(target - p1)
    gain = err0 - err1
    obs = average(gain, days)
    print("tag n over_0.20 baseline plus saving better worse tied")
    for day in [*np.unique(days), "all"]:
        m = days == day if day != "all" else np.ones(len(days), dtype=bool)
        wins, losses = (sum(sign * gain[m] > 1e-9) for sign in (1, -1))
        print(
            day,
            sum(m),
            sum(cue[test][m] > 0.2),
            *(f"{average(v[m], days[m]):.6f}" for v in (err0, err1, gain)),
            wins,
            losses,
            sum(m) - wins - losses,
        )
    if details:
        print("tag row prior cue_ms prior_degrees actual base plus err_base err_plus")
        for i, e in enumerate(selected):
            print(
                e.tag,
                e.current.row,
                e.previous.row,
                f"{e.cue:.7f}",
                *(f"{v:.9f}" for v in (e.before, target[i], p0[i], p1[i], err0[i], err1[i])),
            )
    if transfer:
        return
    print(f"full log1p slope per ms {ridge(plus, y, train, train)[1]:.6f}")
    effects = np.array(list(by_date(gain, days).values()))
    flips = [np.mean(sign * effects) for sign in product([-1, 1], repeat=len(effects))]
    print("date sign reversals at least observed", sum(s >= obs - 1e-12 for s in flips), "/", len(flips))
    deletions = []
    for day in np.unique(days):
        m = days != day
        errors = [abs(y[m] - folds(x[m], y[m], days[m])) for x in (base, plus)]
        deletions.append(average(errors[0] - errors[1], days[m]))
        print(f"without {day} refit {deletions[-1]:.6f}")
    print(f"date jackknife SE {np.std(deletions)*np.sqrt(len(deletions)-1):.6f}")
    quiet = np.array([e.before <= 3 for e in events])
    if quiet.any():
        print(
            f"quiet {sum(quiet)} across {len(set(days[quiet]))} dates"
            f" saving {average(gain[quiet],days[quiet]):.6f}"
        )
    extra = np.array([[median(e.current.pulses) / T, e.current.role != e.previous.role] for e in events])
    for name, x, outcome in (
        ("earlier", np.array([e.placebo for e in events]), np.array([e.before for e in events])),
        ("extra", np.column_stack((base, extra)), y),
    ):
        errors = [abs(outcome - folds(z, outcome, days)) for z in (x, np.column_stack((x, cue)))]
        print(name, *(f"{average(v, days):.6f}" for v in (*errors, errors[0] - errors[1])))
    rotate(events, plus, y, days, err0, obs)
    return p0, p1


def challenges(root, events, details, base, augmented):
    """Post-development source screens and same-recording pairs. No retuning."""
    tags = np.array([e.tag for e in events])
    y = np.array([e.turn for e in events])
    error, augmented_error = abs(y - base), abs(y - augmented)
    # Include other recorders only to remove potential same-day duplicates.
    other = ("106b", "114a", "119b", "078b", "078c", "090a")
    calls = read_calls(checked(root, S19A), DEVELOP + other)
    isolated, distinct, unique = [], [], []
    for e in events:
        local = calls[e.tag]
        isolated.append(
            not any(
                c.row != r.row and r.t - 100 * MS <= t <= r.marks[2] + 50 * MS
                for r in (e.current, e.previous)
                for c in local
                for t in c.marks
            )
        )
        focal = [
            c
            for c in local
            if c.role == 1
            and e.previous.t - 60 * T <= c.t < e.previous.t
            and c.usable()
            and c.marks[2] + 50 * MS <= e.previous.t
        ]
        distinct.append(
            bool(focal)
            and all(
                abs(median(focal[-1].pulses) - median(c.pulses)) > T // 5 for c in (e.current, e.previous)
            )
        )
        unique.append(
            not any(
                similar(r, c)
                for tag in other
                if tag[:3] == e.tag[:3]
                for c in calls[tag]
                for r in (e.current, e.previous)
            )
        )
    for name, mask in (
        ("isolated", isolated),
        ("separated", distinct),
        ("both", np.logical_and(isolated, distinct)),
        ("no lookalike", unique),
    ):
        idx = np.array(mask)
        if idx.any():
            print(
                name,
                sum(idx),
                "dates",
                len(set(tags[idx])),
                "large",
                sum(e.cue > 0.2 for e, keep in zip(events, mask) if keep),
                *(f"{average(v[idx], tags[idx]):.6f}" for v in (error, augmented_error)),
            )

    matched_pairs(events, tags, base, y, details)
    alignment(root)
    diagnostics(root, events, tags, y, error)


def matched_pairs(events, tags, base, y, details):
    """Match large and small contrasts without seeing either outcome."""
    ids = [{e.current.row, e.previous.row} for e in events]
    candidates = []
    for i, a in enumerate(events):
        if a.cue <= 0.2:
            continue
        for j, b in enumerate(events):
            if b.cue > 0.2 or a.current.rec != b.current.rec or not ids[i].isdisjoint(ids[j]):
                continue
            dt = abs(a.cutoff - b.cutoff)
            gap = abs(base[i] - base[j])
            if dt <= 60 * T and gap <= 1:
                candidates.append((gap, dt, a.current.row, b.current.row, i, j))
    used = set()
    counts = defaultdict(lambda: np.zeros(3, dtype=int))
    for _, _, hi, lo, i, j in sorted(candidates):
        if used.intersection(ids[i] | ids[j]):
            continue
        used.update(ids[i] | ids[j])
        diff = y[i] - y[j]
        adjusted = diff - (base[i] - base[j])
        counts[tags[i]] += [1, diff > 0, adjusted > 0]
        if details:
            print("pair", tags[i], hi, lo, f"{diff:.6f}", f"{adjusted:.6f}")
    for tag in sorted(counts):
        print("pairs, larger turn, larger residual", tag, *counts[tag])


def alignment(root):
    """Check tag time zero against the two published onset readings."""
    for k, r in (("061b", 932), ("085a", 1784)):
        c = next(c for c in read_calls(checked(root, S01), [k])[k] if c.row == r)
        path = checked(root, f"S06/sw15_{k}prh10.mat")
        mat = loadmat(path, squeeze_me=True, variable_names=["p", "pitch"])
        i = round(c.t / STEP)
        p = mat["p"]
        print(
            "F02 row, index, depth, pitch, changes at 20/30 s",
            r,
            i,
            f"{p[i]:.2f} {np.degrees(mat['pitch'][i]):.1f}",
            *(f"{p[i+dt]-p[i]:.2f}" for dt in (200, 300)),
        )


def diagnostics(root, events, tags, y, error):
    """Post-transfer diagnostics on the seven development dates only."""
    wearer = {}
    with checked(root, S19A).open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["Tag"][2:]
            if tag in DEVELOP and float(r["Focal"]) == 1:
                if wearer.setdefault(tag, r["IDN"]) != r["IDN"] or r["IDN"] in ("", "0"):
                    raise ValueError(f"Uncertain wearer for {tag}")
    groups = np.array([wearer[t] for t in tags])
    x = np.array([e.baseline for e in events])
    plus = np.column_stack((x, [e.cue for e in events]))
    print(
        "hold out wearer",
        len(set(groups)),
        "groups",
        *(f"{average(abs(y-folds(z, y, groups)), tags):.6f}" for z in (x, plus)),
    )
    without = abs(y - folds(x[:, 6:], y, tags))
    savings = by_date(without - error, tags)
    print(
        f"without earlier movement {average(without, tags):.6f}",
        "savings from including movement by date",
        {k: round(v, 6) for k, v in savings.items()},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--events", action="store_true", help="print predictions and absolute errors")
    parser.add_argument("--transfer", action="store_true", help="also score 12 April 2016")
    args = parser.parse_args()
    root = args.inputs
    calls = read_calls(checked(root, S19A), DEVELOP)
    other = read_calls(checked(root, S01), DEVELOP)
    events = [e for tag in DEVELOP for e in cases(root, tag, calls[tag], other[tag])]
    development = report(events, args.events)
    challenges(root, events, args.events, *development)
    if args.transfer:
        print("Transfer")
        new = read_calls(checked(root, S19A), [TRANSFER])
        hold = cases(root, TRANSFER, new[TRANSFER], None)
        report(events + hold, args.events, transfer=True)


if __name__ == "__main__":
    main()
