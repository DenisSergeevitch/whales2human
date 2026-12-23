"""Forecast an empty arrival window, including cases with no detected return."""
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy.special import expit

from .hawaii_pace import detect, history, same, separate


class Forecast(NamedTuple):
    a: int
    b: int
    x: list
    miss: bool
    other_phone: bool
    returned: bool
    clear: bool


def period_change(h):
    x, y, z = [p[0] for p in h]
    return (z - 2*y + x) / ((z - x)/2)


def spread(h):
    return max(p[3] for p in h) - min(p[3] for p in h)


def absent(b, future, phone4):
    def tick(p):
        return p[0] + (p[3] if phone4 else 0)

    width = tick(b[2]) - tick(b[0])
    # Five times the forward lag against 2 and 3 times the two-gap sum.
    return not any(2*width <= 5*(tick(r) - tick(b[2])) <= 3*width for r in future)


def forecasts(clicks, counts):
    for i, x in enumerate(clicks):
        if x[0] > 5797000:
            counts["edge"] += 1
            continue
        past = clicks[:i]
        hb = history(past, x)
        if not hb:
            counts["no B"] += 1
            continue
        b, pb = hb
        # Same A selection as #74. No conditioning on subsequent detections.
        ha = None
        for j in range(i - 1, -1, -1):
            y = past[j]
            if x[0] - y[0] > 100000:
                break
            if not separate([y], b) or any(same(y, q) for q in past[j+1:]):
                continue
            h = history(past[:j], y)
            if h and separate(h[0], b):
                ha = h
                break
        if not ha:
            counts["no A"] += 1
            continue
        a, pa = ha
        offsets = [q[0] - p[0] for p, q in zip(a, b)]
        if max(offsets) - min(offsets) <= 500:
            counts["copy"] += 1
            continue
        recent = [p for p in past if 0 < x[0] - p[0] <= 300000]
        age = offsets[-1]
        db = period_change(b)
        features = [pb, db, abs(db), spread(b), sum(same(x, p) for p in recent),
                    pa, age, spread(a), abs(x[3] - a[-1][3]), abs(pa - age - pb),
                    len(recent), abs(period_change(a))]
        # Only scoring and the retrospective masking check use future data.
        later = [p for p in clicks[i+1:] if p[0] - x[0] <= 200000]
        future = [p for p in later if same(x, p)]
        clear = not any(same(a[-1], p) and abs(p[0] - x[0] - pb) <= 2500 for p in later)
        status = ("missing" if not future else
                  "already" if future[0][0] <= x[0] + 3000 else "return")
        counts[status] += 1
        yield Forecast(a[-1][0], x[0], features, absent(b, future, False),
                       absent(b, future, True), bool(future), clear)


class Model:
    def __init__(self, x, y):
        self.mu = x.mean(axis=0)
        self.sd = x.std(axis=0)
        self.sd[self.sd == 0] = 1
        z = self.design(x)
        self.beta = np.zeros(z.shape[1])
        penalty = np.diag([0] + [10]*x.shape[1])
        for _ in range(50):
            p = expit(z @ self.beta)
            grad = z.T @ (p-y) + penalty @ self.beta
            if np.max(abs(grad)) < 1e-8:
                return
            hess = (z.T * (p*(1-p))) @ z + penalty
            self.beta -= np.linalg.solve(hess, grad)
        raise ValueError("Check fit")

    def design(self, x):
        z = (x[:, :len(self.mu)] - self.mu) / self.sd
        return np.column_stack((np.ones(len(z)), z))


def fit(groups):
    train = sum(groups, [])
    x = np.array([r.x for r in train])
    y = np.array([r.miss for r in train], float)
    return y.mean(), [Model(x[:, :j], y) for j in (5, 11, 12)]


