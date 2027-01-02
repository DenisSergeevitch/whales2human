"""Reconstruct T-2907 and audit late marked onsets at observation edges."""
import argparse
import hashlib
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd
from scipy.stats import t as student

DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
GAP = 480
MIN_MARKS = 302
HORIZON = 300
EARLIEST = 25
CUTS = (0.50, 0.65, 0.80)
KNOTS = (12, 16, 20, 30, 45, 60, 120)
KEY = ["tag", "anchor", "minute"]
EXPOSURE = Path(__file__).with_name("exposed.txt")
COLUMNS = [*KEY, "sea", "date", "deepest", "last", "complete", "label", "short", "horizon"]


def sea(tag):
    # Regional assignment transcribed from the pinned T-2907 scorer.
    if tag.startswith("pm"):
        return "Kaikoura" if tag.startswith("pm13") else "Azores"
    year, day = int(tag[2:4]), int(tag[5:8])
    if year in (1, 2, 3):
        if tag[:8] in ("sw01_265", "sw03_247", "sw03_249", "sw03_253"):
            return "Mediterranean"
        return "Delaware" if year == 3 and 190 <= day <= 210 else "Gulf of Mexico"
    dominica = year in (14, 15, 17) or year == 16 and day != 131 or year == 18 and day < 200
    if tag != "sw16_134a" and dominica:
        return "Dominica"
    if year in (5, 9, 10, 16) or tag[:8] in ("sw19_253", "sw19_259"):
        return "Norway"
    return "Azores"


def load(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("clall.txt SHA-256 does not match the frozen input")
    exposed = set(EXPOSURE.read_text(encoding="utf-8").split())
    table = pd.read_csv(path, sep=" ").dropna()
    table = table.loc[~table.tag.isin(exposed), ["tag", "sss", "z"]]
    table = table.loc[np.isfinite(table.sss) & np.isfinite(table.z)]
    table = table.drop_duplicates(["tag", "sss"]).sort_values(["tag", "sss"])
    return {
        tag: (group.sss.to_numpy(), group.z.to_numpy())
        for tag, group in table.groupby("tag", sort=False)
    }


def opportunities(tag, times, depth, edge, earliest=EARLIEST, completed_only=False):
    """Generate observable-prefix rows, with unknown targets encoded as -1."""
    end = np.searchsorted(times, edge, side="right")
    marks = times[:end]
    splits = np.r_[0, np.flatnonzero(np.diff(marks) >= GAP) + 1, end]
    starts, stops = splits[:-1], splits[1:]
    qualified = stops - starts >= MIN_MARKS
    hunts = list(zip(starts[qualified], stops[qualified]))
    unresolved_start = (
        marks[starts[-1]]
        if end and not qualified[-1] and edge - marks[-1] < GAP
        else np.inf
    )
    region = sea(tag)
    date = f"{region} {tag[:8]}"
    rows = []
    for idx, (start, stop) in enumerate(hunts):
        anchor = marks[stop - 1]
        complete = idx + 1 < len(hunts)
        if completed_only and not complete:
            break
        next_start = marks[hunts[idx + 1][0]] if complete else np.inf
        edge_minutes = (edge - anchor) / 60
        next_minutes = (next_start - anchor) / 60
        stop_before = min(int(np.floor(edge_minutes)) + 1, next_minutes)
        minutes = np.arange(earliest, int(np.ceil(stop_before)))
        if not len(minutes):
            continue
        interior = (marks[stop:] - anchor) / 60
        last_index = np.searchsorted(interior, minutes, side="right")
        after_last = minutes - np.r_[0, interior][last_index]
        deepest = float(depth[start:stop].max()) / 1000
        last = depth[stop - 1] / 1000
        for minute in minutes[after_last >= GAP / 60]:
            positive = next_minutes - minute <= HORIZON / 60
            short = (unresolved_start - anchor) / 60 <= minute + HORIZON / 60
            short = bool(short and unresolved_start > anchor + minute * 60)
            horizon = minute + HORIZON / 60 > edge_minutes
            label = 1 if positive else -1 if short or horizon else 0
            rows.append((tag, anchor, minute, region, date, deepest, last,
                         complete, label, short and not positive, horizon and not positive))
    return rows


def features(rows):
    clock = np.log(rows.minute.to_numpy())
    terms = [clock, *(np.maximum(0, clock - np.log(knot)) for knot in KNOTS)]
    return np.column_stack([*terms, rows.deepest, rows["last"]])


def predict(training, test):
    x, y = features(training), training.label.to_numpy()
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale <= 0.000001] = 1
    observed = np.column_stack([np.ones(len(x)), (x - center) / scale])
    target = np.column_stack([np.ones(len(test)), (features(test) - center) / scale])
    coef = np.zeros(observed.shape[1])
    penalty = np.diag([0] + [1] * x.shape[1])
    for _ in range(60):
        fitted = 1 / (1 + np.exp(-np.clip(observed @ coef, -30, 30)))
        curvature = fitted * (1 - fitted)
        step = np.linalg.solve(
            (observed * curvature[:, None]).T @ observed + penalty,
            observed.T @ (y - fitted) - penalty @ coef,
        )
        coef += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return 1 / (1 + np.exp(-np.clip(target @ coef, -30, 30))), y.mean()


