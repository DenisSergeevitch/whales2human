"""Frozen T-3020 marked-start comparison. Private per-case output is optional."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
import hashlib
import json
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
TAGS = {
    "sw106a": ("sw14_106a", 9925, 30598, ["sw106b"]),
    "sw114b": ("sw14_114b", 0, 23339, ["sw114a"]),
    "sw119b": ("sw14_119b", 0, 31572, ["sw119a"]),
    "sw061b": ("sw15_061b", 0, 26738, ["sw061a", "sw061c"]),
    "sw078a": ("sw15_078a", 0, 35538, ["sw078b", "sw078c"]),
    "sw085a": ("sw15_085a", 0, 34153, []),
    "sw090b": ("sw15_090b", 0, 32423, ["sw090a", "sw090c", "sw091a", "sw091b"]),
}
HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FRACTIONS = tuple(map(D, ("1", "1.25", "1.5", "1.75")))
STEP = D(".01")


@dataclass
class Row:
    line: int
    tag: str
    bout: str
    role: str
    n: int
    clicks: list
    gaps: list

    @property
    def complete(self):
        return 2 <= self.n <= 41 and len(self.clicks) == self.n

    @property
    def start(self):
        return self.clicks[0]


def number(value, fallback=None):
    try:
        value = D(value)
    except (TypeError, ArithmeticError):
        return fallback
    return value if value.is_finite() else fallback


def get_rows(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASH, path.name
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line, raw in enumerate(csv.DictReader(handle), 2):
            start = number(raw["TsTo"])
            if start is None:
                continue
            n = int(number(raw["nClicks"], 0))
            clicks, gaps = [start], []
            for k in range(1, min(n, 41)):
                gap = number(raw[f"ICI{k}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
                clicks.append(clicks[-1] + gap)
            focal, whale, ident = (number(raw[key]) for key in ("Focal", "Whale", "IDN"))
            role = "?"
            if focal == 1 and whale == 1 and ident not in (None, 0):
                role = "B"
            if focal == 0 and whale is not None and whale >= 2 and ident == 0:
                role = "A"
            yield Row(line, raw["Tag"], raw["Bout"], role, n, clicks, gaps)


def get_pressure(root, name):
    filename = name + "prh10.mat"
    manifest = json.loads((HERE / "pins.json").read_text())
    file = root / filename
    assert hashlib.sha256(file.read_bytes()).hexdigest() == manifest[filename], filename
    return loadmat(file, variable_names=["p"])["p"].ravel()


def candidate(row):
    for k in range(2, min(8, len(row.clicks))):
        lo, hi = sorted(row.gaps[k-2:k])
        if D(".03") <= lo and hi <= D(".3") and hi <= D("1.2") * lo:
            return row.clicks[k], (lo + hi) / 2, k
    return None


def witness(a, k, b, marks, h, t, alternate, margin):
    if b is None or k + 1 == len(a.clicks) or len(b.clicks) < 3:
        return False
    if not (b.start + margin <= a.clicks[k+1] <= h and b.clicks[1] <= h):
        return False
    a_marks = [x for x in a.clicks if x <= h]
    b_marks = [x for x in b.clicks if x <= h]
    third = [x for x, line in marks if min(a.start, b.start) - margin <= x <= h + margin
             and line not in (a.line, b.line)]
    if any(abs(x-y) <= margin for x in a_marks for y in b_marks):
        return False
    if any(abs(x-y) <= margin for x in a_marks + b_marks for y in third):
        return False
    return not any(b.complete and other.n == b.n and all(abs(x-y) <= D(".002")
                   for x, y in zip(other.gaps, b.gaps)) for other in alternate)


def build(rows, root):
    trials, counts = [], {}
    for tag, (name, on, off, peers) in TAGS.items():
        pressure = get_pressure(root, name)
        by_bout = defaultdict(list)
        for row in rows:
            if row.tag == tag:
                by_bout[row.bout].append(row)
        other_credits = [r for r in rows if r.tag in peers and r.role == "B" and r.complete]
        tag_marks = sorted((x, r.line) for group in by_bout.values() for r in group for x in r.clicks)
        indices, anchors = {}, []
        count = Counter()
        for bout, group in by_bout.items():
            group.sort(key=lambda r: (r.start, r.line))
            own = [r for r in group if r.role == "B"]
            marks = sorted((x, r.line) for r in group for x in r.clicks)
            indices[bout] = (group, [r.start for r in group], own, [r.start for r in own],
                             marks, [x for x, _ in marks])
            for row in group:
                if row.role != "A":
                    continue
                count["A rows"] += 1
                prefix = candidate(row)
                if prefix is None:
                    count["no regular prefix"] += 1
                else:
                    anchors.append((*prefix, row.line, row))
        last_h = D("-Infinity")
        for t, p, k, _, a in sorted(anchors, key=lambda x: (x[0], x[3])):
            group, starts, own, own_starts, marks, mark_times = indices[a.bout]
            h = t + p * FRACTIONS[-1]
            if t < last_h:
                count["lockout"] += 1
                continue
            i = bisect_left(own_starts, t)
            past = own[max(0, i-2):i]
            if (len(past) < 2 or past[0].start < t-60 or not all(r.complete for r in past)
                    or past[0].clicks[-1] >= past[1].start or past[1].clicks[-1] > t-D(".5")):
                count["B history"] += 1
                continue
            b = own[i] if i < len(own) else None
            if b is not None and b.start == t:
                count["B tie at anchor"] += 1
                continue
            near = marks[bisect_left(mark_times, t-2*p):bisect_right(mark_times, t)]
            if any(line != a.line for _, line in near):
                count["other mark in prefix"] += 1
                continue
            if t < on+30 or h > off-30 or int(t*10) < 0 or int(h*10) >= len(pressure):
                count["attachment"] += 1
                continue
            samples = pressure[int(t*10):int(h*10)+1]
            if not np.all((samples >= 1) & (samples <= 1300)):
                count["depth"] += 1
                continue
            j = bisect_left(starts, h)
            if j == len(starts) or starts[j] > h+10:
                count["follow-up listing"] += 1
                continue
            stops = [(h, "horizon")]
            if k + 1 < len(a.clicks):
                stops.append((a.clicks[k+1], "A click"))
            if b is not None:
                stops.append((b.start, "B onset"))
            for x, line in marks[bisect_right(mark_times, t):]:
                if x > h:
                    break
                if line != a.line and (b is None or line != b.line):
                    stops.append((x, "other mark"))
                    break
            stop = min(x for x, _ in stops)
            causes = [cause for x, cause in stops if x == stop]
            reason = causes[0] if len(causes) == 1 else "stop tie"
            if reason != "B onset":
                b = None
            last_h = h
            count["accepted"] += 1
            count[reason] += 1
            count["no marked A continuation"] += k + 1 == len(a.clicks)
            observed = b is not None and k+1 < len(a.clicks) and a.clicks[k+1] <= h
            clean = [witness(a, k, b, tag_marks, h, t, other_credits, D(m))
                     for m in (".002", ".010")]
            trial = dict(tag=tag, a=a.line, k=k+1, b=b.line if b else None, t=t, p=p,
                         stop=stop, reason=reason, witness=clean, observed=observed,
                         order_margin=a.clicks[k+1]-stop if observed else None,
                         prev=past[1].start, end=past[1].clicks[-1],
                         cycle=past[1].start-past[0].start,
                         others=sum(r.role == "A" for r in group[bisect_left(starts, t-10):bisect_left(starts, t)]),
                         own=i-bisect_left(own_starts, t-60))
            trials.append(trial)
        counts[tag] = dict(count)
    return trials, counts


def design(trials):
    dates, features, labels, exposures = [], [], [], []
    for q in trials:
        t, p, stop = (q[key] for key in ("t", "p", "stop"))
        breaks = {t + p*s for s in FRACTIONS}
        breaks.update(t + i*STEP for i in range(int(p*FRACTIONS[-1]/STEP)+1))
        visible = sorted(x for x in breaks if x < stop)
        cells = list(zip(visible, visible[1:] + [stop]))
        event = q["reason"] == "B onset"
        if event and stop in breaks:
            cells.append((stop, stop))
        for i, (left, right) in enumerate(cells):
            age = float(left - t)
            phase = float((left-t)/p)
            prev = float(left-q["prev"])
            flags = [lo*p <= left-t < hi*p for lo, hi in zip(FRACTIONS, FRACTIONS[1:])]
            features.append([age, age**2, phase, phase**2, float(p), prev,
                             float(left-q["end"]), prev-float(q["cycle"]),
                             np.log1p(q["others"]), np.log1p(q["own"]), *flags])
            dates.append(q["tag"])
            exposures.append(float(right - left))
            labels.append(event and i == len(cells)-1)
    return np.array(dates), np.asarray(features), np.asarray(labels), np.asarray(exposures)


def losses(design_rows, omit=None):
    groups, cols, events, exposure = design_rows
    out = {}
    for group in TAGS:
        test = groups == group
        if group == omit or not events[test].any():
            continue
        train = ~test & (groups != omit)
        if not events[train].any():
            raise ValueError("No training events for " + group)
        weights = exposure[train]
        raw = cols[:, :10]
        mean = np.average(raw[train], axis=0, weights=weights)
        std = np.sqrt(np.average((raw[train] - mean)**2, axis=0, weights=weights))
        raw = (raw - mean) / np.where(std > 0, std, 1)
        raw[:, std == 0] = 0
        result = []
        for flag in (None, 11, 10, 12):
            matrix = np.column_stack((np.ones(len(cols)), raw)) if flag is None else np.column_stack((np.ones(len(cols)), raw, cols[:, flag]))
            x_train, y_train = matrix[train], events[train]
            def objective(beta):
                values = x_train @ beta
                rate = np.exp(np.clip(values, -700, 700))
                delta = weights * rate - y_train
                loss = (weights @ rate - y_train @ values) + .5*(beta[1:] @ beta[1:])
                gradient = x_train.T @ delta
                gradient[1:] += beta[1:]
                return loss, gradient
            fit = minimize(objective, np.zeros(matrix.shape[1]), jac=True, method="BFGS",
                           options={"gtol": 1e-7})
            if not fit.success and np.linalg.norm(fit.jac, ord=np.inf) > 1e-5:
                raise ValueError(f"{group} fit for {flag}: {fit.message}; {fit.jac}")
            score = matrix[test] @ fit.x
            result.append(float((exposure[test] @ np.exp(score) - events[test] @ score)
                                / events[test].sum()))
        out[group] = result
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    trials, counts = build(list(get_rows(args.data / "retag.csv")), args.data)
    design_rows = design(trials)
    groups, x, y, exposure = design_rows
    summary = {}
    for tag, count in counts.items():
        selected = groups == tag
        event_trials = [q for q in trials if q["tag"] == tag and q["b"] is not None]
        flag_rows = [selected & (x[:, i] > 0) for i in (10, 11, 12)]
        summary[tag] = dict(counts=count, exposures=[float(exposure[z].sum()) for z in flag_rows],
                            events=[int(y[z].sum()) for z in flag_rows],
                            witnessed=sum(q["observed"] for q in event_trials),
                            clean=[sum(q["witness"][i] for q in event_trials
                                       if q["t"]+D("1.25")*q["p"] <= q["stop"] < q["t"]+D("1.5")*q["p"])
                                   for i in range(2)])
    out = {"groups": summary, "loss_order": ["baseline", "overdue", "early", "late"]}
    if args.cases:
        args.cases.write_text(json.dumps({"trials": trials, **out}, default=str, indent=2),
                              encoding="utf-8")
    print(json.dumps(out, indent=2))
    if sum(np.any(y[groups == tag]) for tag in TAGS) >= 2:
        fitted = losses(design_rows)
        omitted = max(TAGS, key=lambda tag: int(y[groups == tag].sum()))
        deletions = {tag: losses(design_rows, tag) for tag in TAGS
                     if sum(np.any(y[groups == q]) for q in TAGS if q != tag) >= 2}
        print(json.dumps({"held": fitted, "dominant_group": omitted, "deletions": deletions},
                         indent=2))
    else:
        print("Fewer than two groups with events: no held-out fit")


if __name__ == "__main__":
    main()