def losses(rows, trained, name, details):
    constant, models = trained
    x = np.array([r.x for r in rows])
    y = np.array([r.miss for r in rows], float)
    alt = np.array([r.other_phone for r in rows], float)
    own, context, full = [m.design(x) @ m.beta for m in models]
    contribution = models[-1].design(x)[:, -1] * models[-1].beta[-1]
    fixed = full - contribution
    p = np.column_stack((np.full(len(y), constant), expit(own), expit(context),
                         expit(full), expit(fixed)))
    loss = (p - y[:, None])**2
    # Mean Brier error over all nonzero rotations within this minute.
    rot = np.full(len(y), np.nan)
    if len(y) > 1:
        swapped = (expit(fixed[:, None] + contribution) - y[:, None])**2
        np.fill_diagonal(swapped, 0)
        rot = swapped.sum(axis=1)/(len(y)-1)
    if details:
        for i, r in enumerate(rows):
            print("case", name, r.a, r.b, int(r.miss), int(r.other_phone), int(r.clear),
                  int(r.returned), *[round(v, 8) for v in [*r.x, *p[i]]])
    return np.column_stack((loss, rot, (p[:, 2:4] - alt[:, None])**2, y, alt,
                            x[:, 6] > 20000, [r.clear for r in rows], [r.returned for r in rows]))


def report(label, parts, omit=False):
    if not parts:
        print(label, "no forecasts")
        return
    z = np.vstack(list(parts.values()))
    scores = z[:, :8].mean(axis=0)
    print(label, len(z), "miss", int(sum(z[:, 8])), "phone changes", sum(z[:, 8] != z[:, 9]),
          "losses", np.round(scores, 7), "saving", round(scores[2] - scores[3], 8))
    if omit and len(parts) > 1:
        for key in parts:
            other = np.vstack([v for k, v in parts.items() if k != key])
            print("without", key, len(other), round(np.mean(other[:, 2]-other[:, 3]), 8))
    for k, column in (("lead", 10), ("clear", 11), ("returned", 12)):
        sub = z[z[:, column] == 1]
        if len(sub):
            print(k, len(sub), "context and risk", np.round(sub[:, 2:4].mean(axis=0), 7))


def evaluate(groups, details):
    train = dict(list(groups.items())[:3])
    models = fit(list(train.values()))
    print("standardized instability slope", models[1][-1].beta[-1])
    diagnostic = {}
    for name, cases in train.items():
        others = [v for k, v in train.items() if k != name]
        diagnostic[name] = losses(cases, fit(others), name, details)
    report("held-out minute diagnostics", diagnostic, True)
    dates = defaultdict(dict)
    for name, cases in list(groups.items())[3:]:
        if not cases:
            continue
        z = losses(cases, models, name, details)
        dates[name[5:13]][name] = z
        print("minute", name, len(z), "miss", int(sum(z[:, 8])), np.round(z[:, :6].mean(0), 7))
    report("later October", dates.pop("20171028", {}), True)
    supported = {}
    for date, parts in dates.items():
        report(date, parts, True)
        z = np.vstack(list(parts.values()))
        if len(z) >= 30:
            supported[date] = z[:, :8].mean(axis=0)
    for title, chosen in (("all supported", supported),
                          ("nonadjacent", {k: v for k, v in supported.items()
                                           if k not in ("20170715", "20170919")})):
        print(title, len(chosen))
        if chosen:
            print("mean losses", np.mean(list(chosen.values()), axis=0))
        if len(chosen) > 1:
            for day in chosen:
                print("omit date", day, np.mean([v[2]-v[3] for k, v in chosen.items() if k != day]))


def main(root, early, details):
    items = Path(__file__).with_name("pulse-risk.sha256").read_text().splitlines()
    if early:
        items = items[:9]
    groups = {}
    counts = defaultdict(list)
    for line in items:
        sha, name = line.split()
        path = root / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(name)
        info = sf.info(path)
        if (info.channels, info.samplerate, info.frames) != (6, 500000, 30000000):
            print(name, "unsupported", info.channels, info.samplerate, info.frames)
            continue
        clicks = detect(path)
        tally = Counter()
        cases = list(forecasts(clicks, tally))
        assert tally.total() == len(clicks)
        print(name, dict(tally))
        # Keep the two reused August 19 files visible, out of transfer.
        if name.startswith("1706_"):
            date = name[5:13]
            part = "date reuse" if date == "20170819" else "transfer"
            counts[part].append((date, len(clicks), len(cases)))
            if part == "date reuse":
                print(name, "date reuse", len(clicks), len(cases))
                continue
        groups[name] = cases
    for part, rows in counts.items():
        days, marks, cases = zip(*rows)
        print(part, "six-channel files", len(rows), "dates", len(set(days)),
              "marks", sum(marks), "forecasts", sum(cases))
    evaluate(groups, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--october", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.audio, args.october, args.details)
