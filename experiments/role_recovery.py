"""T-1262. Reconstruct #1246 and test timing interactions with two role histories."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np


EXT = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"


def read(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Check the release of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@dataclass(frozen=True)
class Call:
    row: int
    start: float
    duration: float
    last_gap: float
    count: int
    role: int

    @property
    def end(self):
        return self.start + self.duration


@dataclass(frozen=True)
class Window:
    day: str
    tag: str
    rec: str
    p: Call
    q: Call
    a: Call
    b: Call | None
    x: Call

    @property
    def repeat(self):
        return self.q.role == self.a.role

    @property
    def switch(self):
        return self.x.role != self.a.role

    @property
    def pauses(self):
        return (self.q.start - self.p.end, self.a.start - self.q.end, self.x.start - self.a.end)


def windows(path, details):
    data = read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    context = read(EXT / "retag_context.csv",
                   "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    tags = read(EXT / "deployments.csv",
                "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    date = {r["tag"]: r["date"] for r in tags}
    records = defaultdict(list)
    for i, (r, c) in enumerate(zip(data, context, strict=True), 2):
        if int(c["row"]) != i or r["Tag"] != c["tag"] or (r["Focal"] == "1.0") != (r["Whale"] == "1"):
            raise ValueError(f"Check join and role at source row {i}")
        records[r["Tag"], r["REC"]].append((float(r["TsTo"]), i, r, c))

    rows, audit = [], Counter()
    for (tag, rec), marks in sorted(records.items()):
        freq = Counter(t for t, *_ in marks)
        history = []
        excluded = Counter()
        for t, i, r, c in sorted(marks):
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]
            reason = next((name for name, bad in (
                ("tie", freq[t] != 1), ("role", r["Focal"] not in ("0.0", "1.0")),
                ("motion", c["motion"] != "ok"), ("dual_unknown", not c["dual_credit"]),
                ("dual", c["dual_credit"] != "0"),
                ("gap", not 2 <= n <= 41 or min(gaps, default=0) <= 0),
                ("duration", abs(sum(gaps) - float(r["Duration"])) > .0001),
            ) if bad), None)
            if reason:
                excluded[reason] += 1
                history.clear()
                continue
            if history and t - history[-1].start > 10:
                history.clear()
            if not history:
                audit["segments"] += 1
            x = Call(i, t, sum(gaps), gaps[-1], n, int(r["Whale"]))
            if len(history) >= 3:
                p, q, a = history[-3:]
                if p.end > q.start or q.end > a.start or a.end > t:
                    audit["overlap"] += 1
                else:
                    b = next((r for r in reversed(history) if r.role != a.role), None)
                    if b and b.end > a.start:
                        audit["unfinished_B"] += 1
                        b = None
                    rows.append(Window(date[tag], tag, rec, p, q, a, b, x))
            else:
                audit["short_history"] += 1
            history.append(x)
        audit.update(excluded)
        if details:
            print("view", date[tag], tag, rec, min(freq), max(freq), len(marks), dict(excluded))
    print("input rows, tags, REC groups", len(data), len(date), len(records), dict(audit))
    print("eligible, switches", len(rows), sum(w.switch for w in rows))
    if (len(rows), sum(w.switch for w in rows)) != (970, 401):
        raise ValueError("Reference sample differs from #1246")
    return rows, {min(t for t in date if date[t] == day) for day in set(date.values())}


def features(w, advance, model):
    """Return main effects and timing variables eligible for a repeat interaction."""
    p, q, a, b = w.p, w.q, w.a, w.b
    at = a.end + .25 if advance else w.x.start
    base = [a.role == 1, a.count, math.log(a.duration), len({p.role, q.role, a.role}),
            w.repeat, w.repeat and p.role == q.role]
    timing = [math.log1p(a.start - q.end), math.log(a.last_gap)]
    if not advance:
        timing.insert(0, math.log1p(at - a.end))
    if model == "pause":
        return base, timing[:1]
    base.extend(timing)
    if not advance and model in ("curve", "both"):
        base.append(math.exp(a.end - at))
    if model == "both":
        base.extend([True, b.role == 1, math.log1p(at - b.end),
                     math.exp(b.end - at)] if b else [0.] * 4)
    return base, timing


def predict(x, y, day):
    """Held-date clipped linear probabilities. Give each training day equal weight."""
    dates, counts = np.unique(day, return_counts=True)
    prob = np.empty(len(y))
    for d in dates:
        test = day == d
        train = ~test
        wt = 1 / (counts[day[train]] * (len(dates) - 1))
        mean = wt @ x[train]
        scale = np.sqrt(wt @ ((x[train] - mean) ** 2))
        z = (x - mean) / np.where(scale > 1e-10, scale, 1.)
        design = z[train].T * wt
        intercept = wt @ y[train]
        penalty = .05 * np.eye(x.shape[1])
        beta = np.linalg.solve(design @ z[train] + penalty, design @ (y[train] - intercept))
        prob[test] = intercept + z[test] @ beta
    return prob.clip(0, 1)


def deletion_gains(day, y, base, extra):
    """Drop a date before refitting all remaining folds, including their scaling."""
    for i in np.unique(day):
        keep = day != i
        _, subday, counts = np.unique(day[keep], return_inverse=True, return_counts=True)
        loss = []
        for x in (base, extra):
            e = (predict(x[keep], y[keep], subday) - y[keep]) ** 2
            loss.append(np.mean(np.bincount(subday, weights=e) / counts))
        yield loss[0] - loss[1]


def rotated(repeat, groups):
    """Right shifts in sorted tag/REC order. Constant groups consume no draws."""
    rng = random.Random(1246)
    for _ in range(199):
        other = repeat.copy()
        for g in groups:
            other[g] = np.roll(repeat[g], rng.randrange(len(g)))
        yield other


def score(rows, name, model="both", *, advance=False, return_b=False, full=False,
          rotate=False, details=False, show_shifts=False):
    dates, day, n = np.unique([w.day for w in rows], return_inverse=True, return_counts=True)
    y = np.array([w.x.role == w.b.role if advance or return_b else w.switch for w in rows], float)
    repeat = np.array([w.repeat for w in rows], float)
    base, timing = map(np.array, zip(*(features(w, advance, model) for w in rows)))

    def expanded(modifier):
        return predict(np.column_stack((base, timing * modifier[:, None])), y, day)

    def daily(loss):
        return np.bincount(day, weights=loss) / n

    p0 = predict(base, y, day)
    # The reference contrast adds the pause alone, without multiplication.
    p1 = expanded(np.ones_like(repeat) if model == "pause" else repeat)
    err0, err1 = (p0 - y) ** 2, (p1 - y) ** 2
    gain = daily(err0 - err1)
    print(name, "n yes repeat days", len(y), int(y.sum()), int(repeat.sum()), len(n),
          "losses gain wins pooled_gain", f"{daily(err0).mean():.8f} {daily(err1).mean():.8f}",
          f"{gain.mean():+.8f}", sum(gain > 0), f"{(err0 - err1).mean():+.8f}")
    if full:
        # Post hoc. Duplicate timing columns to halve their effective ridge penalty.
        dup_loss = daily((expanded(np.ones_like(repeat)) - y) ** 2)
        dup_gain = daily(err0) - dup_loss
        print("diagnostic", name, "duplicate timing only, loss gain wins",
              f"{dup_loss.mean():.8f} {dup_gain.mean():+.8f}", sum(dup_gain > 0))
        extra = np.column_stack((base, timing * repeat[:, None]))
        for i, omit in enumerate(deletion_gains(day, y, base, extra)):
            test = day == i
            print("day", name, dates[i], n[i], int(y[test].sum()), f"{err0[test].mean():.7f}",
                  f"{err1[test].mean():.7f} {gain[i]:+.7f} omit_refit {omit:+.7f}")
    if not (full or rotate):
        return
    groups = defaultdict(list)
    for i, w in enumerate(rows):
        groups[w.tag, w.rec].append(i)
        if details:
            print("case", name, w.day, w.tag, w.rec, w.p.row, w.q.row, w.a.row,
                  w.b.row if w.b else "-", w.x.row, int(w.repeat), int(y[i]),
                  f"{p0[i]:.15f} {p1[i]:.15f} {err0[i]-err1[i]:+.12f}")
    movable = [g for g in groups.values() if np.ptp(repeat[g])]
    shifts = [daily(err0 - (expanded(other) - y) ** 2).mean()
              for other in rotated(repeat, movable)]
    if show_shifts:
        print("shift_gains", name, *(f"{s:+.8f}" for s in shifts))
    print("rotate", name, "groups movable_groups movable_rows",
          len(groups), len(movable), sum(map(len, movable)),
          "mean gain", f"{np.mean(shifts):+.8f}", "tail",
          f"{1 + sum(s >= gain.mean() for s in shifts)}/200")


def main(path, details):
    rows, first = windows(path, details)
    for model in ("pause", "additive", "curve"):
        score(rows, model, model)
    known = [w for w in rows if w.b]
    later = [w for w in known if w.x.start > w.a.end + .25]
    for repeated in (False, True):
        subset = [w for w in rows if w.repeat == repeated]
        named = [w for w in known if w.repeat == repeated]
        waiting = [w for w in later if w.repeat == repeated]
        print("repeat", int(repeated), "arrivals switches no_B known_B_X_by_250ms",
              len(subset), sum(w.switch for w in subset), len(subset) - len(named),
              len(named) - len(waiting), "later A B third", len(waiting),
              sum(not w.switch for w in waiting), sum(w.x.role == w.b.role for w in waiting),
              sum(w.x.role not in (w.a.role, w.b.role) for w in waiting))
    for w in later:
        hidden = replace(w, x=None)
        if features(hidden, True, "both") != features(w, True, "both"):
            raise ValueError("Advance features depend on the arriving call")
    score(known, "known_B")
    # Post hoc. Hold the 714 rows and B target fixed when changing the deadline.
    score(later, "diagnostic_B_at_arrival", return_b=True)
    for label, sample, advance in (("arrival", rows, False), ("advance", later, True)):
        score(sample, label, advance=advance, full=True, details=details)
        score([w for w in sample if w.tag in first], label + "_one_tag", advance=advance)
        score([w for w in sample if min(w.pauses) >= .1], label + "_clear", advance=advance)
        # Post hoc. The logged final gap can be just a fraction of a millisecond.
        print("sub_ms_A", label, [w.a.row for w in sample if w.a.last_gap < .001])
        score([w for w in sample if w.a.last_gap >= .001], label + "_gap_check",
              advance=advance, rotate=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--details", action="store_true", help="recording inventory and every held-out prediction")
    args = parser.parse_args()
    main(args.retagged, args.details)
