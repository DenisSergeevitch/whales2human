"""Score the registered S160W forecast using only completed history at issue."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
import json
from pathlib import Path
import runpy

source = runpy.run_path(str(Path(__file__).with_name("input_support.py")))
np = source["np"]
PAIRS = source["PAIRS"]
MINUTE = 60000


@dataclass
class Forecast:
    group: int
    a: str
    b: str
    issue: int
    donor: tuple
    h: list
    c: list
    cue: int
    informative: bool
    y: float | None

    @property
    def key(self):
        return self.b, self.issue


def aligned(data, start, stop):
    return (
        start >= 0 and stop < len(data.time)
        and np.all(np.abs(np.diff(data.time[start:stop + 1]) - MINUTE) <= 1)
    )


def complete(data, start, stop):
    if not aligned(data, start, stop):
        return False
    prior = slice(start, stop)
    return (
        data.mask[prior].all()
        and np.isfinite(data.depth[start:stop + 1]).all()
        and np.isfinite(data.strokes[prior]).all()
        and (data.strokes[prior] >= 0).all()
        and np.isin(data.buzz[prior], [0, 1]).all()
    )


def motion(data, endpoint):
    start = endpoint
    while start > max(0, endpoint - 9):
        previous = start - 1
        if (
            not aligned(data, previous, start) or not data.mask[previous]
            or not data.depth[previous] >= 100
        ):
            break
        start = previous
    return [
        float(data.depth[endpoint]), endpoint - start + 1,
        *np.diff(data.depth[endpoint - 5:endpoint + 1]).tolist(),
        *data.strokes[endpoint - 5:endpoint].tolist(),
    ]


def issue(a, b, j):
    t = b.time[j]
    if not complete(b, j - 5, j):
        return None, "recipient history"
    end = int(np.searchsorted(a.time, t - MINUTE, side="right") - 1)
    if end < 0 or t - a.time[end] >= 2 * MINUTE or not complete(a, end - 7, end):
        return None, "donor history or lead"
    if min(b.depth[j], a.depth[end]) < 100:
        return None, "shallow"
    h = motion(b, j) + b.buzz[j - 5:j].tolist()
    marks = a.buzz[end - 5:end]
    change = int(marks[2:4].sum() - marks[:2].sum())
    c = h + motion(a, end) + [
        float(a.buzz[end - 7:end - 5].sum()), float(marks.sum()), float(marks[-1]),
        float(a.depth[end] - b.depth[j]), float((t - a.time[end]) / 1000),
    ]
    return (tuple(map(int, a.row[end - 7:end])), h, c, change, marks[:4].sum() >= 2 and change != 0), None


def observe(b, j):
    values = b.strokes[j:j + 2]
    if aligned(b, j, j + 2) and b.mask[j:j + 2].all() and (values >= 0).all() and np.isfinite(values).all():
        return float(np.mean(values))
    return None


def check_cutoff(a, b, j, expected):
    e = int(np.searchsorted(a.time, b.time[j], side="right"))
    prefix_a = a.head(e)
    prefix_b = b.head(j + 1)

    def changed(data, first):
        strokes, buzz = data.strokes.copy(), data.buzz.copy()
        strokes[first:] = 12345.0
        buzz[first:] = np.nan
        return replace(data, strokes=strokes, buzz=buzz)

    truncated, _ = issue(changed(prefix_a, e - 1), changed(prefix_b, j), j)
    future_changed, _ = issue(changed(a, e - 1), changed(b, j), j)
    if truncated != expected or future_changed != expected:
        raise AssertionError("Eligibility or feature uses an incomplete or future minute")


def collect(series, cutoff=False):
    cases, earlier, counts = [], {}, Counter()
    for group, pair in enumerate(PAIRS):
        for name_a, name_b in (pair, pair[::-1]):
            a, b = series[name_a], series[name_b]
            for j in range(len(b.time)):
                counts["candidate"] += 1
                forecast, reason = issue(a, b, j)
                if forecast is None:
                    counts[reason] += 1
                    continue
                if cutoff:
                    check_cutoff(a, b, j, forecast)
                donor, h, c, cue, informative = forecast
                y = observe(b, j)
                case = Forecast(group, name_a, name_b, int(b.row[j]), donor, h, c, cue, bool(informative), y)
                cases.append(case)
                counts["issued"] += 1
                counts["follow-up present" if y is not None else "follow-up absent"] += 1
                if not informative or y is None:
                    continue
                target = b.time[j] - 600000
                k = int(np.searchsorted(b.time, target))
                if k == len(b.time) or b.time[k] != target:
                    continue
                old, _ = issue(a, b, k)
                old_y = observe(b, k)
                if old is not None and old_y is not None:
                    earlier[case.key] = replace(case, issue=int(b.row[k]), donor=old[0], h=old[1], c=old[2], y=old_y)
    return cases, earlier, counts


def fit_predict(train, test, features):
    x = np.asarray([getattr(case, features) for case in train])
    y = np.asarray([case.y for case in train])
    z = np.asarray([getattr(case, features) for case in test])
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    design, target = (x - mean) / scale, y - y.mean()
    coefficients = np.linalg.solve(design.T @ design + 10 * np.eye(design.shape[1]), design.T @ target)
    return np.maximum(0, y.mean() + (z - mean) / scale @ coefficients)


def score(cases):
    result = []
    groups = sorted({case.group for case in cases})
    if len(groups) < 2:
        return result
    for held in groups:
        train = [case for case in cases if case.group != held]
        test = [case for case in cases if case.group == held]
        own = fit_predict(train, test, "h")
        context = fit_predict(train, test, "c")
        for case, h, c in zip(test, own, context):
            forecasts = [float(h), float(c), max(0.0, float(c + case.cue)), max(0.0, float(c - case.cue))]
            result.append({
                "group": held, "donor": case.a, "recipient": case.b, "target": case.issue,
                "a_history": case.donor, "cue": case.cue, "observed": case.y,
                "predicted": forecasts, "absolute_errors": [abs(p - case.y) for p in forecasts],
            })
    return result


def summarize(rows, skip=None):
    directions = defaultdict(list)
    for row in rows:
        if row["group"] != skip:
            directions[row["group"], row["recipient"]].append(row)
    detail = {}
    for group in sorted({group for group, _ in directions}):
        both = [v for (g, _), v in directions.items() if g == group]
        pooled = [row for v in both for row in v]
        detail[group] = {
            "n": len(pooled), "positive": sum(r["cue"] > 0 for r in pooled), "negative": sum(r["cue"] < 0 for r in pooled),
            "directions": len(both),
            "by_direction": {v[0]["recipient"]: len(v) for v in both},
            "mae": np.mean([np.mean([r["absolute_errors"] for r in v], axis=0) for v in both], axis=0).tolist(),
        }
    overall = np.mean([v["mae"] for v in detail.values()], axis=0).tolist() if detail else None
    return {"n": sum(g["n"] for g in detail.values()), "by_group": detail, "mae": overall}


def select_nonoverlap(cases, series):
    time_index = {tag: dict(zip(data.row, data.time)) for tag, data in series.items()}
    last = {}
    selected = []
    for case in cases:
        at = time_index[case.b][case.issue]
        if case.b not in last or at >= last[case.b] + 2 * MINUTE:
            selected.append(case)
            last[case.b] = at
    return selected


def first_runs(series, reference):
    output = {}
    for tag, data in series.items():
        original = reference[tag]
        first = int(np.flatnonzero(original.mask)[0])
        mask = np.zeros(len(data.mask), dtype=bool)
        for j in range(first, len(mask)):
            if not original.mask[j] or (j > first and not aligned(original, j - 1, j)):
                break
            mask[j] = True
        output[tag] = replace(data, mask=mask & data.mask)
    return output


def main_cohort(cases):
    return [case for case in cases if case.informative and case.y is not None]


def changes(before, after):
    x, y = ({case.key: case for case in cases} for cases in (before, after))
    common = x.keys() & y.keys()
    eligible = {case.key for case in main_cohort(before)}, {case.key for case in main_cohort(after)}
    report = {
        "common_issued": len(common),
        "lost_issued": len(x.keys() - y.keys()),
        "gained_issued": len(y.keys() - x.keys()),
        "lost_primary": len(eligible[0] - eligible[1]),
        "gained_primary": len(eligible[1] - eligible[0]),
        "changed_cue": sum(x[key].cue != y[key].cue for key in common),
        "flipped_cue_sign": sum(x[key].cue * y[key].cue < 0 for key in common),
    }
    return report, eligible[0] & eligible[1]


def analyze(versions, dropped):
    all_cases, all_scores = {}, {}
    details = {}
    for name, series in versions.items():
        cases, earlier, counts = collect(series, cutoff=True)
        all_cases[name] = cases
        main = main_cohort(cases)
        rows = score(main)
        all_scores[name] = rows
        summary = summarize(rows)
        late = [case for case in main if case.key in earlier]
        placebo = [earlier[case.key] for case in late]
        calibrated = score([case for case in cases if case.y is not None])
        prospective = score(main_cohort(collect(first_runs(series, versions["original"]))[0]))
        disjoint = score(select_nonoverlap(main, series))
        earlier_scored = score(placebo)
        late_keys = {case.key for case in late}
        same_late = [row for row in rows if (row["recipient"], row["target"]) in late_keys]
        payload = {
            "coverage": dict(counts), "primary": summary,
            "all_windows": summarize(calibrated),
            "first_run": summarize(prospective), "disjoint": summarize(disjoint),
            "timing_common_after": summarize(same_late), "timing_common_before": summarize(earlier_scored),
            "omit_group": {g: summarize(rows, skip=g)["mae"] for g in summary["by_group"]},
        }
        if summary["by_group"]:
            largest = max(summary["by_group"], key=lambda g: summary["by_group"][g]["n"])
            payload["omit_largest_refit"] = summarize(score([c for c in main if c.group != largest]))
        details[name] = {
            "summary": payload, "primary_cases": rows, "all_cases": calibrated,
            "issued": [
                [case.b, case.issue, case.a, case.donor, case.cue, case.informative, case.y]
                for case in cases
            ],
            "timing_before_cases": earlier_scored, "timing_after_cases": same_late,
        }

    base = {case.key for case in main_cohort(all_cases["drop"])}
    shifts = {}
    for group, (_, second) in enumerate(PAIRS):
        for seconds in (-15, 15):
            moved = dict(versions["drop"])
            moved[second] = replace(moved[second], time=moved[second].time + 1000 * seconds)
            cases = main_cohort(collect(moved)[0])
            scores = score(cases)
            shared = base & {case.key for case in cases}
            shifts[f"{group}:{seconds}"] = {
                "shifted": summarize(scores),
                "shifted_common": summarize([r for r in scores if (r["recipient"], r["target"]) in shared]),
                "nominal_common": summarize([r for r in all_scores["drop"] if (r["recipient"], r["target"]) in shared]),
            }

    comparisons = {}
    for version in versions:
        if version == "original":
            continue
        report, common = changes(all_cases["original"], all_cases[version])
        for name in ("original", version):
            report[name + "_common"] = summarize([
                r for r in all_scores[name] if (r["recipient"], r["target"]) in common
            ])
        comparisons[version] = report
    return {"versions": details, "comparisons": comparisons, "clock_shifts": shifts, "excluded_dive_rows": dropped}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--repair", type=Path)
    args = parser.parse_args()
    destination = args.cases or args.output
    if destination is None:
        parser.error("supply a local --cases output path")
    table = source["read_source"](args.input)
    versions, dropped = source["make_versions"](source["minute_series"](table), args.repair)
    output = analyze(versions, dropped)
    destination.write_text(json.dumps(output, allow_nan=False) + "\n", encoding="utf-8")
    for version, result in output["versions"].items():
        measures = result["summary"]
        for cohort in ("primary", "all_windows", "timing_common_after", "timing_common_before"):
            row = measures[cohort]
            print(version, cohort, "n =", row["n"], "MAE =", row["mae"])
    for version, comparison in output["comparisons"].items():
        print(version, "principal windows lost / gained:", comparison["lost_primary"], comparison["gained_primary"],
              "issued cue changes / sign flips:", comparison["changed_cue"], comparison["flipped_cue_sign"])
