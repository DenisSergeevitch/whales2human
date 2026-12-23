"""Compare a tag's exposure with a schedule and movement-only depth forecasts."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import rdata

PIN = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
MODES = ("CAS", "MPAS", "HPAS")
FIELDS = ["depth_first", "depth_mean", "pitch_mean", "fl_rate", "nBUZZ",
          "RC_prop", "BUZZ_prop", "SELmax", "SPLmax", "SELmax_incr", "SPLmax_incr"]
M = 60_000
NAMES = ("persistence", "zero", "History", "Schedule", "Energy", "Pressure")


def ms(t):
    return int(round(1000*float(t)))


@dataclass
class Anchor:
    tag: str
    mode: str
    start: int
    time: int
    index: int
    rows: np.ndarray
    observer: float = np.nan

    @property
    def phase(self):
        return (self.time-self.start) / M

    @property
    def match(self):
        return self.mode, int(self.phase)

    @property
    def energy(self):
        return self.rows[self.index, 7]

    def design(self, offset, model, level=None):
        k = self.index + offset
        d = self.rows[:, 0]
        prev, three, five = [d[k]-d[k-j] for j in (1, 3, 5)]
        x = [d[k], prev, three, five, abs(prev), self.rows[k-1, 1]-d[k],
             *self.rows[k-1, 2:7]]
        if model != "History":
            x.extend([*(self.mode == m for m in MODES), self.phase, min(self.phase, 20)])
        if model == "Energy":
            x.append(self.energy if level is None else level)
        if model == "Pressure":
            x.append(self.rows[self.index, 8])
        return x, d[k+1]-d[k], prev


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S148M release")
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    tables = rdata.read_rda(path, constructor_dict=classes)
    sessions, observers = {}, {}
    for r in tables["etab"].sort_values("Start_UTC").itertuples():
        if not r.Tag_ID.startswith(("sw16_", "sw17_")) or r.Session not in MODES:
            continue
        lo, hi = ms(r.Start_UTC), ms(r.End_UTC)
        if r.Focal:
            sessions.setdefault((r.Tag_ID, r.Session), (lo, hi))
        else:
            observers[lo, r.Session] = (r.Tag_ID, hi)
    minutes = {}
    m = tables["mtab"]
    for tag, g in m[m.Tag_ID.str.startswith(("sw16_", "sw17_"))].groupby("Tag_ID", observed=True):
        g = g.sort_values("Start_UTC")
        ts = np.array([ms(t) for t in g.Start_UTC])
        if np.any(np.diff(ts) <= 0):
            raise ValueError(tag)
        minutes[tag] = (ts, g.Session.to_numpy(), g.SLmax.to_numpy(),
                        g[FIELDS].to_numpy(dtype=float, na_value=np.nan))
    return sessions, observers, minutes


def candidates(path):
    sessions, other, minutes = read(path)
    counts, changes = defaultdict(Counter), np.zeros((2, 4), int)
    result = []
    for (tag, mode), (lo, hi) in sessions.items():
        ts, labels, source, x = minutes[tag]
        c = counts[tag]
        c["sessions"] += 1
        donor = []
        if (lo, mode) in other:
            pair, end = other[lo, mode]
            dt, dl, _, dx = minutes[pair]
            donor = [(t, dx[j, 7]) for j, t in enumerate(dt)
                     if dl[j] == mode and lo <= t and t+M <= end]
        ix = np.flatnonzero(labels == mode)
        c["label"] += len(ix)
        inside = ix[(ts[ix] >= lo) & (ts[ix]+M <= hi)]
        c["edge"] += len(ix)-len(inside)
        if any(source[j] != mode for j in inside):
            raise ValueError("Check SLmax treatment labels")
        dif = np.diff(x[inside, 7:11], axis=0)
        changes[0] += np.sum((dif < 0) & (np.diff(ts[inside])[:, None] == M), axis=0)
        changes[1] += np.sum(np.isfinite(dif) & (np.diff(ts[inside])[:, None] == M), axis=0)
        for j in inside:
            t = ts[j]
            if t + 3*M > hi:
                c["late"] += 1
                continue
            if j < 6 or j+3 >= len(ts) or not np.all(np.diff(ts[j-6:j+4]) == M):
                c["clock"] += 1
                continue
            if not np.isfinite(x[j, 7:9]).all():
                c["level"] += 1
                continue
            a = Anchor(tag, mode, lo, t, j, x)
            if not all(np.isfinite([*z, y, p]).all()
                       for z, y, p in (a.design(k, "History") for k in (2, -1))):
                c["history/target"] += 1
                continue
            if donor:
                u, v = min(donor, key=lambda q: (abs(q[0]-t), q[0]))
                if abs(u-t) <= M//2 and np.isfinite(v):
                    a.observer = v
                    c[f"observer offset {u-t} ms"] += 1
            result.append(a)
            c["kept"] += 1
    for tag, c in sorted(counts.items()):
        print("counts", tag, dict(c))
    print("decreases and pairs SEL SPL SEL_incr SPL_incr", changes.tolist())
    return ([a for a in result if a.tag.startswith("sw16_")],
            [a for a in result if a.tag.startswith("sw17_")])


def matrix(rows, offset, model):
    x, y, pace = zip(*(a.design(offset, model) for a in rows))
    return np.array(x), np.array(y), np.array(pace)


def forecast(train, test, offset):
    out = {}
    for model in NAMES[2:]:
        x, y, pace = matrix(train, offset, model)
        z, target, base = matrix(test, offset, model)
        mu, sd = x.mean(0), x.std(0)
        sd[sd == 0] = 1
        w = (x-mu)/sd
        beta = np.linalg.solve(w.T @ w + 20*np.eye(w.shape[1]), w.T @ (y-pace))
        out[model] = base + np.mean(y-pace) + (z-mu)/sd @ beta
        if model == "Energy":
            slope = beta[-1]/sd[-1]
    out.update(persistence=base, zero=np.zeros(len(test)))
    print("level slope", offset, slope)
    return target, out, slope


def comparisons(train, test, y, predictions, slope):
    archive = defaultdict(list)
    ramp = []
    for a in train:
        archive[a.match].append(a)
    decoy, swap = [], []
    for a, truth, pred in zip(test, y, predictions["Energy"]):
        donors = archive[a.match]
        if a.phase < 20:
            ramp.extend(abs((b.time-b.start)-(a.time-a.start)) for b in donors)
        errors = [abs(truth-pred-slope*(b.energy-a.energy)) for b in donors]
        decoy.append(np.mean(errors) if errors else np.nan)
        swap.append(pred+slope*(a.observer-a.energy))
    print("matched donor counts", dict(Counter(len(archive[a.match]) for a in test)))
    print("ramp pairs and offsets >=20 s", len(ramp), sum(t >= 20000 for t in ramp))
    return np.array(decoy), np.array(swap)


def means(errors, tags, mask):
    return np.array([errors[mask & (tags == t)].mean(0) for t in sorted(set(tags[mask]))])


def bounds(train, test, tags, y, pred):
    """Post hoc maximum over one multiplier, with all Schedule predictions fixed."""
    x, _, _ = matrix(train, 2, "Schedule")
    z, _, _ = matrix(test, 2, "Schedule")
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    w = np.column_stack([np.ones(len(x)), (x-mu)/sd])
    v = np.column_stack([np.ones(len(z)), (z-mu)/sd])
    projected = v @ np.linalg.lstsq(w, [a.energy for a in train], rcond=None)[0]
    residual = np.array([a.energy for a in test])-projected
    error = y-pred["Schedule"]
    counts = Counter(tags)
    weight = np.array([1/counts[t] for t in tags])
    for label, d in (("fitted", pred["Energy"]-pred["Schedule"]), ("residual", residual)):
        for omit in ["none", *sorted(counts)]:
            keep = tags != omit
            active = keep & (d != 0)
            alpha = 0.
            if active.any():
                ratio = error[active]/d[active]
                order = np.argsort(ratio)
                mass = np.cumsum((weight[active]*abs(d[active]))[order])
                alpha = ratio[order[np.searchsorted(mass, mass[-1]/2)]]
            delta = abs(error)-abs(error-alpha*d)
            gain = np.average(delta[keep], weights=weight[keep])
            print("ceiling", label, omit, alpha, gain)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rd", type=Path)
    parser.add_argument("--bounds", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    train, test = candidates(args.rd)
    print("train test", len(train), len(test))
    tags = np.array([r.tag for r in test])
    modes = np.array([r.mode for r in test])
    y, pred, slope = forecast(train, test, 2)
    early, reverse, _ = forecast(train, test, -1)
    errors = np.column_stack([abs(y-pred[k]) for k in NAMES])
    before = abs(early-reverse["Schedule"])-abs(early-reverse["Energy"])
    decoy, swap = comparisons(train, test, y, pred, slope)
    thin = []
    ranks = Counter()
    for r in test:
        thin.append(ranks[r.tag, r.mode] % 6 == 0)
        ranks[r.tag, r.mode] += 1
    thin = np.array(thin)
    print("MAE", *NAMES, "Schedule minus Energy, prior gain")
    combined = np.column_stack([errors, errors[:, 3]-errors[:, 4], before])
    for tag in sorted(set(tags)):
        i = tags == tag
        print(tag, int(i.sum()), *combined[i].mean(0).round(6))
    all_rows = np.ones(len(test), bool)
    grouped = means(combined, tags, all_rows)
    for label, mask in [("all", all_rows), ("thin", thin), *((m, modes == m) for m in MODES)]:
        print(label, int(mask.sum()), *means(combined, tags, mask).mean(0).round(6))
    gains = grouped[:, -2]
    n = len(gains)
    flips = np.array(list(product([-1, 1], repeat=n))) @ gains
    print("omitting each", ((gains.sum()-gains)/(n-1)).round(6))
    print("one-sided sign flips >= observed", int(sum(flips >= gains.sum()-1e-10)), len(flips))
    for label, alternative in [("same-phase", decoy), ("observer", abs(y-swap))]:
        valid = np.isfinite(alternative)
        values = np.column_stack([errors[:, 4], alternative, alternative-errors[:, 4]])
        if valid.any():
            print(label, valid.sum(), "Energy control gain", *means(values, tags, valid).mean(0).round(6))
            for t in sorted(set(tags[valid])):
                i = (tags == t) & valid
                print(label, t, i.sum(), *values[i].mean(0).round(6))
    print("largest added losses, then largest savings")
    order = np.argsort(combined[:, -2])
    for j in [*order[:3], *order[-3:]]:
        a = test[j]
        print("case", a.tag, a.mode, a.time, y[j], pred["Schedule"][j], pred["Energy"][j],
              combined[j, -2])
    if args.bounds:
        bounds(train, test, tags, y, pred)
    if args.details:
        print("row tag ms mode truth", *NAMES, "earlier earlySchedule earlyEnergy matchedMAE swap")
        for j, a in enumerate(test):
            print("row", a.tag, a.time, a.mode, y[j], *(pred[k][j] for k in NAMES), early[j],
                  reverse["Schedule"][j], reverse["Energy"][j], decoy[j], swap[j])


if __name__ == "__main__":
    main()
