"""T02. Rebuild #359 and separate own history, other starts and later clicks."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
import xlrd
from scipy.optimize import minimize
from scipy.special import expit

S = 10**9
Q = S // 4
EARLY = dict(
    zip(
        "106a 114b 119a 061b 078a 085a 090a".split(),
        "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split(),
    )
)
DEV = tuple(EARLY.values())
LATER = ("20160412", "20180520", "20180523")
DISPUTED = ("sw140b_Coda_27", "sw143a_Coda_8")
MODELS = ("history", "fixed", "ending", "pace", "own", "starts", "clicks")
HERE = Path(__file__).resolve().parent
# Only the 27 launch workbooks. Adding another hash to the ledger cannot expand the sample.
MAY = {
    "sw140a": (2, 3, 15, 16),
    "sw140b": (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
    "sw143a": range(1, 10),
}


@dataclass(frozen=True)
class Series:
    row: int
    role: int
    times: tuple

    @property
    def start(self):
        return self.times[0]


def load(root, extra=None):
    tags = EARLY | (extra or {})
    pins = {
        f: h for h, f in (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())
    }
    pins["retagged/codas.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    groups = defaultdict(list)
    drops = Counter()

    def checked(name):
        file = root / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(f"Wrong release of {name}")
        return file

    def ns(x):
        return round(float(x) * S)

    for name in ("S01/sperm-whale-dialogues.csv", "retagged/codas.csv"):
        with checked(name).open(encoding="utf-8-sig", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                rec = r["REC"]
                d = (
                    tags.get(rec[2:6])
                    if "Tag" not in r
                    else (LATER[0] if r["Tag"] == "sw103a" else None)
                )
                if d is None:
                    continue
                gaps = [ns(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
                times = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
                groups[d, rec].append(Series(i, int(r["Whale"]), times))
    sheets = [f"S04/{tag}_Coda_{n}.xls" for tag, numbers in MAY.items() for n in numbers]
    for name in sorted(sheets):
        rec = Path(name).stem
        d = LATER[1] if rec.startswith("sw140") else LATER[2]
        sheet = xlrd.open_workbook(str(checked(name))).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) != {0, 1}:
            drops["nonbinary sheets"] += 1
            drops["nonbinary series"] += sheet.nrows - 1
            continue
        for j in range(1, sheet.nrows):
            r = sheet.row_values(j)
            times = tuple(ns(x) for x in r[4:] if x != "")
            groups[d, rec].append(Series(j + 1, int(r[1]), times))

    selected = {}
    for key, rows in sorted(groups.items()):
        calls = sorted((c for c in rows if len(c.times) > 1), key=lambda c: c.start)
        drops["short"] += len(rows) - len(calls)
        if any(t >= u for c in calls for t, u in pairwise(c.times)):
            raise ValueError("Unordered click series")
        if len({c.role for c in calls}) < 2 or max(c.times[-1] for c in calls) - calls[0].start < 28 * S:
            drops["other recordings"] += 1
            drops["other series"] += len(calls)
            continue
        selected[key] = calls
    print("excluded", dict(drops))
    return selected


def bands(points, t):
    """Counts in lag bands [0,.25), [.25,.5), [.5,1), [1,2), [2,4) seconds."""
    cut = t[:, None] - Q * np.array([0, 1, 2, 4, 8, 16])
    return np.log1p(-np.diff(np.searchsorted(points, cut, side="right"), axis=1))


def incoming(times, t, peak):
    counts = bands(times, t)
    return np.column_stack((counts, peak * (counts[:, :2].sum(axis=1) > 0)))


@dataclass
class Sample:
    day: np.ndarray
    rec: np.ndarray
    start_row: np.ndarray
    next_row: np.ndarray
    role: np.ndarray
    k: np.ndarray
    y: np.ndarray
    t: np.ndarray
    peak: np.ndarray
    long_history: np.ndarray
    designs: list


def build(groups, lag=S // 10, censor=False):
    ids = []
    rows = []
    audit = defaultdict(Counter)
    for (day, rec), calls in groups.items():
        counter = audit[day]
        counter.update(recordings=1, series=len(calls), clicks=sum(len(c.times) for c in calls))
        cutoff = max(c.times[-1] for c in calls)
        for b in sorted({c.role for c in calls}):
            own = [c for c in calls if c.role == b]
            other = [c for c in calls if c.role != b]
            anchors = np.array([c.start for c in own])
            starts = np.array([c.start for c in other])
            ends = np.sort([c.times[-1] for c in other])
            incoming_marks = np.sort([m for c in other for m in c.times[1:]])
            counter["terminal"] += 1
            for i, c in enumerate(own):
                nxt = own[i + 1] if i + 1 < len(own) else None
                if not nxt and not censor:
                    continue
                if nxt and nxt.start <= c.start:
                    raise ValueError("Nonpositive interval")
                n = 40 if not nxt else min(40, (nxt.start - c.start + Q - 1) // Q)
                if censor:
                    n = min(n, (cutoff - c.start) // Q)
                if n < 1:
                    counter["no exposure"] += 1
                    continue
                k = np.arange(n)
                t = c.start + k * Q
                y = (nxt.start <= t + Q).astype(int) if nxt else np.zeros(n, dtype=int)
                counter.update(intervals=1, bins=n, hits=int(y.sum()), final_scored=int(not nxt))
                ids.extend(
                    (day, rec, c.row, nxt.row if nxt else 0, b, int(j), int(hit)) for j, hit in zip(k, y)
                )

                # #359. All starts are known by t. The optional old ending
                # indicator is restricted to an end at least 2.375 s earlier.
                def count(p, d):
                    return np.searchsorted(p, t, "right") - np.searchsorted(p, t - d * S, "right")

                def delayed(p):
                    mid = t + Q // 2
                    return np.searchsorted(p, mid - 10 * Q) > np.searchsorted(p, mid - 14 * Q)

                past = np.clip(np.diff(anchors[max(0, i - 3) : i + 1]) / S, 0.25, 30)
                prev = np.log(past[-1]) if i else 0.0
                near = np.searchsorted(starts, np.minimum(t, c.start + S), "right") > np.searchsorted(
                    starts, c.start - S
                )
                history = np.column_stack(
                    [
                        np.full(n, prev),
                        np.full(n, i == 0),
                        *(np.log1p(count(p, d)) for p in (anchors, starts) for d in (5, 30)),
                        near,
                    ]
                )
                old = np.column_stack((history, delayed(starts + S), delayed(ends)))

                # A peak tied to B's period, rather than a common adjustment at every age.
                phase = np.zeros((n, 6))
                if i:
                    z = np.log(((k + 0.5) / 4)[:, None] / np.array([past[-1], np.median(past)]))
                    phase[:, :2] = np.exp(-0.5 * (z / 0.25) ** 2)
                    phase[:, 2:4] = z > 0
                    phase[:, 4] = min(2.0, np.ptp(np.log(past)))
                    phase[:, 5] = phase[:, 1] * phase[:, 4]
                peak = phase[:, 1]
                b_clicks = bands(c.times[1:], t - lag)
                since = np.searchsorted(starts, t, "right") - np.searchsorted(starts, c.start)
                covered = t >= calls[0].start + 30 * S
                a_starts = np.column_stack((bands(starts, t), np.log1p(since), covered))
                a_clicks = incoming(incoming_marks, t - lag, peak)
                rows.append(np.column_stack((t, old, phase, b_clicks, a_starts, a_clicks)))
    for d, counts in audit.items():
        print("risk", d, dict(counts))
    day, rec, a, b, role, k, y = map(np.array, zip(*ids))
    data = np.vstack(rows)
    t = data[:, 0].astype(np.int64)
    old = np.column_stack((np.ones(len(k)), np.eye(40)[k], data[:, 1:10]))
    fixed = old[:, :-1]
    new = np.column_stack((fixed, data[:, 10:]))
    designs = [fixed[:, :-1], fixed, old, new[:, :-18], new[:, :-13], new[:, :-6], new]
    return Sample(day, rec, a, b, role, k, y, t, data[:, 11], new[:, -7].astype(bool), designs)


def fit(x, y):
    def objective(beta):
        z = x @ beta
        grad = x.T @ (expit(z) - y)
        grad[1:] += beta[1:]
        return np.logaddexp(0, (1 - 2 * y) * z).sum() + 0.5 * (beta[1:] @ beta[1:]), grad

    result = minimize(
        objective,
        np.zeros(x.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 1e-14, "gtol": 1e-8, "maxiter": 1000},
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def evaluate(s, variant, details):
    primary = variant == "primary"
    logits = np.zeros((len(s.y), len(MODELS)))
    for held in (*DEV, "later") if primary else ("later",):
        train = np.isin(s.day, DEV) & (s.day != held)
        if variant == "drop_busy":
            train &= s.day != "20150302"
        test = np.isin(s.day, LATER) if held == "later" else s.day == held
        for m, x in enumerate(s.designs):
            coef = fit(x[train], s.y[train])
            logits[test, m] = x[test] @ coef
    print("latest A click effect at peak", variant, coef[-6] * np.log(2) + coef[-1])
    prob = expit(logits)
    loss = np.logaddexp(0, (1 - 2 * s.y[:, None]) * logits)
    print("models", *MODELS)
    ids = np.cumsum(s.k == 0)

    def show(tag, days, keep=True):
        idx = np.isin(s.day, days) & keep
        values = []
        brier = []
        for d in days:
            use = idx & (s.day == d)
            if not use.any():
                print("unsupported", tag, d)
                continue
            values.append(loss[use].sum(axis=0) / len(np.unique(ids[use])))
            brier.append(((prob[use] - s.y[use, None]) ** 2).mean(axis=0))
        if not values:
            return
        mean = np.mean(values, axis=0)
        print(
            "loss",
            variant,
            tag,
            len(np.unique(ids[idx])),
            idx.sum(),
            s.y[idx].sum(),
            *(f"{v:.8f}" for v in mean),
            "gains",
            f"{mean[1] - mean[4]:.8f}",
            f"{mean[5] - mean[6]:.8f}",
        )
        print("brier", variant, tag, *(f"{v:.8f}" for v in np.mean(brier, axis=0)))
        if tag in ("earlier", "later") and len(values) > 1:
            for left, right in [(1, 4), (5, 6)]:
                delta = np.array([row[left] - row[right] for row in values])
                omitted = (delta.sum() - delta) / (len(delta) - 1)
                print(
                    "wins and omission range",
                    variant,
                    tag,
                    MODELS[right],
                    sum(delta > 0),
                    len(delta),
                    omitted.min(),
                    omitted.max(),
                )

    if primary:
        for d in DEV + LATER:
            show(d, [d])
        show("earlier", DEV)
        show("without_disputed", LATER, ~np.isin(s.rec, DISPUTED))
        show("history30", LATER, s.long_history)
        show("after2", LATER, s.k >= 8)
        later = np.isin(s.day, LATER)
        for tag, mask in [
            ("all", later),
            ("recent_A", later & (s.designs[-1][:, -6:-4].sum(axis=1) > 0)),
            ("recent_B", later & (s.designs[4][:, -5:-3].sum(axis=1) > 0)),
        ]:
            print("calibration", tag, mask.sum(), s.y[mask].sum(), *prob[mask].sum(axis=0).round(3))
        if details:
            for i, v in enumerate(prob):
                print(
                    "bin",
                    s.day[i],
                    s.rec[i],
                    s.start_row[i],
                    s.next_row[i],
                    s.role[i],
                    s.k[i],
                    s.y[i],
                    *(f"{p:.10f}" for p in v),
                )
    show("later", LATER)
    return logits, coef


def control(s, groups, logits, coef):
    """Move click trains only for other-role inputs. Keep the role being forecast fixed."""
    idx = np.flatnonzero(np.isin(s.day, LATER))
    x = s.designs[-1][idx, -6:]
    y = s.y[idx]
    weights = np.array([1 / (len(LATER) * sum((s.day == d) & (s.k == 0))) for d in LATER])
    w = np.select([s.day[idx] == d for d in LATER], weights)
    other = logits[idx, -1] - x @ coef[-6:]
    base = np.logaddexp(0, (1 - 2 * y) * logits[idx, -2])

    def gain(features):
        pred = other + features @ coef[-6:]
        return w @ (base - np.logaddexp(0, (1 - 2 * y) * pred))

    blocks = []
    for (d, rec), calls in groups.items():
        if d not in LATER:
            continue
        by_role = defaultdict(list)
        for c in calls:
            by_role[c.role].append(c)
        pos = {
            b: np.flatnonzero((s.rec[idx] == rec) & (s.day[idx] == d) & (s.role[idx] == b))
            for b in sorted(by_role)
        }
        blocks.append((pos, by_role))
    rng = np.random.default_rng(359)
    moved = np.empty_like(x)
    changed = []
    placebo = []
    for _ in range(199):
        for pos, trains in blocks:
            clicks = {}
            for b in pos:
                seq = trains[b]
                step = int(rng.integers(1, len(seq))) if len(seq) > 1 else 0
                clicks[b] = [
                    c.start + v - donor.start
                    for c, donor in zip(seq, seq[step:] + seq[:step])
                    for v in donor.times[1:]
                ]
            for b, j in pos.items():
                times = sorted(t for role, seq in clicks.items() if role != b for t in seq)
                moved[j] = incoming(times, s.t[idx[j]] - S // 10, s.peak[idx[j]])
        changed.append(np.count_nonzero(np.any(moved != x, axis=1)))
        placebo.append(gain(moved))
    print(
        "control later observed median min max at least observed / draws",
        gain(x),
        np.median(placebo),
        min(placebo),
        max(placebo),
        sum(np.array(placebo) >= gain(x)),
        len(placebo),
    )
    print("changed bins min median max / all", min(changed), np.median(changed), max(changed), len(idx))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    groups = load(args.root)
    s = build(groups)
    logits, coef = evaluate(s, "primary", args.details)
    control(s, groups, logits, coef)
    evaluate(s, "drop_busy", False)
    evaluate(build(groups, lag=Q), "lag250", False)
    evaluate(build(groups, censor=True), "censor", False)


if __name__ == "__main__":
    main()
