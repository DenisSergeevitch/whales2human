"""Reconstruct the spent T-2415 panel and score the frozen first-beat plan."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import mean, median


DATES = {
    "sw106b": "2014-04-16", "sw061b": "2015-03-02", "sw078c": "2015-03-19",
    "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw133a": "2016-05-12",
}
DIGESTS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
)
PARTNER_EXCLUSIONS = {"sw106b", "sw078c", "sw091a"}


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def integer(value):
    value = number(value)
    return int(value) if math.isfinite(value) and value.is_integer() else None


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def date_key(value):
    parts = value.strip().replace("/", "-").split("-")
    if len(parts[0]) != 4:
        parts.reverse()
    return datetime(*map(int, parts)).date().isoformat()


def load(retag, clall, codas):
    for path, expected in zip((retag, clall, codas), DIGESTS):
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected input version: {path.name}")
    dates = {}
    for row in rows(codas):
        key = integer(row["codaNUM2018"])
        if key is not None:
            day = date_key(row["Date"])
            if dates.setdefault(key, day) != day:
                raise ValueError(f"Conflicting S01 date for key {key}")
    votes = defaultdict(Counter)
    coda_rows = defaultdict(list)
    for index, row in enumerate(rows(retag), start=2):
        tag = row["Tag"].strip()
        if tag not in DATES:
            continue
        key = integer(row["codaNUM2018"])
        if key in dates:
            votes[tag][dates[key]] += 1
        a = number(row["TsTo"])
        if math.isfinite(a):
            n = integer(row["nClicks"])
            gaps = [number(row[f"ICI{k}"]) for k in range(1, n)] if n and 2 <= n <= 41 else []
            coda_rows[tag].append((index, a, number(row["Focal"]), n, number(row["ICI1"]), gaps))
    for tag, expected in DATES.items():
        ranked = votes[tag].most_common(2)
        if not ranked or ranked[0][0] != expected or (len(ranked) > 1 and ranked[0][1] == ranked[1][1]):
            raise ValueError(f"Unexpected or tied date for {tag}: {ranked}")
    clicks = defaultdict(list)
    tag_keys = {f'sw{day[2:4]}_{tag[2:]}': tag for tag, day in DATES.items()}
    with clall.open(encoding="utf-8") as stream:
        next(stream)
        for index, line in enumerate(stream, start=2):
            fields = line.split()
            if len(fields) < 4:
                continue
            tag = tag_keys.get(fields[2].strip('"'))
            if tag is None:
                continue
            time = float(fields[1])
            if tag == "sw091a" and time > 6432:
                time -= 11.23
            clicks[tag].append((time, index, number(fields[3])))
    return coda_rows, {tag: sorted(clicks[tag]) for tag in DATES}


def parent_gate(times, a):
    recent = times[bisect_left(times, a - 10):bisect_right(times, a)]
    return (len(recent) >= 4 and a - recent[-1] <= 2
            and all(0.25 <= y - x <= 2.50 for x, y in zip(recent, recent[1:])))


def history(times, depths, i):
    if i < 4:
        return None
    five = times[i - 4:i + 1]
    gaps = [y - x for x, y in zip(five, five[1:])]
    p = median(gaps)
    if not all(0.25 <= g <= 2.50 and 0.80 * p <= g <= 1.20 * p for g in gaps):
        return None
    z = depths[i]
    v = (z - depths[i - 4]) / (five[-1] - five[0])
    return p, z, v, (gaps[-1] - gaps[0]) / p


def opportunity(times, depths, index, a, n, first_gap):
    if n is None or n < 2 or not 0 < first_gap <= 1:
        return "invalid_coda_prefix", None
    q = a + first_gap
    i = bisect_left(times, a) - 1
    if i < 4 or times[i - 4] < a - 10:
        return "short_history", None
    features = history(times, depths, i)
    if features is None:
        return "irregular_history", None
    p, z, v, _ = features
    b = times[i]
    if not (math.isfinite(z) and math.isfinite(v)):
        return "missing_depth", None
    if q >= b + p:
        return "beat_due", None
    if bisect_left(times, a) != bisect_right(times, q):
        return "search_mark_in_prefix", None
    if q + 3 * p > times[-1]:
        return "short_file_extent", None
    return "eligible", {"row": index, "a": a, "q": q, "b": b, "features": features}


def match(real, times, depths, onsets, used, lead=False):
    p, z, v, trend = real["features"]
    lo, hi = (300, 600) if lead else (60, 300)
    q_low, q_high = real["q"] - hi, real["q"] - lo
    phase_a = (real["a"] - real["b"]) / p
    phase_q = (real["q"] - real["b"]) / p
    start = max(4, bisect_left(times, q_low - 2.5))
    stop = bisect_right(times, q_high)
    best = None
    for i in range(start, stop):
        if i in used:
            continue
        features = history(times, depths, i)
        if features is None:
            continue
        pc, zc, vc, tc = features
        ac, qc = times[i] + phase_a * pc, times[i] + phase_q * pc
        within = q_low <= qc < q_high if lead else q_low <= qc <= q_high
        if not within or qc + 3 * pc >= real["a"] or times[i - 4] < ac - 10:
            continue
        if qc >= times[i] + pc or bisect_left(times, ac) != i + 1:
            continue
        if bisect_right(times, qc) != i + 1:
            continue
        if bisect_left(onsets, ac - 10) != bisect_right(onsets, qc):
            continue
        distances = (abs(zc - z) / 50, abs(vc - v) / 0.40,
                     abs(math.log(pc / p)) / 0.15, abs(tc - trend) / 0.15)
        if not all(value <= 1 for value in distances):
            continue
        choice = (sum(distances), -qc, i)
        if best is None or choice < best[0]:
            best = (choice, {"a": ac, "q": qc, "b": times[i], "features": features})
    if best is None:
        return None
    used.add(best[0][2])
    return best[1]


def classify(event, times, coda_marks, onsets):
    a, q, b = (event[key] for key in ("a", "q", "b"))
    p = event["features"][0]
    returns = times[bisect_right(times, q):min(bisect_right(times, q + 3 * p),
                                               bisect_right(times, q) + 3)]
    beat = b + p
    deadline = b + 1.25 * p
    witness = bool(returns and returns[0] <= deadline)
    timing = "witness" if witness else ("late" if returns else "unobserved")
    collision = {}
    for width in (0.025, 0.05):
        points = [beat] + returns[:1]
        collision[str(width)] = any(bisect_left(coda_marks, t - width)
                                    != bisect_right(coda_marks, t + width) for t in points)
    deletion = "not_late"
    if timing == "late":
        if len(returns) < 2:
            deletion = "insufficient"
        elif all(abs(t - (b + k * p)) <= 0.20 * p for k, t in enumerate(returns[:2], start=2)):
            deletion = "fits"
        else:
            deletion = "no_fit"
    stress_eligible = (b < a - 0.05 and q + 0.05 < beat
                       and bisect_left(times, a - 0.05) == bisect_right(times, q + 0.05))
    stress_witness = stress_eligible and any(q + 0.05 < t <= deadline for t in returns)
    return {
        "timing": timing, "witness": witness, "returns_cycles": [(t - b) / p for t in returns],
        "deletion": deletion, "collision": collision, "stress_eligible": stress_eligible,
        "stress_witness": stress_witness,
        "later_coda": bisect_right(onsets, q) != bisect_right(onsets, q + 3 * p),
    }


def audit(codas, raw_clicks):
    cases = []
    duplicate_counts = {}
    for tag, raw in sorted(raw_clicks.items()):
        raw_times = [row[0] for row in raw]
        distinct = {}
        for time, _, depth in raw:
            distinct.setdefault(time, depth)
        times = list(distinct)
        depths = list(distinct.values())
        duplicate_counts[tag] = len(raw) - len(times)
        onsets = sorted(row[1] for row in codas[tag])
        marks = []
        for _, start, _, _, _, gaps in codas[tag]:
            if gaps and all(math.isfinite(g) and g > 0 for g in gaps):
                marks.append(start)
                marks.extend(start + total for total in itertools.accumulate(gaps))
        marks.sort()
        used = (set(), set())
        ready = []
        for index, a, focal, n, first_gap, _ in codas[tag]:
            if focal != 0 or not parent_gate(raw_times, a):
                continue
            case = {"tag": tag, "date": DATES[tag], "row": index, "a": a}
            cases.append(case)
            if tag == "sw091a" and round(a, 2) in (8041.20, 8049.10):
                case["status"] = "parent_copy"
                continue
            status, event = opportunity(times, depths, index, a, n, first_gap)
            case["status"] = status
            case["source_concern"] = (tag if tag in PARTNER_EXCLUSIONS else
                                      ("sw090b_shared" if tag == "sw090b" and 28480 <= a <= 28500 else None))
            if event is not None:
                ready.append((event["q"], index, event, case))
        previous_end = -math.inf
        for q, _, event, case in sorted(ready):
            if q < previous_end:
                case["status"] = "overlap_thinned"
                continue
            previous_end = q + 3 * event["features"][0]
            case.update(event=event, real=classify(event, times, marks, onsets))
            for arm_index, arm in enumerate(("control", "lead")):
                control = match(event, times, depths, onsets, used[arm_index], lead=bool(arm_index))
                if control is not None:
                    case[arm] = {"event": control, **classify(control, times, marks, onsets)}
    return cases, duplicate_counts


def comparison(cases, arm="control", field="witness"):
    by_date = defaultdict(list)
    for case in cases:
        if arm in case:
            by_date[case["date"]].append((case["real"][field], case[arm][field]))
    counts = {date: [len(values), sum(x for x, _ in values), sum(y for _, y in values)]
              for date, values in sorted(by_date.items())}
    n = sum(item[0] for item in counts.values())
    x = sum(item[1] for item in counts.values())
    y = sum(item[2] for item in counts.values())
    differences = [(u - v) / m for m, u, v in counts.values()]
    values = [pair for group in by_date.values() for pair in group]
    answer = {"pairs": n, "real_witnesses": x, "control_witnesses": y, "by_date": counts,
              "real_only": values.count((True, False)), "control_only": values.count((False, True))}
    if n:
        observed = sum(differences)
        tail = sum(abs(sum(d * s for d, s in zip(differences, signs))) >= abs(observed) - 1e-12
                   for signs in itertools.product((-1, 1), repeat=len(differences)))
        answer.update(pooled=(x - y) / n, equal_date=mean(differences),
                      p=tail / 2 ** len(differences),
                      physical_bounds=[x / n - 1, 1 - y / n],
                      equal_date_physical_bounds=[
                          mean(u / m - 1 for m, u, _ in counts.values()),
                          mean(1 - v / m for m, _, v in counts.values()),
                      ],
                      omit_date={date: (observed - d) / (len(differences) - 1)
                                 for date, d in zip(counts, differences) if len(differences) > 1})
    return answer


def summarize(cases, duplicate_counts):
    eligible = [case for case in cases if "real" in case]
    base = comparison(eligible)
    lead = comparison(eligible, "lead")
    shared = base["by_date"].keys() & lead["by_date"].keys()
    leads = [case for case in eligible if case["date"] in shared]
    strict = [case for case in eligible if case["source_concern"] is None]
    guarded = {
        "strict": comparison(strict),
        "no_later_control_coda": comparison([c for c in eligible if "control" in c and not c["control"]["later_coda"]]),
        "stress_clock": comparison([c for c in eligible if "control" in c and c["real"]["stress_eligible"]
                                     and c["control"]["stress_eligible"]], field="stress_witness"),
    }
    for width in ("0.025", "0.05"):
        guarded[f"collision_free_{width}"] = comparison([
            c for c in eligible if "control" in c and not c["real"]["collision"][width]
            and not c["control"]["collision"][width]
        ])
    return {
        "parent_rows": len(cases), "duplicate_times": duplicate_counts,
        "gates": dict(Counter(case["status"] for case in cases)),
        "source_concerns": dict(Counter(c["source_concern"] or "none" for c in eligible)),
        "real_outcomes": dict(Counter(c["real"]["timing"] for c in eligible)),
        "real_deletion": dict(Counter(c["real"]["deletion"] for c in eligible)),
        "real_collisions": {k: sum(c["real"]["collision"][k] for c in eligible) for k in ("0.025", "0.05")},
        "parent_by_date": {d: dict(Counter(c["status"] for c in cases if c["date"] == d))
                           for d in sorted(set(DATES.values()))},
        "controls": base, "earlier_lead": lead,
        "main_on_common_dates": comparison(leads), "lead_on_common_dates": comparison(leads, "lead"),
        **guarded,
    }


def self_test():
    prefix = [float(x) for x in range(6)]
    depths = [100.0] * 11
    examples = [
        ([6.0, 7.0, 8.0, 10.0], "witness", "not_late"),
        ([6.4, 7.0, 8.0, 10.0], "late", "no_fit"),
        ([7.0, 8.0, 9.0, 10.0], "late", "fits"),
        ([7.0, 10.0], "late", "insufficient"),
        ([10.0], "unobserved", "not_late"),
        ([6.25, 7.0, 8.0, 10.0], "witness", "not_late"),
    ]
    original = None
    for suffix, timing, deletion in examples:
        times = prefix + suffix
        status, event = opportunity(times, depths, 1, 5.2, 3, 0.2)
        assert status == "eligible"
        original = event if original is None else original
        assert event == original
        result = classify(event, times, [], [])
        assert (result["timing"], result["deletion"]) == (timing, deletion)
    status, _ = opportunity(prefix + [original["q"], 8.0, 10.0], depths, 1, 5.2, 3, 0.2)
    assert status == "search_mark_in_prefix"
    match_times = [float(x) for x in range(110)]
    match_depths = [100.0] * len(match_times)
    exposed = opportunity(match_times, match_depths, 1, 100.2, 3, 0.2)[1]
    control = match(exposed, match_times, match_depths, [], set())
    edited = [*match_times[:101], 101.25, 102.2, *match_times[103:]]
    assert exposed == opportunity(edited, match_depths, 1, 100.2, 3, 0.2)[1]
    assert control == match(exposed, edited, match_depths, [], set())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path, nargs="?")
    parser.add_argument("clall", type=Path, nargs="?")
    parser.add_argument("codas", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.test:
        print("Synthetic timing, deletion, cutoff and matched-control checks passed.")
        return
    if not all((args.retag, args.clall, args.codas)):
        parser.error("retag, clall and codas are required for scoring")
    cases, duplicates = audit(*load(args.retag, args.clall, args.codas))
    aggregate = summarize(cases, duplicates)
    if aggregate["parent_rows"] != 36 or aggregate["gates"].get("parent_copy") != 2:
        raise ValueError(f"Unexpected parent reconstruction: {aggregate['parent_rows']}, {aggregate['gates']}")
    if args.cases:
        args.cases.write_text(json.dumps({"cases": cases, "aggregate": aggregate}, indent=2,
                                        allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(aggregate, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
