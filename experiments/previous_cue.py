"""Can the #13 and #18 listener forecasts tell the current call from the one before it?

See previous-cue-plan.md. The eligible forecasts, predictors, targets and ridge fits
come unchanged from recipient_turn.py (#13) and acceleration.py (#18).
"""
import argparse
import contextlib
import csv
import io
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import importlib.util

import numpy as np


def _load(name):
    """Import a sibling script unchanged; python -I leaves the folder off sys.path."""
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


acc = _load("acceleration")
rt = _load("recipient_turn")

WINDOW = Decimal(10)


def s01_calls(root):
    """Every S01 row on the seven primary tags, with its recording and opening."""
    calls = {}
    path = rt.checked(root, "S01/sperm-whale-dialogues.csv")
    with path.open(newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            clicks = tuple(accumulate(gaps, initial=Decimal(r["TsTo"])))
            calls[row] = dict(rec=r["REC"], tag=r["REC"][2:6], role=int(r["Whale"]),
                              clicks=clicks)
    return calls


def previous_cue(calls, by_rec, row, spaced, window=WINDOW, same_role=False):
    """Latest earlier non-wearer opening in the same REC, fifth click before our first."""
    now = calls[row]
    first = now["clicks"][0]
    best = None
    for other in by_rec[now["rec"]]:
        c = calls[other]
        if other == row or c["role"] == 1 or len(c["clicks"]) < 5:
            continue
        if same_role and c["role"] != now["role"]:
            continue
        fifth = c["clicks"][4]
        if not (fifth < first and first - fifth <= window):
            continue
        if spaced and min(c["clicks"][k+1] - c["clicks"][k] for k in range(4)) < Decimal(".015"):
            continue
        if acc.possible_copy(c["clicks"][:5], now["clicks"][:5]):
            continue
        if best is None or (fifth, other) > (calls[best]["clicks"][4], best):
            best = other
    if best is None:
        return None
    c = calls[best]
    return best, c["clicks"][4] - c["clicks"][0] >= Decimal(".5")


# ---------- the two studies, in a common form ----------

class Study:
    """Rows, dates, current slow labels, predictors, targets and a fitting rule."""

    def __init__(self, name, rows, days, slow, x, y, blocks, spaced, fit, loss):
        self.name, self.rows, self.days = name, np.array(rows), np.array(days)
        self.slow, self.x, self.y = np.array(slow, bool), np.array(x, float), np.array(y, float)
        self.blocks, self.spaced, self.fit, self.loss = np.array(blocks), spaced, fit, loss


def turn_study(root):
    calls = rt.dialogues(root)
    events = []
    for tag, day in rt.PRIMARY.items():
        events.extend(rt.select(root, tag, day, calls[tag])[0])

    def fit(x, y, days):
        return rt.predict(x, y, days)

    return Study("#13 turn", [e.row for e in events], [e.day for e in events],
                 [e.slow for e in events], [e.history for e in events],
                 [e.turn for e in events], [e.day for e in events], True, fit,
                 lambda p, y: np.abs(p - y))


def activity_study(root):
    with contextlib.redirect_stdout(io.StringIO()):
        sample = acc.events(root)[0]

    def fit(x, y, days):
        """acceleration.predict with arbitrary columns: ridge 10, fold standardization."""
        out = np.empty_like(y)
        slopes = {}
        for day in sorted(set(days)):
            train = days != day
            scale = x[train].std(axis=0)
            scale[scale == 0] = 1
            z = (x - x[train].mean(axis=0)) / scale
            intercept = y[train].mean()
            beta = np.linalg.solve(z[train].T @ z[train] + 10*np.eye(x.shape[1]),
                                   z[train].T @ (y[train] - intercept))
            out[~train] = intercept + z[~train] @ beta
            slopes[day] = beta[-1] / scale[-1]
        return out, slopes

    return Study("#18 activity", [e.row for e in sample], [e.date for e in sample],
                 [not e.fast for e in sample], [e.features for e in sample],
                 [e.target for e in sample], [f"{e.date}|{e.block}" for e in sample], False, fit,
                 lambda p, y: (p - y) ** 2)


# ---------- scoring ----------

def date_mean(days, values):
    return np.mean([values[days == d].mean() for d in sorted(set(days))])


def errors(study, mask, columns):
    x = study.x[mask]
    if columns:
        x = np.column_stack([x, *columns])
    pred, slopes = study.fit(x, study.y[mask], study.days[mask])
    return study.loss(pred, study.y[mask]), slopes


def rotation_mean(study, prev, comparable):
    """Exact mean disagreements when the current labels are shifted as in the original."""
    total = 0.0
    groups = defaultdict(list)
    for i, key in enumerate(study.blocks):
        groups[key].append(i)
    for idx in groups.values():
        idx = np.array(idx)
        labels = study.slow[idx]
        shifts = [np.roll(labels, k) for k in range(len(idx))]
        here = comparable[idx]
        total += np.mean([np.sum((s != prev[idx]) & here) for s in shifts])
    return total


def conditional_rotations(study, mask, prev, observed_u, err_p, draws=999):
    days = study.days[mask]
    cur, before = study.slow[mask], prev[mask]
    strata = defaultdict(list)
    for i, (d, p) in enumerate(zip(days, before)):
        strata[d, p].append(i)
    rng = np.random.default_rng(0)
    null = []
    base = date_mean(days, err_p)
    for _ in range(draws):
        shifted = cur.copy()
        for idx in strata.values():
            shifted[idx] = np.roll(cur[idx], rng.integers(len(idx)))
        e, _ = errors(study, mask, [before, shifted])
        null.append(base - date_mean(days, e))
    null = np.array(null)
    tail = (1 + np.sum(null >= observed_u - 1e-12)) / (draws + 1)
    return null.mean(), tail


def analyse(study, calls, by_rec, label, details, window=WINDOW, same_role=False,
            movement=True):
    n = len(study.rows)
    found = [previous_cue(calls, by_rec, r, study.spaced, window, same_role)
             for r in study.rows]
    comparable = np.array([f is not None for f in found])
    prev = np.array([f[1] if f else False for f in found])
    prev_row = [f[0] if f else None for f in found]
    disagree = comparable & (prev != study.slow)
    print(f"\n== {study.name} · {label}: {n} forecasts, {comparable.sum()} comparable, "
          f"{(comparable & ~disagree).sum()} agree, {disagree.sum()} disagree")
    print("date        scored comparable agree disagree  (current slow / fast among comparable)")
    for d in sorted(set(study.days)):
        m = study.days == d
        c = m & comparable
        print(f"{d} {m.sum():6} {c.sum():10} {(c & ~disagree).sum():5} {(m & disagree).sum():8}"
              f"   {np.sum(c & study.slow):3} / {np.sum(c & ~study.slow):3}")
    dates_with = len(set(study.days[disagree]))
    expected = rotation_mean(study, prev, comparable)
    print(f"Disagreement dates: {dates_with}. Expected disagreements under the original "
          f"rotations: {expected:.2f}")
    rows = [(study.days[i], int(study.rows[i]), prev_row[i], int(study.slow[i]), int(prev[i]))
            for i in np.flatnonzero(disagree)]
    print("disagreement rows (date, row, previous row, current slow, previous slow):")
    for r in rows:
        print("  ", *r)
    gap = disagree.sum() < 20 or dates_with < 4
    print("Identification:", "GAP (fewer than 20 disagreements or 4 dates)" if gap else "ok")
    out = dict(rows={r[1] for r in rows}, gap=gap)
    if not movement:
        return out

    mask = comparable
    days = study.days[mask]
    cur, before = study.slow[mask], prev[mask]
    e_h, _ = errors(study, mask, [])
    e_c, slopes_c = errors(study, mask, [cur])
    e_p, _ = errors(study, mask, [before])
    e_b, _ = errors(study, mask, [before, cur])
    scores = {k: date_mean(days, v) for k, v in
              (("H", e_h), ("C", e_c), ("P", e_p), ("B", e_b))}
    u, dd = scores["P"] - scores["B"], scores["P"] - scores["C"]
    print("Comparable-subset date means: " +
          " ".join(f"{k} {v:.6f}" for k, v in scores.items()))
    print(f"U = P - B = {u:+.6f}; D = P - C = {dd:+.6f}; C vs H {scores['H'] - scores['C']:+.6f}")
    print("date          n  disagree   U_date")
    for d in sorted(set(days)):
        m = days == d
        print(f"{d} {m.sum():5} {np.sum(m & (cur != before)):9} {e_p[m].mean() - e_b[m].mean():+.6f}")
    for d in sorted(set(days)):
        keep = mask & (study.days != d)
        k = study.days[keep]
        ep, _ = errors(study, keep, [prev[keep]])
        eb, _ = errors(study, keep, [prev[keep], study.slow[keep]])
        print(f"Without {d}: U {date_mean(k, ep) - date_mean(k, eb):+.6f}")
    mean, tail = conditional_rotations(study, mask, prev, u, e_p)
    print(f"Conditional rotation: null mean {mean:+.6f}, upper tail {tail:.3f}")
    out.update(u=u, d=dd, tail=tail)

    if study.name.startswith("#13"):
        # Substituting the previous label moves one prediction by at most |slope|.
        for name, slope_of in (("comparable-subset fit", slopes_c),
                               ("published full-sample fit", full_slopes(study))):
            per_date = []
            for d in sorted(set(days)):
                m = days == d
                per_date.append(abs(slope_of[d]) * np.sum(m & (cur != before)) / m.sum())
            print(f"Bound on |change in date-mean MAE| from substitution ({name}): "
                  f"{np.mean(per_date):.4f} deg")
    if details:
        print("date row previous_row current_slow previous_slow err_H err_C err_P err_B")
        for j, i in enumerate(np.flatnonzero(mask)):
            print(study.days[i], study.rows[i], prev_row[i], int(study.slow[i]), int(prev[i]),
                  *(f"{v[j]:.6f}" for v in (e_h, e_c, e_p, e_b)))
    return out


def full_slopes(study):
    _, slopes = study.fit(np.column_stack((study.x, study.slow)), study.y, study.days)
    return slopes


def main(root, details):
    calls = s01_calls(root)
    by_rec = defaultdict(list)
    for row, c in calls.items():
        by_rec[c["rec"]].append(row)
    results = {}
    for make in (turn_study, activity_study):
        study = make(root)
        results[study.name] = analyse(study, calls, by_rec, "primary (10 s, any role)", details)
        analyse(study, calls, by_rec, "same local role", False, same_role=True, movement=False)
        analyse(study, calls, by_rec, "20 s window", False, window=Decimal(20), movement=False)
    a, b = (results[k]["rows"] for k in results)
    print(f"\nDistinct disagreement rows across both studies: {len(a | b)} "
          f"({len(a & b)} shared)")
    for name, r in results.items():
        if r["gap"]:
            verdict = "identification gap"
        elif r["u"] > 0 and r["d"] > 0 and r["tail"] <= .05:
            verdict = "candidate current-specific gain (check date deletions above)"
        else:
            verdict = "no current-specific gain"
        print(f"Verdict {name}: {verdict}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of the S01 and S06 directories")
    parser.add_argument("--details", action="store_true", help="list every comparable forecast")
    args = parser.parse_args()
    main(args.root, args.details)
