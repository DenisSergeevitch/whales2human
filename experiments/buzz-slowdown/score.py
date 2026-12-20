"""T-402. Predict the end of B's current buzz at age five seconds."""
import argparse
import csv
import hashlib
import io
import warnings
import zipfile
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from math import log, log1p
from pathlib import Path

import numpy as np
import rdata
from scipy.io import loadmat
from scipy.special import expit

# Recording origins in seconds since midnight and joint windows as in T-246.
ORIGIN = {"199a": 39947, "199b": 45795, "199c": 53832,
          "182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
WINDOW = {"199": (53832, 94395), "182": (62236, 108052), "186": (83333, 128792)}
FILES = {
    "sheet.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "oldclicks.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "clicks.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
    "mtab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}
BETA = log(1.5)
NS = 10**9


def checked(folder, name):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(f"Check original bytes for {name}")
    return path


@dataclass(frozen=True)
class Mark:
    key: str
    tag: str
    start: int  # ms since midnight
    width: int  # audited duration, ms


@dataclass(frozen=True)
class Prefix:
    x: float
    z: tuple  # past movement and click activity, excludes x
    n: int
    clipped: int


@dataclass(frozen=True)
class Case:
    b: Mark
    a: Mark
    bp: Prefix
    ap: Prefix
    lag: int  # B onset minus end of A prefix, ms

    def features(self, model):
        v = self.bp.z + (() if model == "without_B_x" else (self.bp.x,))
        if model == "own":
            return v
        # A's mark is censored at the last allowed observation, B onset - 60 s.
        seconds = min(self.a.width, self.lag + 5000 - 60000) / 1000
        return v + self.ap.z + (log(self.lag / 1000), log(seconds),
                                abs(self.bp.z[0] - self.ap.z[0]))


def minutes(path, tags):
    # Decode tables without executing R. Retain numeric POSIX seconds.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(path)["mtab"]
    out = {}
    for full, tag in tags.items():
        h = m.loc[m.Tag_ID == full].sort_values("sfromtot")
        t = h.sfromtot.to_numpy(float)
        origin = h.Start_UTC.to_numpy(float) - t
        if not len(t) or not np.allclose(origin % 86400, ORIGIN[tag], rtol=0, atol=.001):
            raise ValueError(f"Clock origin for {tag}")
        ms = np.rint((t + ORIGIN[tag]) * 1000).astype(int)
        fields = ["depth_first", "pitch_mean", "fl_rate", "RC_prop", "BUZZ_prop", "nBUZZ"]
        if not np.all(np.diff(ms) == 60000):
            raise ValueError(f"Discontinuous minutes for {tag}")
        out[tag] = ms, h[fields].to_numpy(float, na_value=np.nan)
    return out


def movement(record, start):
    times, m = record
    i = bisect_right(times, start) - 1
    if i < 2:
        return None
    d0, d1, d2 = m[i-2:i+1, 0]
    # At i only the initial pressure is available. All aggregates end by i.
    z = (d2, d2-d1, d1-d0, (start-times[i]) / 1000, *m[i-1, 1:5], sum(m[i-2:i, 5]))
    return z if np.isfinite(z).all() else None


def clicks(folder, tags):
    out = {}
    for name in ("oldclicks.zip", "clicks.zip"):
        wanted = [(k, tag) for k, tag in tags.items() if (tag[:3] == "199") == (name == "oldclicks.zip")]
        if not wanted:
            continue
        with zipfile.ZipFile(checked(folder, name)) as book:
            for full, tag in wanted:
                f = io.BytesIO(book.read(f"C_table_{full}.mat"))
                a = loadmat(f, squeeze_me=True, variable_names=["sfromtot", "clipped"])
                t = np.rint(a["sfromtot"] * NS).astype(np.int64)
                c = a["clipped"]
                if not (np.all(np.isfinite(a["sfromtot"])) and np.all(np.diff(t) > 0)
                        and t.shape == c.shape and np.isin(c, (0, 1)).all()):
                    raise ValueError(f"Ambiguous detection stream for {tag}")
                out[tag] = t + ORIGIN[tag]*NS, c
    return out


def opening(t, clip, count):
    """Fixed [0,5) prefix. Gap endpoints must both lie in the same window."""
    count["clicks"] += len(t)
    count["clipped"] += int(clip.sum())
    chunks = []
    for left in (1, 3):
        part = t[(left*NS <= t) & (t < (left+2)*NS)]
        gaps = np.diff(part)
        good = gaps[(2_000_000 <= gaps) & (gaps <= 200_000_000)]
        count["gaps"] += len(gaps)
        count["bad"] += len(gaps) - len(good)
        chunks.append(good)
    if min(map(len, chunks)) < 5:
        return "few_gaps"
    if t[-1] < 4_750_000_000:
        return "stale"
    early, late = map(np.median, chunks)
    x = float(np.clip(np.log2(late / early), -1, 1))
    activity = log1p(len(t)), log(np.median(np.concatenate(chunks))/1e6), (5*NS-t[-1])/NS
    return x, activity


def prepare(folder, days):
    tags = {("sw05_" if k.startswith("199") else "sw17_") + k: k
            for k in ORIGIN if k[:3] in days}
    sensors = minutes(checked(folder, "mtab.Rd"), tags)
    pulses = clicks(folder, tags)
    by_day = {k: [] for k in days}
    with zipfile.ZipFile(checked(folder, "sheet.zip")) as z:
        with z.open("IsojunnoMiller_2018_btab.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f)):
                if r["ind"] not in tags:
                    continue
                tag = tags[r["ind"]]
                elapsed, width = [round(1000*float(r[k])) for k in ("sfromtot", "duration")]
                m = Mark(r[""], tag, 1000*ORIGIN[tag] + elapsed, width)
                by_day[tag[:3]].append(m)
    prefixes = {}
    for day, marks in by_day.items():
        marks.sort(key=lambda m: (m.start, m.key))
        last, stats = {}, Counter()
        for m in marks:
            if m.width <= 0 or m.start < last.get(m.tag, 0) or m.key in prefixes:
                raise ValueError(f"Conflicting marks at {m.key}")
            last[m.tag] = m.start + m.width
            stats["marks"] += 1
            if m.width <= 5000:
                stats["short"] += 1
                continue
            t, c = pulses[m.tag]
            s = m.start * 1_000_000
            i, j = np.searchsorted(t, (s, s + 5*NS))
            data = opening(t[i:j]-s, c[i:j], stats)
            motion = movement(sensors[m.tag], m.start)
            if isinstance(data, str) or motion is None:
                cause = data if isinstance(data, str) else "motion"
                stats[cause] += 1
                prefixes[m.key] = cause
            else:
                x, activity = data
                prefixes[m.key] = Prefix(x, motion + activity, j-i, int(c[i:j].sum()))
                stats["usable"] += 1
        print("input", day, dict(stats))
    return by_day, prefixes, pulses


def select(marks, prefixes, day, shift=0, verbose=True):
    lo, hi = (s*1000 for s in WINDOW[day])

    def time(m):
        return m.start + (shift if m.tag.endswith("a") else 0)

    pool = [a for a in marks if a.width > 5000 and time(a) >= lo]
    rows, counts = [], Counter()
    for b in marks:
        if time(b) < lo or time(b) + 10000 > hi:
            counts["coverage"] += 1
        elif b.width <= 5000:
            counts["ended"] += 1
        elif isinstance(bp := prefixes[b.key], str):
            counts["B_"+bp] += 1
        else:
            candidates = [a for a in pool if a.tag != b.tag and
                          65000 <= time(b) - time(a) <= 605000]
            if not candidates:
                counts["no_A"] += 1
                continue
            a = max(candidates, key=time)
            if sum(time(m) == time(a) for m in candidates) > 1:
                counts["tie"] += 1
            elif isinstance(ap := prefixes[a.key], str):
                counts["A_"+ap] += 1
            else:
                rows.append(Case(b, a, bp, ap, time(b)-time(a)-5000))
                counts["scored"] += 1
    if verbose:
        print("selection", day, dict(counts))
    return rows


def design(rows, kind):
    return np.array([r.features(kind) for r in rows], float)


def targets(rows):
    return np.array([int(r.b.width <= 10000) for r in rows])


def standard(z, mean, scale):
    return np.column_stack([np.ones(len(z)), (z-mean)/scale])


def fit(train, kind):
    z = design(train, kind)
    mean, scale = z.mean(0), z.std(0)
    scale[scale < 1e-10] = 1
    x = standard(z, mean, scale)
    penalty = np.diag([0.] + [10.]*(x.shape[1]-1))
    w = np.zeros(x.shape[1])
    y = targets(train)
    for _ in range(60):
        p = expit(x @ w)
        h = (x.T * (p*(1-p))) @ x + penalty
        step = np.linalg.solve(h, x.T @ (y-p) - penalty @ w)
        w += step
        if np.max(abs(step)) < 1e-10:
            break
    else:
        raise ArithmeticError("Logistic fit did not converge")
    v = np.linalg.solve(x.T @ x + penalty, x.T @ [r.ap.x for r in train])

    def predict(rows):
        t = standard(design(rows, kind), mean, scale)
        return t @ w, np.clip(t @ v, -1, 1)
    return predict


def weights(rows):
    counts = Counter(r.b.tag for r in rows)
    return np.array([1 / (len(counts) * counts[r.b.tag]) for r in rows])


def loss(y, eta):
    return np.logaddexp(0., eta) - y*eta


def evaluate(rows, fits):
    base, q = fits["context"](rows)
    x = np.array([r.ap.x for r in rows])
    z = base + BETA * (x-q)
    y = targets(rows)
    logits = {k: fn(rows)[0] for k, fn in fits.items()}
    logits["cue"] = z
    losses = {k: loss(y, t) for k, t in logits.items()}
    return base, q, z, y, x, logits, losses


def average(rows, v, keep):
    use = [r for r, k in zip(rows, keep) if k]
    if len({r.b.tag for r in use}) != len({r.b.tag for r in rows}):
        return np.nan
    return weights(use) @ v[keep]


def rotations(rows, y, x, base, q, actual):
    # Rotate unique prefixes in the order they were made, not in order of use.
    rng = np.random.default_rng(402 + int(rows[0].b.tag[:3]))
    xs = np.empty((1999, len(rows)))
    for tag in sorted({r.a.tag for r in rows}):
        ids = [i for i, r in enumerate(rows) if r.a.tag == tag]
        pool = sorted({rows[i].a.start for i in ids})
        index = [pool.index(rows[i].a.start) for i in ids]
        values = np.empty(len(pool))
        values[index] = x[ids]
        offset = rng.integers(len(pool), size=(1999, 1))
        xs[:, ids] = values[(offset + index) % len(pool)]
    delta = (loss(y, base) - loss(y, base + BETA*(xs-q))) @ weights(rows)
    print("rotated >= actual", int(sum(delta >= actual-1e-12)), "/ 1999",
          "range95", np.quantile(delta, [.025, .975]))
    return delta


def detectability(day, y, base, z, w, rows):
    """If the proposal were calibrated, how demanding would its context bar be?"""
    p = expit(z)
    expected = loss(p, base)
    mean = w @ (expected-loss(p, z))
    keys = [r.a.key for r in rows]
    rng = np.random.default_rng(1402+int(day))
    ind = np.arange(len(y))
    shared = np.unique(keys, return_inverse=True)[1]
    result = []
    for index in (ind, shared):
        outcomes = rng.random((10000, max(index)+1))[:, index] < p
        gap = (.99*loss(outcomes, base)-loss(outcomes, z)) @ w
        result.append(int(sum(gap >= 0)))
    print("planted", day, "expected gain %.9f (%.4f%%)" % (mean, 100*mean/(w @ expected)),
          "pass / 10000 independent and shared by A", *result)


def report(rows, day, fits, pulses, details):
    base, q, z, y, x, logits, losses = evaluate(rows, fits)
    w = weights(rows)
    gain = losses["context"] - losses["cue"]
    print(day, "outcomes", y.sum(), "/", len(y), "donors", len({r.a.key for r in rows}),
          "better/worse/tied", sum(gain > 0), sum(gain < 0), sum(gain == 0))
    print("score", {k: round(float(w @ v), 9) for k, v in losses.items()},
          "saved %.9f slope %.9f" % (w @ gain, w @ ((y-expit(base))*(x-q))))
    print("slow/stable/fast A", [(int(sum(y[k])), int(sum(k))) for k in (x>0, x==0, x<0)])
    for tag in sorted({r.b.tag for r in rows}):
        k = np.array([r.b.tag == tag for r in rows])
        print(tag, y[k].sum(), "/", sum(k), "saved %.9f" % gain[k].mean())
    print("errors at .5", {k: (int(sum((v >= 0) & (y == 0))), int(sum((v < 0) & (y == 1))))
                            for k, v in logits.items()})
    first = {}
    for r in rows:
        first.setdefault(r.a.key, r.b.key)
    for label, keep in [
        ("first", [first[r.a.key] == r.b.key for r in rows]),
        ("unclipped", [not r.bp.clipped and not r.ap.clipped for r in rows]),
        ("B_not_slowing", [r.bp.x <= 0 for r in rows]),
        ("B_slowing", [r.bp.x > 0 for r in rows]),
    ]:
        print(label, sum(y[keep]), "/", sum(keep), "saved %.9f" % average(rows, gain, keep))
    for label, keys in [("A", [r.a.key for r in rows]),
                        ("hour", [(r.b.start+5000)//3600000 for r in rows])]:
        v = [average(rows, gain, np.array(keys) != key) for key in sorted(set(keys))]
        print("drop", label, len(v), "undefined", sum(np.isnan(v)),
              "saved %.9f %.9f" % (np.nanmin(v), np.nanmax(v)))

    # Post-decision audit only. An end mark may outlast the last detection.
    stale = []
    for i, r in enumerate(rows):
        t = pulses[r.b.tag][0]
        left, right = np.searchsorted(t, (r.b.start + np.array([5000, r.b.width])) * 1_000_000)
        if left == right:
            stale.append(r.b.key)
        if details:
            print("case", r.b.key, r.a.key, r.lag, r.bp.n, r.ap.n, y[i],
                  *(f"{v:.12f}" for v in (r.bp.x, x[i], q[i], expit(logits["own"][i]),
                       expit(logits["without_B_x"][i]), expit(base[i]), expit(z[i]), gain[i])))
    print("no later detection", len(stale), *stale)
    if day != "199":
        detectability(day, y, base, z, w, rows)
        before = [r.b.start+10000 <= {"182": 80280000, "186": 101520000}[day] for r in rows]
        print("before first approach", sum(y[before]), "/", sum(before),
              "saved %.9f" % average(rows, gain, before))
    return w @ gain, rotations(rows, y, x, base, q, w @ gain)


def run(folder, dev, details):
    days = ["199"] if dev else list(WINDOW)
    marks, prefixes, pulses = prepare(folder, days)
    train = select(marks["199"], prefixes, "199")
    fits = {k: fit(train, k) for k in ["own", "without_B_x", "context"]}
    report(train, "199", fits, pulses, details)
    results = []
    for day in days[1:]:
        rows = select(marks[day], prefixes, day)
        results.append(report(rows, day, fits, pulses, details))
        for shift in (-1000, 1000):
            other = select(marks[day], prefixes, day, shift, False)
            losses = evaluate(other, fits)[-1]
            print("shift", day, shift, len(other), "saved %.9f" %
                  (weights(other) @ (losses["context"]-losses["cue"])))
    if results:
        obs = np.mean([r[0] for r in results])
        null = np.mean([r[1] for r in results], axis=0)
        print("equal pair saved %.9f" % obs, "rotations >=", sum(null >= obs-1e-12),
              "/ 1999 range95", np.quantile(null, [.025, .975]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dev", action="store_true", help="2005 only")
    parser.add_argument("--rows", action="store_true", help="emit every forecast and source key")
    args = parser.parse_args()
    run(args.folder, args.dev, args.rows)