def add_forecasts(full):
    full = full.copy()
    training = full.loc[full.complete]
    for region in full.sea.unique():
        use = full.sea.eq(region)
        full.loc[use, "clock"], full.loc[use, "constant"] = predict(
            training.loc[training.sea.ne(region)], full.loc[use]
        )
    return full


def bounds(rows, equal_dates=False):
    if rows.empty:
        return np.full((4, 2), np.nan)
    probability = rows[["clock", "constant"]].to_numpy()
    labels = rows.label.to_numpy()
    low = np.where(labels < 0, 0, labels)
    high = np.where(labels < 0, 1, labels)
    weights = 1 / rows.groupby("date").date.transform("size").to_numpy() if equal_dates else None
    errors_low = (probability - low[:, None]) ** 2
    errors_high = (probability - high[:, None]) ** 2
    metrics_low = np.column_stack([low, errors_low, errors_low[:, 1] - errors_low[:, 0]])
    metrics_high = np.column_stack([high, errors_high, errors_high[:, 1] - errors_high[:, 0]])
    return np.column_stack([
        np.average(np.minimum(metrics_low, metrics_high), weights=weights, axis=0),
        np.average(np.maximum(metrics_low, metrics_high), weights=weights, axis=0),
    ])


def compact(rows):
    n = len(rows)
    n_tags = rows.tag.nunique()
    n_dates = rows.date.nunique()
    n_rests = rows[["tag", "anchor"]].drop_duplicates().shape[0]
    n_pos, n_neg, n_unknown = (int(rows.label.eq(i).sum()) for i in (1, 0, -1))
    return f"{n} minutes, {n_rests} rests, {n_tags} tags, {n_dates} dates, +/-/? {n_pos}/{n_neg}/{n_unknown}"


def show(title, rows, equal_dates=False):
    values = bounds(rows, equal_dates)
    rate, clock, const, gain = (f"[{l:.6f},{h:.6f}]" for l, h in values)
    print(f"{title}: {compact(rows)} rate {rate} clock {clock} constant {const} difference {gain}")
    return values


def delta(rows):
    return rows.loc[rows.complete_cut, "label_full"].mean() - rows.label_full.mean()


def jackknife(panels):
    dates = sorted(set().union(*(set(rows.date) for rows in panels)))
    point = np.mean([delta(rows) for rows in panels])
    estimates = np.array([
        np.mean([delta(rows.loc[rows.date.ne(date)]) for rows in panels]) for date in dates
    ])
    n = len(estimates)
    if n < 3 or not np.isfinite(estimates).all():
        return point, np.nan, np.nan
    spread = student.ppf(0.975, n - 1) * np.sqrt((n - 1) / n * ((estimates - estimates.mean()) ** 2).sum())
    return point, point - spread, point + spread


def real_difference(rows, equal_dates=False):
    complete = bounds(rows.loc[rows.complete], equal_dates)[0, 0]
    low, high = bounds(rows, equal_dates)[0]
    return complete - high, complete - low


