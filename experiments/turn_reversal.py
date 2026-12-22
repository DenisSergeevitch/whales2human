"""T-103. Will the wearer's next change of heading oppose its previous turn?

The reader adapts PR 96 to three-click prefixes. See turn-reversal-plan.md.
"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from math import ceil, floor, isfinite, log
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

# One deployment per date. W02 flags in seconds, or file end if unflagged.
DEV = {"14_106a": 30655, "14_114b": 23390, "14_119b": 31620,
       "15_061b": 26830, "15_078a": 35600, "15_085a": 34260, "15_090b": 32485}
TEST = {"16_103a": None}
CSV_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TEST_SHA = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
TOL = .002 + 1e-10  # inclusive, allow for timestamp subtraction


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected checksum for {path.name}")


@dataclass
class Mark:
    row: int
    focal: bool
    clicks: list
    gaps: list
    ipi: float | None
    count: int

    @property
    def start(self):
        return self.clicks[0]


def read_marks(path, tags):
    verify(path, CSV_SHA)
    marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            if r["Tag"] not in tags:
                continue
            focal = float(r["Focal"])
            if not ((focal == 0 and int(r["Whale"]) > 1) or
                    (focal == 1 and int(r["Whale"]) == 1)):
                raise ValueError(f"Check role on row {row}")
            count = int(r["nClicks"])
            gaps = []
            for k in range(1, min(count, 41)):
                gap = float(r[f"ICI{k}"] or "nan")
                if not isfinite(gap) or gap <= 0:
                    break  # subsequent arrivals cannot be located
                gaps.append(gap)
            clicks = list(accumulate(gaps, initial=float(r["TsTo"])))
            ipis = [float(r[f"IPI{k}"] or "nan") for k in range(1, 4)]
            valid = [v for v in ipis if 0 < v < 10]
            ipi = median(valid) if len(clicks) >= 3 and len(valid) >= 3 else None
            marks[r["Tag"]].append(Mark(row, bool(focal), clicks, gaps, ipi, count))
    return marks


@dataclass
class Forecast:
    tag: str
    row: int
    tick: int
    steps: tuple
    future: float
    features: list
    distinct: bool
    continuing: bool
    before: bool

    @property
    def reversal(self):
        return self.future <= -3


def change(a, b):
    """Signed shortest step in degrees between circular mean vectors."""
    return np.angle(b * a.conjugate(), deg=True)


def steps(head, i):
    def h(k):
        return np.exp(1j * head[i+k-5:i+k]).mean()

    current = h(0)
    return change(h(-40), h(-20)), change(h(-20), current), change(h(-10), current)


def select(tag, marks, sensors, details):
    head, roll, pitch, depth = sensors
    arrival = sorted((t, a.row) for a in marks for t in a.clicks)
    times = [t for t, _ in arrival]
    focal = sorted((a.clicks[2], a.ipi) for a in marks if a.focal and a.ipi is not None)
    incoming = [a for a in marks if not a.focal]
    rejected = {}
    queue = []
    for a in incoming:
        if len(a.clicks) < 3:
            rejected[a.row] = "short" if a.count < 3 else "invalid"
        else:
            queue.append((ceil(10*a.clicks[2] + .2 - 1e-9), a.row, a))

    def collision(t, row, issue):
        lo = bisect_left(times, t-TOL)
        hi = bisect_right(times, min(issue, t+TOL))
        return any(other != row for _, other in arrival[lo:hi])

    out = []
    for i, row, a in sorted(queue):
        if any(collision(t, row, i/10) for t in a.clicks[:3]):
            rejected[row] = "collision"
        elif any(a.start-1 <= b.start < a.start and len(b.clicks) >= 3
                 and b.clicks[2] <= i/10 and all(abs(x-y) <= TOL
                 for x, y in zip(a.gaps[:2], b.gaps[:2])) for b in marks):
            rejected[row] = "echo"
        elif i < 45 or not np.isfinite(sensors[:, i-45:i]).all():
            rejected[row] = "history"
        elif i+40 > len(head) or not np.isfinite(sensors[:, i:i+40]).all():
            rejected[row] = "followup"
        elif abs(pitch[i-45:i]).max() > np.pi/3:
            rejected[row] = "steep"
        else:
            first, second, recent = steps(head, i)
            if min(abs(first), abs(second)) < 1 or first*second <= 0:
                rejected[row] = "no_turn"
            elif out and i - out[-1].tick < 40:
                rejected[row] = "spacing"
            else:
                direction = np.sign(second)
                activity = Counter(b.focal for b in marks if a.start-10 <= b.start < a.start)
                cue = np.clip(log(a.gaps[0]/a.gaps[1]), -1, 1)
                features = [abs(first), abs(second), direction*np.sin(roll[i-5:i]).mean(),
                            np.degrees(pitch[i-5:i].mean()), depth[i-1], depth[i-1]-depth[i-41],
                            activity[True], activity[False], log(a.gaps[0]), cue]
                refs = [v for end, v in focal if end < a.start][-5:]
                distinct = (len(refs) == 5 and a.ipi is not None
                            and abs(a.ipi-median(refs)) > .10 + 1e-10)
                # Only the target uses post-issue heading.
                now = np.exp(1j*head[i-5:i]).mean()
                later = np.exp(1j*head[i+35:i+40]).mean()
                future = direction * change(now, later)
                # Post-score guard: was the same turn visible before click one?
                k = floor(10*a.start)
                before = (k >= 45 and abs(pitch[k-45:k]).max() <= np.pi/3 and
                          all(direction*d >= 1 for d in steps(head, k)[:2]))
                out.append(Forecast(tag, row, i, (first, second), future, features,
                                    distinct, direction*recent > 0, before))
    assert len(incoming) == len(out) + len(rejected)
    print(tag, "marks", len(marks), "truncated", sum(len(a.clicks) < a.count for a in marks),
          "incoming", len(incoming), "excluded", dict(Counter(rejected.values())), "kept", len(out))
    if details:
        for row, reason in sorted(rejected.items()):
            print("exclude", tag, row, reason)
    return out


def load(args, files):
    manifest = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
    hashes = {name: sha for sha, name in map(str.split, manifest.splitlines())}
    hashes["S06/sw16_103aprh10.mat"] = TEST_SHA
    marks = read_marks(args.calls, {"sw"+key[3:] for key in files})
    cases = []
    for key, flag in files.items():
        tag = "sw" + key[3:]
        path = args.tags / f"sw{key}prh10.mat"
        verify(path, hashes["S06/" + path.name])
        fields = ["head", "roll", "pitch", "p"]
        data = loadmat(path, squeeze_me=True, variable_names=["fs"] + fields)
        if data["fs"] != 10:
            raise ValueError(f"{tag}: expected 10 Hz")
        stop = None if flag is None else 10*(flag-30)
        sensors = np.stack([data[k][:stop] for k in fields])
        cases.extend(select(tag, marks[tag], sensors, args.details))
    return cases


def fit(x, y, test):
    """Newton steps on penalized log loss. Intercept is unpenalized."""
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = np.column_stack((np.ones(len(x)), (x-center)/scale))
    penalty = np.diag([0.] + [10.]*x.shape[1])
    beta = np.zeros(z.shape[1])
    for _ in range(50):
        p = expit(z @ beta)
        grad = z.T @ (p-y) + penalty @ beta
        if np.max(abs(grad)) < 1e-8:
            break
        hessian = (z.T * (p*(1-p))) @ z + penalty
        beta -= np.linalg.solve(hessian, grad)
    else:
        raise ArithmeticError("Logistic fit failed to converge")
    return expit(beta[0] + ((test-center)/scale) @ beta[1:]), beta[-1]/scale[-1]


def arrays(cases):
    return np.array([c.features for c in cases]), np.array([float(c.reversal) for c in cases])


def groups(cases):
    tags = np.array([c.tag for c in cases])
    return {tag: np.flatnonzero(tags == tag) for tag in dict.fromkeys(tags)}


def crossfit(x, y, dates):
    pred = np.empty(len(y))
    for idx in dates.values():
        tr = np.ones(len(y), dtype=bool)
        tr[idx] = False
        pred[idx], _ = fit(x[tr], y[tr], x[idx])
    return pred


def score(label, cases, base, cue, details=False):
    x, y = arrays(cases)
    losses = np.column_stack(((base-y)**2, (cue-y)**2))
    worse = losses[:, 1] > losses[:, 0]
    dates = groups(cases)

    def show(name, keep):
        idx = np.flatnonzero(keep)
        if not len(idx):
            print(name, "empty")
            return
        subsets = [g[keep[g]] for g in dates.values()]
        by_day = np.array([losses[g].mean(axis=0) for g in subsets if len(g)])
        a, b = by_day.mean(axis=0)
        z = x[idx, -1]
        print(f"{name} dates={len(by_day)} n={len(idx)} reversed={int(y[idx].sum())} "
              f"shorter/longer={(z>0).sum()}/{(z<0).sum()} worse={worse[idx].sum()} "
              f"Brier={a:.8f} vs {b:.8f} gain={1-b/a:+.3%}")
        return by_day

    for tag in dates:
        show(tag, np.array([c.tag == tag for c in cases]))
    main = show(label, np.ones(len(y), dtype=bool))
    show("continuing", np.array([c.continuing for c in cases]))
    show("distinct", np.array([c.distinct for c in cases]))
    if label == "development":
        before = np.array([c.before for c in cases])
        show("before click one", before)
        for tag, idx in dates.items():
            if before[idx].any():
                show("before " + tag, before & np.array([c.tag == tag for c in cases]))
    if details:
        print("tag,row,tick,step1,step2,signed_future,reversal,cue,continuing,distinct,base,with_cue,worse")
        for j, c in enumerate(cases):
            a, b = c.steps
            print(f"{c.tag},{c.row},{c.tick},{a:.9f},{b:.9f},{c.future:.9f},{int(c.reversal)},"
                  f"{x[j,-1]:.9f},{int(c.continuing)},{int(c.distinct)},"
                  f"{base[j]:.12f},{cue[j]:.12f},{int(worse[j])}")
    return main


def develop(cases, details):
    dates = groups(cases)
    x, y = arrays(cases)
    cue = crossfit(x, y, dates)
    loss = score("development", cases, crossfit(x[:, :-1], y, dates), cue, details)
    diff = loss[:, 0] - loss[:, 1]
    signs = np.array(list(product((-1, 1), repeat=len(diff))))
    print("date flips >= observed", np.sum(signs @ diff >= diff.sum()-1e-12), "of", len(signs))
    print(f"cue slope={fit(x, y, x)[1]:+.8f}")
    largest = max(dates, key=lambda tag: len(dates[tag]))
    subset = [c for c in cases if c.tag != largest]
    sx, sy = arrays(subset)
    sd = groups(subset)
    score("refit without " + largest, subset, crossfit(sx[:, :-1], sy, sd), crossfit(sx, sy, sd))

    # Development diagnostics added after seeing the one-case day.
    smallest = min(dates, key=lambda tag: len(dates[tag]))
    subset = [c for c in cases if c.tag != smallest]
    sx, sy = arrays(subset)
    sd = groups(subset)
    score("refit without " + smallest, subset, crossfit(sx[:, :-1], sy, sd), crossfit(sx, sy, sd))
    a, b = np.average(loss, axis=0, weights=[len(idx) for idx in dates.values()])
    print(f"case-weighted Brier={a:.8f} vs {b:.8f} gain={1-b/a:+.3%}")
    for pos, idx in enumerate(dates.values()):
        if len(idx) == 1:
            j = idx[0]
            print(f"single row={cases[j].row} share of summed date gains={diff[pos]/diff.sum():.3%}")

    rng = np.random.default_rng(0)
    shifted = x.copy()
    null = []
    before = np.array([c.before for c in cases])
    strata = [idx[before[idx]] for idx in dates.values() if before[idx].any()]

    def restricted(error):
        return np.mean([error[idx].mean() for idx in strata])

    observed = restricted((cue-y)**2)
    restricted_null = []
    for _ in range(999):
        for idx in dates.values():
            shifted[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        err = (crossfit(shifted, y, dates)-y)**2
        null.append(np.mean([err[idx].mean() for idx in dates.values()]))
        restricted_null.append(restricted(err))
    print(f"rotation mean={np.mean(null):.8f}, as good or better",
          np.sum(np.array(null) <= loss[:, 1].mean()+1e-12), "of", len(null))
    print("before: same rotations as good or better",
          np.sum(np.array(restricted_null) <= observed+1e-12), "of", len(null))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calls", type=Path)
    parser.add_argument("tags", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    dev = load(args, DEV)
    develop(dev, args.details)
    if args.transfer:
        test = load(args, TEST)
        if test:
            x, y = arrays(dev)
            z, _ = arrays(test)
            score("transfer", test, fit(x[:, :-1], y, z[:, :-1])[0], fit(x, y, z)[0], args.details)
        else:
            print("transfer: no eligible cases")
