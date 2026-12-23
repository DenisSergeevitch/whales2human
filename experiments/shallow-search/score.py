"""T-509. Predict a new departure from the other tag's search pace."""
import argparse
import csv
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Offset in hundredths of a second. First clock = second clock + offset.
DEV = [("119a", "119b", 187017), ("061b", "061c", 383384),
       ("078a", "078c", 246684), ("090a", "090b", 144972)]
APRIL = ("091a", "091b", 201147)
STOP = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
NS = 10**9
PINS = {f: h for h, f in map(str.split, Path(__file__).with_name(
    "files.sha256").read_text().splitlines())}


def checked(root, name):
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Wrong version of {name}")
    return path


@dataclass
class Tag:
    p: np.ndarray
    pitch: np.ndarray
    t: np.ndarray   # integer nanoseconds, sorted, unique
    lines: np.ndarray
    z: np.ndarray

    def window(self, end, width):
        lo, hi = np.searchsorted(self.t, [end - width*NS, end], side="right")
        return slice(lo, hi)

    def motion(self, i):
        depth = np.median(self.p[i-9:i+1])
        speed = (depth - np.median(self.p[i-59:i-49])) / 5
        return depth, speed, self.pitch[i-9:i+1].mean()


def inputs(root, pairs):
    names = {"sw" + ("14_" if k.startswith("119") else "15_") + k: []
             for a, b, _ in pairs for k in (a, b)}
    keys = {f'"{name}"'.encode(): rows for name, rows in names.items()}
    with checked(root, "clall.txt").open("rb") as f:
        next(f)
        for line, data in enumerate(f, 2):
            _, t, name, z = data.split()
            if name in keys:
                keys[name].append((round(float(t)*NS), line, float(z)))

    tags = {}
    for name, rows in names.items():
        k = name[-4:]
        mat = loadmat(checked(root, f"S06/{name}prh10.mat"),
                      variable_names=["p", "pitch", "fs"], squeeze_me=True)
        p, pitch = mat["p"], np.degrees(mat["pitch"])
        end = min(len(p), 10*STOP.get(k, len(p)//10)) - 300
        p, pitch = p[:end], pitch[:end]
        if mat["fs"] != 10 or p.ndim != 1 or not np.isfinite([p, pitch]).all():
            raise ValueError(f"Check pressure and pitch on {k}")
        ts, lines, z = map(np.asarray, zip(*rows))
        t, ix = np.unique(ts, return_index=True)
        tags[k] = Tag(p, pitch, t, lines[ix], z[ix])
        print(k, "marks", len(rows), "duplicates", len(rows)-len(t))
    return tags


def regular(t):
    g = np.diff(t)
    return g[(g >= NS//4) & (g <= 3*NS//2)] / NS


def copies(x, y):
    """Are any five consecutive A marks also on B? Both on A's clock."""
    if min(len(x), len(y)) < 5:
        return False
    u, v = (np.lib.stride_tricks.sliding_window_view(t, 5) for t in (x, y))
    near = np.abs(u[:, None, 0] - v[:, 0]) <= 5*NS//2
    a, b = np.nonzero(near)
    return np.any(np.all(np.abs(np.diff(u[a])-np.diff(v[b])) <= NS//500, axis=1))


def departure(p, j):
    """First qualifying tenth of a second on B, or zero."""
    for i in np.flatnonzero(p[j+1:j+1801] >= 30) + j + 1:
        if p[i+1:i+101].min() > 20:
            return int(i)
    return 0


@dataclass
class Case:
    a: str
    b: str
    sec: int
    first: int
    last: int
    gaps: int
    median: float
    features: tuple
    prior: float
    crossing: int

    @property
    def day(self):
        return self.a[:3]


def opportunities(tags, pair, phase=0):
    a, b, offset = pair
    counts, cases, errors = Counter(), [], []
    for src, rec, lag in ((a, b, offset), (b, a, -offset)):
        A, B = tags[src], tags[rec]
        for sec in range(600+phase, len(B.p)//10, 60):
            now = sec*100 + lag  # hundredths on A
            if now < 60000 or now >= 10*len(A.p):
                continue
            counts["grid"] += 1
            j = 10*sec
            cut = (now-500)*(NS//100)
            i = (now-500)//10
            if B.p[j-300:j+1].max() > 10:
                counts["not_shallow"] += 1
                continue
            db, vb, pb = B.motion(j)
            if vb >= .2 or pb < -5:
                counts["moving_now"] += 1
                continue
            _, v0, p0 = B.motion(j-250)
            if v0 >= .2 or p0 < -5:
                counts["moving_before"] += 1
                continue
            da, va, pa = A.motion(i)
            if da < 30:
                counts["A_shallow"] += 1
                continue
            w = A.window(cut, 20)
            x = A.t[w]
            gaps = regular(x)
            if len(gaps) < 8:
                counts["sparse"] += 1
                continue
            recent = B.t[B.window(sec*NS, 60)]
            if copies(x, recent + lag*(NS//100)):
                counts["shared"] += 1
                continue
            if j+1900 >= len(B.p):
                counts["short"] += 1
                continue
            earlier = A.t[A.window(cut-20*NS, 20)]
            old = regular(earlier)
            deeper = np.flatnonzero(B.p[j-6000:j+1] > 10)
            shallow = (6000-deeper[-1])/10 if len(deeper) else 600
            # Fixed scales, no test-set standardization. Last two entries
            # encode the earlier median relative to .5 s and its availability.
            history = (db/3, vb/.2, pb/15, shallow/180, len(recent)/20,
                       da/200, va, pa/30, len(earlier)/20,
                       (np.median(old)-.5)/.15 if len(old) else 0, int(bool(len(old))))
            prior = B.motion(j-250)[0] - B.motion(j-450)[0]
            # A same-tag clock diagnostic, never used in either forecast.
            ticks = x*10/NS
            k = ticks.astype(int)
            pressure = A.p[k] + (ticks-k)*(A.p[k+1]-A.p[k])
            errors.extend(abs(A.z[w] - pressure))
            cases.append(Case(src, rec, sec, A.lines[w][0], A.lines[w][-1],
                              len(gaps), np.median(gaps), history, prior, departure(B.p, j)))
    counts["kept"] = len(cases)
    assert 2*counts["grid"] == sum(counts.values())
    print(pair, dict(counts), "marks", len(errors), "median/max |z-p|",
          np.median(errors) if errors else None, max(errors, default=None),
          "over 2 m", sum(e > 2 for e in errors))
    return cases


def weights(rows, target, simple, block=False):
    # Every development date is its own test fold. April never trains.
    x = np.array([r.features for r in rows])
    if simple:
        x = x[:, 3:4]
    dates = np.array([r.day for r in rows])
    w = np.zeros((len(target), len(rows)))
    for j, i in enumerate(target):
        dist = ((x-x[i])**2).sum(axis=1)
        for day in sorted(set(dates) - {dates[i], "091"}):
            if block and {day, dates[i]} in ({"078", "090"}, {"119", "091"}):
                continue
            ids = np.flatnonzero(dates == day)
            nearest = ids[np.argsort(dist[ids], kind="stable")[:5]]
            w[j, nearest] = 1
    return w


def update(p, q, fast):
    odds = p/(1-p) * 2.**(fast-q)
    return odds/(1+odds)


def predict(rows, april=False, verbose=False, simple=False, writer=None, shift=0, block=False):
    all_days = np.array([r.day for r in rows])
    target = np.flatnonzero((all_days == "091") == april)
    if not len(target):
        print("no test opportunities")
        return np.nan
    w = weights(rows, target, simple, block)
    denom = 2+w.sum(axis=1)
    y = np.array([int(r.crossing > 0) for r in rows])
    z = np.array([int(r.median < .5) for r in rows])
    p, q = (1+w@y)/denom, (1+w@z)/denom
    f = update(p, q, z[target])
    base = (p-y[target])**2
    plus = (f-y[target])**2
    dates = all_days[target]
    groups = [dates == d for d in sorted(set(dates))]
    mass = sum(m / m.sum() for m in groups)/len(groups)

    if writer:
        for j, i in enumerate(target):
            r = rows[i]
            writer.writerow([shift, r.day, r.a, r.b, r.sec, r.first, r.last,
                             r.gaps, r.median, r.crossing, p[j], q[j], f[j],
                             base[j]-plus[j], r.prior])
    if verbose:
        for m in groups + ([np.ones(len(target), dtype=bool)] if len(groups) > 1 else []):
            idx = target[m]
            wins = np.sum(plus[m] < base[m])
            unique = {(rows[i].b, rows[i].crossing) for i in idx if y[i]}
            print(dates[m][0] if not all(m) else "pooled", "distinct", len(unique),
                  "wins", wins, "losses", int(m.sum()-wins),
                  "Brier", base[m].mean(), plus[m].mean())
            for flag in [1, 0]:
                ids = idx[z[idx] == flag]
                reached = {(rows[i].b, rows[i].crossing) for i in ids if y[i]}
                print("  fast" if flag else "  slower", y[ids].sum(), "/", len(ids),
                      "distinct", len(reached), "gaps", sum(rows[i].gaps for i in ids),
                      "prior change", np.mean([rows[i].prior for i in ids]) if len(ids) else "-")
        if not april:
            rng = np.random.default_rng(509)
            shuffled = np.tile(z, (999, 1))
            for tag in sorted({r.a for r in rows}):
                ids = np.array([i for i, r in enumerate(rows) if r.a == tag])
                steps = rng.integers(len(ids), size=(999, 1))
                shuffled[:, ids] = z[ids[(np.arange(len(ids))-steps) % len(ids)]]
            null_q = (1 + shuffled @ w.T)/denom
            null_f = update(p, null_q, shuffled)
            null = ((null_f-y)**2)@mass
            print("rotations as good", np.sum(null <= plus@mass + 1e-14),
                  "of 999, median error", np.median(null))
    print("equal date", base@mass, plus@mass, "saving", (base-plus)@mass)
    return (base-plus)@mass


# Hours and minutes in S196T Table 1 with the T-210 tag key.
# A duration is not a release timestamp. Treat it as an early stop
# from file zero in a sensitivity analysis and omit the unkeyed pair.
DURATION = {"119a": 510, "119b": 510, "078a": 593, "078c": 603,
            "090a": 609, "090b": 541, "091a": 525, "091b": 498}


def field_screen(rows, shift):
    offsets = {a: d for a, _, d in DEV + [APRIL]}
    for r in rows:
        if r.a in DURATION and r.b in DURATION:
            delta = offsets.get(r.a, -offsets.get(r.b, 0))
            if r.day == "091":
                delta += shift if r.a == APRIL[0] else -shift
            if (r.sec+190 < DURATION[r.b]*60-30 and
                    r.sec+delta/100 < DURATION[r.a]*60-30):
                yield r


def spaced(rows):
    last = Counter()
    for r in rows:
        if r.sec-last[r.b] >= 190:
            yield r
            last[r.b] = r.sec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--april", action="store_true")
    args = parser.parse_args()
    tags = inputs(args.root, DEV + ([APRIL] if args.april else []))
    dev = [r for pair in DEV for r in opportunities(tags, pair)]
    if args.out.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep the forecast table outside the checkout")
    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("shift_cs day A B second first_line last_line gaps median_s "
                        "crossing_tick history expected_fast cue saving prior_m".split())
        for shift in ([0, -1127, 1127] if args.april else [0]):
            a, b, lag = APRIL
            rows = dev + (opportunities(tags, (a, b, lag+shift)) if args.april else [])
            predict(rows, args.april, verbose=True, writer=writer, shift=shift)
            print("shallow time only", end=" ")
            predict(rows, args.april, simple=True)
            print("block known repeats", end=" ")
            predict(rows, args.april, block=True)
            sub = list(spaced(rows))
            print("spaced", sum((r.day == "091") == args.april for r in sub), end=" ")
            predict(sub, args.april)
            field = list(field_screen(rows, shift))
            print("field", sum((r.day == "091") == args.april for r in field), end=" ")
            predict(field, args.april)
            for day in sorted({r.day for r in dev}):
                print("drop", day, end=" ")
                predict([r for r in rows if r.day != day], args.april)


if __name__ == "__main__":
    main()
