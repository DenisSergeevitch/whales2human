"""Calibrate wearer-joining control selection on paired annotation edits."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import accumulate
import hashlib
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
SEED = 28181715
WORLDS = 64
U = 10**22
MIN_MOVE = 35 * U // 100
DATES = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
    "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
    "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13",
}
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATE_HASH = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PANELS = ("guarded", "isolated", "count_matched")


def pinned_legacy(name):
    """Use the reviewed repository implementation even in a sparse checkout."""
    rel = f"experiments/{name}"
    source = subprocess.check_output(["git", "show", f"{BASE}:{rel}"], cwd=ROOT)
    namespace = {"__name__": "pinned_wearer_join", "__file__": str(ROOT / rel)}
    exec(compile(source, rel, "exec"), namespace)
    return namespace


W = pinned_legacy("wearer_join.py")


def verified(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"input checksum mismatch: {path.name}")
    return path


def load(retag, date_file):
    verified(retag, RETAG_HASH)
    verified(date_file, DATE_HASH)
    with date_file.open(encoding="utf-8-sig", newline="") as stream:
        lookup = {r["codaNUM2018"]: W["iso"](r["Date"]) for r in csv.DictReader(stream)}
    rows = []
    with retag.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            row = W["make_row"](
                line, raw["Tag"], int(raw["nClicks"]),
                [raw[f"ICI{j}"] for j in range(1, 41)], raw["TsTo"],
                {"1.0": 1, "0.0": 0}.get(raw["Focal"].strip()),
                lookup.get(raw["codaNUM2018"]),
                W["row_ipi"]([raw.get(f"IPI{j}") for j in range(1, 41)]),
            )
            row.update(rec=raw["REC"], whale=raw["Whale"])
            rows.append(row)
    dates = W["tag_dates"](rows)
    if not DATES <= set(dates.values()):
        raise ValueError("some planned dates are absent")
    flags = W["flag_duplicates"](rows, dates)
    groups = defaultdict(list)
    for row in rows:
        if dates[row["tag"]] in DATES:
            groups[row["tag"]].append(row)
    clusters = {
        tag: [(lo, hi, tuple(r["line"] for r in members))
              for lo, hi, members in W["clusters"](group)]
        for tag, group in groups.items()
    }
    return groups, dates, flags, clusters


def spans(group, flags):
    marked = [(r["start"], r["last"]) for r in group if r["line"] in flags]
    blocked = [(r["last"], r["last"] + 7 * U) for r in group
               if r["focal"] == 0 and not r["complete"]]
    return marked, blocked


def span_index(spans):
    ordered = sorted(spans)
    starts = [start for start, _ in ordered]
    ends = list(accumulate((end for _, end in ordered), max))
    return starts, ends


def touches_span(index, low, high, right_open=False):
    starts, ends = index
    at = bisect_right(starts, high) - 1
    return at >= 0 and (ends[at] > low if right_open else ends[at] >= low)


@dataclass
class Case:
    date: str
    origin: int
    elapsed: int
    t: int
    x: tuple
    controls: dict


def tag_cases(group, date, flags, layout):
    """Rebuild interval limits on the changed clock with fixed cluster boundaries."""
    bounds = {line: (lo, hi) for lo, hi, members in layout for line in members}
    cluster_id = {line: k for k, (_, _, members) in enumerate(layout) for line in members}
    marked, blocked = spans(group, flags)
    marked_index = span_index(marked)
    blocked_index = span_index(blocked)
    hist = W["tag_lists"](group, flags)
    other = hist["ons"]
    other_set = set(other)
    wearer = sorted((r for r in group if r["focal"] == 1),
                    key=lambda r: (r["start"], r["line"]))
    starts = [r["start"] for r in wearer]
    intervals = []

    def guarded(t, line):
        lo, hi = bounds[line]
        low, high = t - U, t + U
        return (
            lo <= low and high <= hi and t not in other_set
            and not touches_span(marked_index, low, high)
            and not touches_span(blocked_index, low, high, right_open=True)
        )
    for row, nxt in zip(wearer, wearer[1:] + [None]):
        line, end = row["line"], row["end"]
        if not row["complete"] or (nxt is not None and nxt["start"] <= end):
            continue
        if any(a <= end and end - 60 * U <= b for a, b in marked):
            continue
        if any(a <= end < b for a, b in blocked):
            continue
        stop = min(end + 60 * U, bounds[line][1])
        target = None
        if (nxt is not None and cluster_id[nxt["line"]] == cluster_id[line]
                and nxt["start"] <= stop):
            stop, target = nxt["start"], nxt["line"]
        truncations = [a for a, _ in blocked if end < a < stop]
        truncations += [a for a, _ in marked if end < a <= stop]
        if truncations:
            stop, target = min(truncations), None
        if stop > end:
            intervals.append((line, end, stop - end, target))

    def values(t):
        lag = bisect_left(other, t - U) < bisect_left(other, t)
        lead = bisect_right(other, t) < bisect_right(other, t + U)
        return (int(lag), int(lead), *W["covariates"](t, hist)[1:])

    cases = {}
    for origin, end, elapsed, target in intervals:
        t = end + elapsed
        if target is None or not guarded(t, origin):
            continue
        controls = {}
        for line, control_end, length, _ in intervals:
            at = control_end + elapsed
            if line == origin or length < elapsed:
                continue
            if guarded(at, line):
                near = bisect_left(starts, at - U) < bisect_right(starts, at + U)
                controls[line] = (at, values(at), not near)
        cases[target] = Case(date, origin, elapsed, t, values(t), controls)
    return cases


@dataclass(frozen=True, order=True)
class Edit:
    date: str
    b: int
    a: int
    tag: str
    shift: int
    lo: int
    hi: int


def rec_bounds(group):
    by_rec = defaultdict(list)
    for row in group:
        by_rec[row["rec"]].append(row)
    return {rec: (min(r["start"] for r in rows), max(r["last"] for r in rows))
            for rec, rows in by_rec.items()}


def disputed(row):
    if not row["rec"].startswith("sw061b00"):
        return False
    value = row["whale"].strip()
    try:
        return Fraction(value) == 2 if value else False
    except ValueError:
        return False


def candidates(groups, dates, flags, layouts, original):
    options = []
    reasons = Counter()
    for tag, group in sorted(groups.items()):
        if tag == "sw106a":
            continue
        owners = {r["line"]: r for r in group}
        onsets = {r["start"] for r in group}
        other = sorted((r["start"], r["line"]) for r in group if r["focal"] == 0)
        other_at = [t for t, _ in other]
        ref = W["wearer_ipi_ref"](group, flags)
        recs = rec_bounds(group)
        marked, blocked = spans(group, flags)
        forbidden = marked + blocked + [(r["start"], r["last"]) for r in group
                                        if r["focal"] is None]
        for lo, hi, members in layouts[tag]:
            wear = sorted((owners[i] for i in members if owners[i]["focal"] == 1),
                          key=lambda r: (r["start"], r["line"]))
            known = [owners[i] for i in members if owners[i]["focal"] == 0
                     and owners[i]["complete"] and owners[i]["n"] >= 3
                     and i not in flags and not disputed(owners[i])]
            for previous, b, nxt in zip(wear, wear[1:], wear[2:]):
                if b["line"] not in original[tag] or not b["complete"] or b["line"] in flags:
                    continue
                start, length = b["start"], b["end"] - b["start"]
                if bisect_left(other_at, start - U) < bisect_right(other_at, start + U):
                    reasons["old near other"] += 1
                    continue
                if b["ipi"] is None or ref is None:
                    reasons["missing pulse reference"] += 1
                    continue
                rec_lo, rec_hi = recs[b["rec"]]
                for a in known:
                    plant = a["start"] + U // 2
                    shift = plant - start
                    if not MIN_MOVE <= abs(shift) <= 2 * U:
                        continue
                    sham = start - shift
                    positions = (start, plant, sham)
                    if (other[bisect_left(other_at, plant - U):bisect_right(other_at, plant + U)]
                            != [(a["start"], a["line"])]
                            or bisect_left(other_at, sham - U) < bisect_right(other_at, sham + U)):
                        reasons["other onset geometry"] += 1
                        continue
                    if (min(positions) <= max(lo, rec_lo, previous["last"])
                            or max(positions) + length >= min(hi, rec_hi, nxt["start"])
                            or plant in onsets or sham in onsets):
                        reasons["interval or onset bounds"] += 1
                        continue
                    if any(x <= t + length and t <= y for t in positions for x, y in forbidden):
                        reasons["blocked span"] += 1
                        continue
                    if a["ipi"] is None or abs(a["ipi"] - ref) <= W["IPI_BAND"]:
                        reasons["other pulse screen"] += 1
                        continue
                    if any(abs(ac - bc - delta) <= U // 1000
                           for ac in a["clicks"] for bc in b["clicks"]
                           for delta in (0, shift, -shift)):
                        reasons["shared click"] += 1
                        continue
                    options.append(Edit(
                        dates[tag], b["line"], a["line"], tag, shift,
                        min(*positions, a["start"]) - U, max(max(positions) + length, a["end"]) + U,
                    ))
    chosen = {}
    for edit in options:
        chosen[edit.date] = min(chosen.get(edit.date, edit.tag), edit.tag)
    return sorted(e for e in options if e.tag == chosen[e.date]), reasons, len(options)


def assignments(options):
    rng = random.Random(SEED)
    for _ in range(WORLDS):
        shuffled = list(options)
        rng.shuffle(shuffled)
        picked = defaultdict(list)
        for edit in shuffled:
            cohort = picked[edit.date]
            if len(cohort) < 4 and all(
                not ({edit.a, edit.b} & {e.a, e.b}) and (edit.hi < e.lo or e.hi < edit.lo)
                for e in cohort
            ):
                cohort.append(edit)
        yield tuple(sorted(e for cohort in picked.values() for e in cohort))


def move(group, shifts):
    result = []
    for row in group:
        delta = shifts.get(row["line"])
        if delta is None:
            result.append(row)
            continue
        shifted = row.copy()
        for key in ("start", "end", "last"):
            shifted[key] += delta
        shifted["clicks"] = [c + delta for c in row["clicks"]]
        result.append(shifted)
    return result


@cache
def ranking(world, case_id, origin):
    return hashlib.sha256(f"{SEED}|{world}|{case_id}|{origin}".encode()).digest(), origin


def selected_controls(case_id, case, world):
    isolated = {line for line, (_, _, alone) in case.controls.items() if alone}
    chosen = sorted(case.controls, key=lambda line: ranking(world, case_id, line))[:len(isolated)]
    return set(case.controls), isolated, set(chosen)


def panels(cases, common, world):
    output = {name: [] for name in PANELS}
    for event in sorted(common):
        case = cases[event]
        for name, lines in zip(PANELS, selected_controls(event, case, world)):
            counts = Counter(case.controls[line][1] for line in sorted(lines))
            counts[case.x] += 1
            output[name].append((case.date, case.x, counts))
    return output


def fit(design):
    """Newton updates using grouped first and second risk-set moments."""
    design = [(date, case, risk) for date, case, risk in design if sum(risk.values()) > 1]
    if not design:
        return np.zeros(6)
    sizes = np.array([len(risk) for _, _, risk in design])
    offsets = np.r_[0, sizes.cumsum()[:-1]]
    values = np.array([x for _, _, risk in design for x in risk], dtype=float)
    multiplicity = np.array([n for _, _, risk in design for n in risk.values()])
    case_total = np.array([x for _, x, _ in design]).sum(axis=0)
    rows, cols = np.triu_indices(6)
    moments = values[:, rows] * values[:, cols]
    identity = np.eye(6)
    beta = np.zeros(6)
    for _ in range(100):
        eta = values @ beta
        centered = eta - np.repeat(np.maximum.reduceat(eta, offsets), sizes)
        weights = np.exp(centered) * multiplicity
        weights /= np.repeat(np.add.reduceat(weights, offsets), sizes)
        means = np.add.reduceat(weights[:, None] * values, offsets, axis=0)
        upper = weights @ moments - (means[:, rows] * means[:, cols]).sum(axis=0)
        info = identity.copy()
        info[rows, cols] += upper
        info[cols, rows] = info[rows, cols]
        step = np.linalg.solve(info, case_total - means.sum(axis=0) - beta)
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            return beta
    raise RuntimeError("Newton did not converge")


def contrasts(designs, omit=None):
    output = {}
    for name, design in designs.items():
        beta = fit([row for row in design if row[0] != omit])
        output[name] = float(beta[0] - beta[1])
    return output


def flatten(by_tag):
    return {line: case for cases in by_tag.values() for line, case in cases.items()}


def diagnostic(before, after, edited, world):
    out = Counter()
    example = None
    for key in sorted(before.keys() & after.keys()):
        case, new = before[key], after[key]
        kind = "edited" if key in edited else "unedited"
        out[kind + " case elapsed changed"] += case.elapsed != new.elapsed
        out[kind + " case time changed"] += case.t != new.t
        out[kind + " case lag/lead changed"] += case.x[:2] != new.x[:2]
        out[kind + " case history changed"] += case.x[2:] != new.x[2:]
        old_controls, new_controls = case.controls, new.controls
        for line in old_controls.keys() & new_controls.keys():
            t, x, isolated = old_controls[line]
            new_t, new_x, new_isolated = new_controls[line]
            out["control time changed"] += t != new_t
            out["control lag/lead changed"] += x[:2] != new_x[:2]
            out["control history changed"] += x[2:] != new_x[2:]
            out["control isolation changed"] += isolated != new_isolated
            if example is None and kind == "unedited" and (x != new_x or isolated != new_isolated):
                example = [key, line, str(t), str(new_t), x, new_x, isolated, new_isolated]
        old_panels = selected_controls(key, case, world)
        new_panels = selected_controls(key, new, world)
        for panel, old, current in zip(PANELS, old_panels, new_panels):
            out[panel + " entered"] += len(current - old)
            out[panel + " exited"] += len(old - current)
    return dict(out), example


def interval_summary(values):
    if not values:
        return None
    return [float(x) for x in np.quantile(values, [0.025, 0.5, 0.975])]


def summarize(worlds, name):
    valid = [row[name] for row in worlds if name in row and not row[name]["errors"]]
    comparison = [r["delta"]["count_matched"] for r in valid]
    isolated = [r["delta"]["isolated"] for r in valid]
    return {
        "valid": len(valid),
        "comparator_positive": sum(v > 0 for v in comparison),
        "attenuation": sum(c > 0 and i < .75 * c for c, i in zip(comparison, isolated)),
        "increments": {p: interval_summary([r["delta"][p] for r in valid]) for p in PANELS},
        "isolated_minus_matched": interval_summary([i - c for c, i in zip(comparison, isolated)]),
        "sham_minus_original": {
            p: interval_summary([r["sham_minus_original"][p] for r in valid]) for p in PANELS
        },
    }


def supports(edits):
    return len(edits) >= 12 and len({e.date for e in edits}) >= 4


def run(retag, date_file, private=None):
    groups, dates, flags, layouts = load(retag, date_file)
    original_by_tag = {t: tag_cases(rows, dates[t], flags, layouts[t]) for t, rows in groups.items()}
    original = flatten(original_by_tag)
    per_date = Counter(case.date for case in original.values())
    dominant = min(per_date, key=lambda date: (-per_date[date], date))
    original_fit = contrasts(panels(original, original, 0))
    if (len(original) != 930 or abs(math.exp(original_fit["guarded"]) - 1.55602400) > 1e-7
            or abs(math.exp(original_fit["isolated"]) - 1.08764662) > 1e-7):
        raise ValueError("original #1715 parity failed")
    options, reasons, before_tag_choice = candidates(groups, dates, flags, layouts, original_by_tag)
    report = {
        "original_cases": len(original), "original_cases_by_date": dict(sorted(per_date.items())),
        "original_hr_ratio": {p: math.exp(v) for p, v in original_fit.items()},
        "dominant_date": dominant, "candidate_pairs": len(options),
        "candidates_before_tag_choice": before_tag_choice,
        "candidates_by_date": dict(sorted(Counter(e.date for e in options).items())),
        "candidate_failures": reasons, "worlds": [],
    }
    selected = set()
    manifests = []
    for number, edits in enumerate(assignments(options), 1):
        ranking.cache_clear()
        if number in (1, 17, 33, 49):
            print(f"Scoring paired assignment {number}/64", file=sys.stderr, flush=True)
        public = {
            "world": number, "edits": len(edits),
            "dates": dict(sorted(Counter(e.date for e in edits).items())),
            "advanced": sum(e.shift < 0 for e in edits),
            "displacement_s": interval_summary([abs(e.shift) / U for e in edits]),
        }
        report["worlds"].append(public)
        detail = {"world": number, "edits": [[e.date, e.tag, e.b, e.a, str(e.shift)] for e in edits]}
        manifests.append(detail)
        repeated = edits in selected
        selected.add(edits)
        if not supports(edits) or repeated:
            public["all"] = {"errors": (["repeated manifest"] if repeated else [])
                             + (["placement support"] if not supports(edits) else [])}
            public["without_dominant"] = {"errors": ["paired world invalid"]}
            continue

        amendments = defaultdict(dict)
        for e in edits:
            amendments[e.tag][e.b] = e.shift
        changed = []
        for sign in (1, -1):
            by_tag = dict(original_by_tag)
            for tag, shifts in amendments.items():
                actual = {line: delta * sign for line, delta in shifts.items()}
                moved = move(groups[tag], actual)
                assert len(moved) == len(groups[tag])
                for old, new in zip(groups[tag], moved):
                    delta = actual.get(old["line"], 0)
                    assert new["start"] == old["start"] + delta
                    assert [click - delta for click in new["clicks"]] == old["clicks"]
                    assert new["focal"] == old["focal"] and new["gaps"] == old["gaps"]
                by_tag[tag] = tag_cases(moved, dates[tag], flags, layouts[tag])
            changed.append(flatten(by_tag))
        plant, sham = changed
        common = original.keys() & plant.keys() & sham.keys()
        public["case_sets"] = {
            "intersection": len(common), "original_not_common": len(original) - len(common),
            "plant_new": len(plant.keys() - original.keys()),
            "sham_new": len(sham.keys() - original.keys()),
            "planted_lost": sum(e.b not in common for e in edits),
        }
        misses = [e.b for e in edits if e.b not in common
                  or plant[e.b].x[:2] != (1, 0) or sham[e.b].x[:2] != (0, 0)]
        if misses:
            public["all"] = {"errors": ["rebuilt intended case or lag/lead failed"]}
            public["without_dominant"] = {"errors": ["paired world invalid"]}
            detail["misses"] = misses
            continue
        for name, cases in (("plant", plant), ("sham", sham)):
            collateral, example = diagnostic(original, cases, {e.b for e in edits}, number)
            public[name + "_collateral"] = collateral
            detail[name + "_example"] = example

        pd, sd, od = [panels(cases, common, number) for cases in (plant, sham, original)]
        for subset, omit in (("all", None), ("without_dominant", dominant)):
            remaining = [e for e in edits if e.date != omit]
            public[subset] = {"errors": [], "edits": len(remaining),
                              "date_count": len({e.date for e in remaining})}
            if not supports(remaining):
                public[subset]["errors"].append("placement support")
                continue
            try:
                pf, sf, of = [contrasts(d, omit) for d in (pd, sd, od)]
            except RuntimeError as failure:
                public[subset]["errors"].append(str(failure))
                continue
            public[subset]["delta"] = {name: pf[name] - sf[name] for name in PANELS}
            public[subset]["sham_minus_original"] = {name: sf[name] - of[name] for name in PANELS}
    report["distinct_manifests"] = len(selected)
    report["summary"] = {scope: summarize(report["worlds"], scope)
                         for scope in ("all", "without_dominant")}
    if private is not None:
        private.write_text(json.dumps(manifests, indent=2) + "\n", encoding="utf-8")
    ranking.cache_clear()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("dates", type=Path)
    parser.add_argument("--private-manifests", type=Path)
    args = parser.parse_args()
    result = run(args.retag, args.dates, args.private_manifests)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
