"""T-32. Forecast absolute roll displacement from changes in opening shape."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SEC = 1_000_000  # microseconds
DEV = {"sw106a": "2014-04-16", "sw114b": "2014-04-24",
       "sw119a": "2014-04-29", "sw061b": "2015-03-02"}
TEST = {"sw078a": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31"}
FLAGS = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
         "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}  # W02
MANIFEST = Path(__file__).with_name("inputs.sha256")
HASHES = {name: h for h, name in (line.split() for line in MANIFEST.read_text().splitlines())}
RETAGGED = "S14/dswp-2014-2016-retagged-maor-2025.csv"
HASHES[RETAGGED] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Different release of {name}")
    return path


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def gaps(self):
        return tuple(b-a for a, b in pairwise(self.marks[:4]))


def read_calls(root, tags):
    groups = defaultdict(list)
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag in tags:
                intervals = [float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
                if any(g <= 0 for g in intervals):
                    raise ValueError(f"Unordered marks at row {row}")
                # Row 1671 has sub-microsecond intervals. Keep tied marks for screening.
                gaps = [round(g*SEC) for g in intervals]
                marks = tuple(accumulate(gaps, initial=round(float(r["TsTo"])*SEC)))
                groups[tag].append(Call(row, r["REC"], int(r["Whale"]), marks))
    return groups


def ambiguity(pair, calls, deadline):
    """Check all rows on the tag, including other REC labels. Only use visible marks."""
    for a in pair:
        stop = min(max(a.marks[3]+2000, a.start+SEC), deadline)
        for b in calls:
            if a == b or b.start > stop or b.marks[-1] < a.start-SEC:
                continue
            if any(abs(x-y) <= 2000 for y in b.marks if y <= deadline for x in a.marks[:4]):
                return "collision"
            if b.role == 1:
                if any(a.start-100_000 <= y <= a.marks[3] for y in b.marks):
                    return "wearer_active"
                if (abs(a.start-b.start) <= SEC and len(b.marks) >= 4 and b.marks[3] <= deadline
                        and all(abs(x-y) <= 2000 for x, y in zip(a.gaps, b.gaps))):
                    return "possible_copy"
    return None


def candidates(calls, count):
    last = {}
    for a in sorted(calls, key=lambda c: (c.start, c.row)):
        if a.role == 1:
            continue
        count["incoming"] += 1
        key = (a.rec, a.role)
        b = last.get(key)
        last[key] = a
        if not b or a.start-b.start > 16*SEC:
            count["no_prior"] += 1
        elif any(len(c.marks) < 4 or min(c.gaps) < 15000 or max(c.gaps) > 500000
                 for c in (b, a)):
            count["opening"] += 1
        elif b.marks[3] >= a.start:
            count["prior_unfinished"] += 1
        else:
            reason = ambiguity((b, a), calls, a.marks[3])
            if reason:
                count[reason] += 1
            else:
                yield a.marks[3], a.row, b, a


def shape(c):
    return np.array(c.gaps) / sum(c.gaps)


def context(b, a, calls):
    nearby = [c for c in calls if a.start-16*SEC <= c.start < a.start]
    own = sum(c.role == 1 for c in nearby)
    return [(a.start-b.start)/SEC, sum(b.gaps)/SEC, sum(a.gaps)/SEC,
            own, len(nearby)-own, abs(shape(a)-shape(b)).sum()/2]


def isolated(b, a, calls):
    deadline = a.marks[3]
    for c in calls:
        if c.start > deadline or c.marks[-1] < b.start-SEC:
            continue
        if c.role not in (1, a.role) and any(b.start <= t <= deadline for t in c.marks):
            return False
        for opening in (b, a):
            if c == opening:
                continue
            if any(opening.start <= t <= opening.marks[3] for t in c.marks):
                return False
            if (abs(c.start-opening.start) <= SEC and len(c.marks) >= 4
                    and c.marks[3] <= deadline
                    and all(abs(x-y) <= 2000 for x, y in zip(c.gaps, opening.gaps))):
                return False
    return True


def circular(x, i):
    return np.angle(np.exp(1j*x[i-4:i+1]).mean())


def arc(x, i, j):
    return abs(np.degrees(np.angle(np.exp(1j*(circular(x, i)-circular(x, j))))))


@dataclass
class Case:
    day: str
    prior: int
    cue: Call
    features: list
    roll: float
    isolated: bool
    recent: float


def collect(root, tags):
    by_tag = read_calls(root, tags)
    cases = []
    for tag, day in tags.items():
        name = f"S06/sw{day[2:4]}_{tag[2:]}prh10.mat"
        fields = ["p", "pitch", "head", "roll"]
        m = loadmat(checked(root, name), variable_names=fields+["fs", "Aw"], squeeze_me=True)
        if m["fs"] != 10:
            raise ValueError(f"Expected 10 Hz on {tag}")
        data = np.vstack([m[k] for k in fields])
        if tag in FLAGS:
            data = data[:, :10*(FLAGS[tag]-30)]
        p, pitch, head, roll = data
        calls = by_tag[tag]
        count = Counter(codas=len(calls), clicks=sum(len(c.marks) for c in calls))
        last = -6*SEC
        for t, _, b, a in sorted(candidates(calls, count)):
            i = t*10//SEC
            j = a.start*10//SEC-10
            if j < 104 or i >= len(p) or not np.isfinite(data[:, j-104:i+1]).all():
                count["past_coverage"] += 1
                continue
            tilt = np.degrees(pitch[i-4:i+1].mean())
            if abs(tilt) > 60:
                count["steep"] += 1
                continue
            if t-last < 6*SEC:
                count["spacing"] += 1
                continue
            last = t
            count["issued"] += 1
            angle = circular(roll, i)
            depth = p[i-4:i+1].mean()
            motion = [depth, tilt, np.sin(angle), np.cos(angle), depth-p[i-54:i-49].mean(),
                      arc(head, i, i-50), arc(roll, i, i-50),
                      arc(roll, j-50, j-100), arc(roll, j, j-50)]
            features = motion + context(b, a, calls)
            alone = isolated(b, a, calls)
            recent = arc(roll, j, i)
            if i+55 >= len(p) or not np.isfinite(data[:, i+1:i+56]).all():
                count["missing"] += 1
                print("missing", tag, b.row, a.row)
                continue
            window = slice(j-104, i+56)
            acc = m["Aw"][window]
            reconstructed = np.arctan2(acc[:, 1], acc[:, 2])
            if not np.allclose(roll[window], reconstructed, rtol=0, atol=1e-8):
                raise ValueError(f"Check roll units at row {a.row}")
            cases.append(Case(day, b.row, a, features, arc(roll, i+5, i+55), alone, recent))
            count["scored"] += 1
        print(day, tag, dict(count))
    return cases


def audit(root, rows, tags):
    """Compare explicit focal flags after scoring. Do not change selection."""
    original = {c.row: c for calls in read_calls(root, tags).values() for c in calls}
    other = defaultdict(list)
    with checked(root, RETAGGED).open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in tags and int(r["nClicks"]) >= 4:
                gaps = [round(float(r[f"ICI{k}"])*SEC) for k in (1, 2, 3)]
                other[r["Tag"], round(float(r["TsTo"])*10000)].append((gaps, r["Focal"]))
    for stage, dates in (("development", DEV), ("transfer", TEST)):
        ids = {n for r in rows if r.day in dates.values() for n in (r.prior, r.cue.row)}
        if not ids:
            continue
        counts = Counter()
        for n in sorted(ids):
            c = original[n]
            nearby = other[c.rec[:6], round(c.start/100)]
            hits = [flag for gaps, flag in nearby
                    if all(abs(x-y) <= 2 for x, y in zip(c.gaps, gaps))]
            if hits != ["0.0"]:
                print("check S01 row", n, "S14 flags", hits, "same-start candidates", len(nearby))
            counts["nonfocal" if hits == ["0.0"] else "unresolved"] += 1
        print(stage, "distinct openings", len(ids), dict(counts))


def ridge(train, y, test):
    center, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale < 1e-12] = np.inf
    z = (train-center)/scale
    slope = np.linalg.solve(z.T @ z + 10*np.eye(z.shape[1]), z.T @ (y-y.mean()))
    return (y.mean() + ((test-center)/scale) @ slope).clip(0, 180), slope[-1]


def score(x, y, days, transfer):
    use = np.isin(days, list(TEST.values())) if transfer else np.ones(len(days), bool)
    dates = sorted(set(days[use].tolist()))
    pred = np.empty((len(y), 2))
    slopes = {}
    for day in (["transfer"] if transfer else dates):
        test = use if transfer else days == day
        for k, data in enumerate((x[:, :-1], x)):
            pred[test, k], slope = ridge(data[~test], y[~test], data[test])
        slopes[day] = float(slope)
    errors = abs(pred[use]-y[use, None])
    means = {d: errors[days[use] == d].mean(axis=0) for d in dates}
    return pred[use], means, slopes


def gain(means):
    base, plus = np.mean(list(means.values()), axis=0)
    return base-plus


def rotations(rows, x, y, days, transfer, observed):
    blocks = defaultdict(list)
    for i, row in enumerate(rows):
        if not transfer or row.day in TEST.values():
            blocks[row.cue.rec, row.cue.role].append(i)
    varying = [idx for idx in blocks.values() if np.ptp(x[idx, -1]) > 0]
    rng = np.random.default_rng(20261220)
    null = []
    shifted = x.copy()
    for _ in range(999):
        for idx in varying:
            shifted[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        null.append(gain(score(shifted, y, days, transfer)[1]))
    tail = (1+sum(g >= observed-1e-10 for g in null))/1000
    print(f"rotation blocks={len(varying)} rows={sum(map(len, varying))} "
          f"mean_gain={np.mean(null):+.6f} tail={tail:.3f}")


def report(rows, transfer, label, details, primary=False):
    print(label, "transfer" if transfer else "development")
    x = np.array([r.features for r in rows])
    y = np.array([r.roll for r in rows])
    days = np.array([r.day for r in rows])
    sample = [r for r in rows if not transfer or r.day in TEST.values()]
    if not sample or len(set(days) & set(DEV.values())) < 2:
        print("Insufficient dates")
        return
    pred, means, slopes = score(x, y, days, transfer)
    for d, (base, plus) in means.items():
        group = [r for r in sample if r.day == d]
        high = sum(r.features[-1] >= .10 for r in group)
        print(f"{d} n={len(group)} large={high} MAE={base:.6f} -> {plus:.6f} "
              f"gain={base-plus:+.6f}")
        alt = score(x, np.where(days == d, 180-y, y), days, transfer)[0]
        on_day = np.array([r.day == d for r in sample])
        if not np.array_equal(pred[on_day], alt[on_day]):
            raise ValueError("Held-out labels affect predictions")
    base, plus = np.mean(list(means.values()), axis=0)
    print(f"date mean n={len(sample)} MAE={base:.6f} -> {plus:.6f} gain={base-plus:+.6f}")
    print("slopes", {d: round(s, 6) for d, s in slopes.items()})
    errors = abs(pred-np.array([r.roll for r in sample])[:, None])
    print("pooled MAE", *(f"{e:.6f}" for e in errors.mean(axis=0)))
    print("smaller / equal / larger error", *(int(np.sum(op(errors[:, 1], errors[:, 0])))
                                              for op in (np.less, np.equal, np.greater)))
    if details:
        print("case rec role prior row change pre_deg actual baseline augmented err_base err_aug "
              "isolated recent_deg")
        for r, (a, b), (e, f) in zip(sample, pred, errors):
            vals = [r.features[-1], r.features[8], r.roll, a, b, e, f]
            print("case", r.cue.rec, r.cue.role, r.prior, r.cue.row,
                  *(f"{v:.10f}" for v in vals), int(r.isolated), f"{r.recent:.6f}")
    if not primary:
        return
    for large in (False, True):
        group = [r for r in sample if (r.features[-1] >= .10) == large]
        if group:
            print("large" if large else "small", len(group),
                  f"mean pre={np.mean([r.features[8] for r in group]):.4f} "
                  f"post={np.mean([r.roll for r in group]):.4f}")
    for d in means:
        keep = days != d
        reduced = score(x[keep], y[keep], days[keep], transfer)[1]
        print(f"without {d} gain={gain(reduced):+.6f}")
    rotations(rows, x, y, days, transfer, base-plus)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audit", action="store_true", help="compare S14 focal flags after scoring")
    args = parser.parse_args()
    tags = DEV | TEST if args.transfer else DEV
    rows = collect(args.root, tags)
    report(rows, args.transfer, "primary", args.details, primary=True)
    report([r for r in rows if r.features[8] <= 5], args.transfer, "stable", args.details)
    report([r for r in rows if r.isolated], args.transfer, "isolated", args.details)
    report([r for r in rows if r.features[8] <= 5 and r.recent <= 5],
           args.transfer, "still through decision", args.details)
    if args.audit:
        audit(args.root, rows, tags)