def cut_panel(data, full, fraction):
    cut_rows = []
    for tag, (times, depth) in data.items():
        edge = times[0] + fraction * (times[-1] - times[0])
        cut_rows.extend(opportunities(tag, times, depth, edge))
    cut = pd.DataFrame(cut_rows, columns=COLUMNS)
    joined = cut.merge(
        full[[*KEY, "label", "clock", "constant"]], on=KEY, how="left",
        suffixes=("_cut", "_full"), validate="one_to_one",
    ).rename(columns={"complete": "complete_cut"})
    missing = joined.label_full.isna()
    unknown = joined.label_full.eq(-1)
    print(f"Cut {fraction:.2f} unmatched {missing.sum()} full-list-unknown {unknown.sum()}")
    matched = joined.loc[~missing & ~unknown].copy()
    known_cut = matched.label_cut.ge(0)
    if not matched.loc[known_cut, "label_cut"].eq(matched.loc[known_cut, "label_full"]).all():
        raise ValueError(f"cut {fraction:.2f} disagrees with a known full-list outcome")
    if not matched.loc[matched.complete_cut, "label_cut"].ge(0).all():
        raise ValueError(f"cut {fraction:.2f} has an unresolved complete-rest outcome")
    show("  Known full-list reference", matched.assign(label=matched.label_full))
    show("  Cut complete-rest only", matched.loc[matched.complete_cut].assign(label=lambda r: r.label_cut))
    show("  Cut edge-aware", matched.assign(label=matched.label_cut))
    lost = matched.loc[~matched.complete_cut, "label_full"]
    print(f"  Lost full-list positives {int(lost.sum())} negatives {int(lost.eq(0).sum())}")
    return matched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--all-unexposed", action="store_true", help="post hoc 118-tag cohort")
    args = parser.parse_args()
    raw = load(args.source)
    original_rows = []
    for tag, (times, depth) in raw.items():
        original_rows.extend(opportunities(tag, times, depth, times[-1], earliest=8, completed_only=True))
    original = pd.DataFrame(original_rows, columns=COLUMNS)
    tags = set(original.tag)
    data = raw if args.all_unexposed else {tag: pair for tag, pair in raw.items() if tag in tags}
    if args.all_unexposed:
        if len(data) != 118:
            raise ValueError("Expected 118 unexposed tags in the pinned release")
        print(f"Post hoc cohort: {len(data)} unexposed tags, {len(data) - len(tags)} added")
    print("Original cohort", compact(original))
    if (len(original), len(tags), original.date.nunique(),
        original[["tag", "anchor"]].drop_duplicates().shape[0]) != (13498, 104, 78, 788):
        raise ValueError("T-2907 original audit counts did not reproduce")
    full_rows = []
    for tag, (times, depth) in data.items():
        full_rows.extend(opportunities(tag, times, depth, times[-1]))
    full = add_forecasts(pd.DataFrame(full_rows, columns=COLUMNS))
    parent = original.loc[original.minute.ge(EARLIEST), [*KEY, "label"]]
    rebuilt = full.loc[full.complete, [*KEY, "label"]]
    pd.testing.assert_frame_equal(parent.reset_index(drop=True), rebuilt.reset_index(drop=True))
    if args.all_unexposed:
        print("New-tag terminal minutes:", compact(full.loc[~full.tag.isin(tags)]))
    complete = show("Real complete-rest only", full.loc[full.complete])
    gain = complete[3, 0] / complete[2, 0]
    print(f"Parent relative Brier gain {gain:+.6f}")
    if round(complete[0, 0] * 100) != 8 or round(gain * 100, 1) != -0.7:
        raise ValueError("T-2907 published minute-weighted late rate or gain did not reproduce")
    show("Real added terminal only", full.loc[~full.complete])
    show("Real edge-aware", full)
    show("Real complete-rest only, date-weighted scoring", full.loc[full.complete], equal_dates=True)
    show("Real edge-aware, date-weighted scoring", full, equal_dates=True)
    actual = real_difference(full)
    print(f"Real complete-minus-edge rate [{actual[0]:+.6f},{actual[1]:+.6f}]")
    date_low, date_high = real_difference(full, equal_dates=True)
    print(f"Date-weighted real rate difference [{date_low:+.6f},{date_high:+.6f}]")
    print(f"Unknown flags horizon {full.horizon.sum()}, short {full.short.sum()}, both {(full.horizon & full.short).sum()}")
    print("Real coverage by sea")
    for region, block in full.groupby("sea"):
        print(f"  {region}: {compact(block)}; added {int((~block.complete).sum())}")
    panels = []
    tests = []
    for fraction in CUTS:
        panel = cut_panel(data, full, fraction)
        panels.append(panel)
        outcome = jackknife([panel])
        tests.append(outcome)
        print("  Rate difference and 95% date interval " + " ".join(f"{v:+.6f}" for v in outcome))
    pooled = jackknife(panels)
    print("Mean cut rate difference and 95% common-date interval " + " ".join(f"{v:+.6f}" for v in pooled))
    largest = full.groupby("date").size().sort_index().idxmax()
    print(f"Largest date {largest} and sea omissions (real lower/upper, mean cut difference)")
    omissions = [("largest date", full.date.ne(largest), [r.date.ne(largest) for r in panels])]
    for region in sorted(full.sea.unique()):
        omissions.append((region, full.sea.ne(region), [r.sea.ne(region) for r in panels]))
    for title, keep, panel_keeps in omissions:
        low, high = real_difference(full.loc[keep])
        point = np.mean([delta(r.loc[m]) for r, m in zip(panels, panel_keeps)])
        print(f"  {title}: {low:+.6f} {high:+.6f} {point:+.6f}")
    print("Date denominators (real +/-/? and artificial cut known/lost)")
    for date, block in full.groupby("date"):
        counts = [panel.loc[panel.date.eq(date), "complete_cut"] for panel in panels]
        cuts = " ".join(f"{len(rows)}/{(~rows).sum()}" for rows in counts)
        print(f"  {date}: {compact(block)}; cuts {cuts}")
    if actual[0] > 0.03 and pooled[1] > 0.03:
        verdict = "material inflation supported"
    elif -0.03 < actual[0] <= actual[1] < 0.03 and all(-0.03 < v[1] <= v[2] < 0.03 for v in tests):
        verdict = "material-change prediction fails under these masks"
    else:
        verdict = "material change unresolved"
    print("Post hoc application of frozen rule:" if args.all_unexposed else "Verdict:", verdict)


if __name__ == "__main__":
    main()
