"""Independently scan the fixed-clock placement and guarded-control conditions."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import exp, log1p
from pathlib import Path
import random
import runpy
from types import FunctionType

S = runpy.run_path(str(Path(__file__).with_name("score.py")))
W = S["W"]
U = S["U"]
PANELS = S["PANELS"]


def scan(group, date, layout, flags, direct):
    """Recover cases from #1715 intervals and an independent window scan."""
    originals = {r["line"]: r for r in group}
    layout_intervals = [(lo, hi, [originals[line] for line in ids]) for lo, hi, ids in layout]
    legacy = W["build"]
    globals_with_fixed_clusters = dict(legacy.__globals__)
    globals_with_fixed_clusters["clusters"] = lambda _: layout_intervals
    rebuild = FunctionType(legacy.__code__, globals_with_fixed_clusters, "rebuild")
    tag = group[0]["tag"]
    intervals, _, _, _ = rebuild(group, {tag: date}, flags)
    bounds = {line: (lo, hi) for lo, hi, ids in layout for line in ids}
    flagged = [r for r in group if r["line"] in flags]
    other = [r for r in group if r["focal"] == 0]
    ons = sorted(r["start"] for r in other)
    onset_set = set(ons)
    ends = sorted(r["end"] for r in other if r["complete"])
    own = [r for r in group if r["focal"] == 1]
    own_starts = sorted(r["start"] for r in own)
    own_ends = sorted(r["end"] for r in own if r["complete"] and r["line"] not in flags)
    incomplete = [r["last"] for r in other if not r["complete"]]
    ineligible_windows = sorted(
        [(r["start"] - U, r["last"] + U) for r in flagged]
        + [(t - U, t + 8 * U - 1) for t in incomplete]
    )
    union = []
    for low, high in ineligible_windows:
        if union and low <= union[-1][1] + 1:
            union[-1] = (union[-1][0], max(union[-1][1], high))
        else:
            union.append((low, high))
    forbidden_start = [lo for lo, _ in union]

    def count(values, lo, hi, left=True, right=True):
        if direct:
            return sum((lo <= t if left else lo < t) and (t <= hi if right else t < hi)
                       for t in values)
        begin = (bisect_left if left else bisect_right)(values, lo)
        end = (bisect_right if right else bisect_left)(values, hi)
        return end - begin

    def member(interval, elapsed):
        origin = interval["line"]
        t = interval["E"] + elapsed
        lo, hi = bounds[origin]
        interval_no = bisect_right(forbidden_start, t) - 1
        is_forbidden = interval_no >= 0 and t <= union[interval_no][1]
        if t not in onset_set and lo <= t - U and t + U <= hi and not is_forbidden:
            past, future = count(ons, t - U, t, right=False), count(ons, t, t + U, left=False)
            features = (
                int(past > 0), int(future > 0),
                int(count(ends, t - 2 * U, t, left=False) > 0),
                log1p(count(ends, t - 60 * U, t - 2 * U, left=False)),
                log1p(count(ons, t - 60 * U, t - U, left=False)),
                log1p(count(own_ends, t - 60 * U, t, left=False)),
            )
            return t, features, count(own_starts, t - U, t + U) == 0
        return None

    cases = {}
    for interval in intervals:
        if not interval["event"]:
            continue
        elapsed = interval["L"]
        case = member(interval, elapsed)
        if case is None:
            continue
        controls = {}
        for candidate in intervals:
            if candidate["line"] != interval["line"] and candidate["L"] >= elapsed:
                result = member(candidate, elapsed)
                if result is not None:
                    controls[candidate["line"]] = result
        cases[interval["target"]] = (date, interval["line"], elapsed, case[0], case[1], controls)
    return cases


def admissible(groups, dates, flags, layouts, original):
    """Check pair geometry by direct enumeration over row triples and clicked intervals."""
    results = []
    for tag, group in groups.items():
        if tag == "sw106a":
            continue
        by_line = {row["line"]: row for row in group}
        other = [row for row in group if row["focal"] == 0]
        ref = W["median"]([r["ipi"] for r in group if r["focal"] == 1
                           and r["complete"] and r["line"] not in flags and r["ipi"] is not None])
        for lo, hi, members in layouts[tag]:
            member_rows = sorted((by_line[line] for line in members),
                                 key=lambda row: (row["start"], row["line"]))
            own = [row for row in member_rows if row["focal"] == 1]
            for bi in range(1, len(own) - 1):
                b = own[bi]
                t = b["start"]
                if (b["line"] not in original[tag] or b["line"] in flags or not b["complete"]
                        or b["ipi"] is None or ref is None):
                    continue
                if any(abs(t - r["start"]) <= U for r in other):
                    continue
                rec = [r for r in group if r["rec"] == b["rec"]]
                left = max(lo, own[bi - 1]["last"], min(r["start"] for r in rec))
                right = min(hi, own[bi + 1]["start"], max(r["last"] for r in rec))
                for a in member_rows:
                    if a["focal"] != 0 or a["line"] in flags or not a["complete"] or a["n"] < 3:
                        continue
                    if a["rec"].startswith("sw061b00") and a["whale"].strip() in ("2", "2.0"):
                        continue
                    if a["ipi"] is None or abs(a["ipi"] - ref) <= Fraction(1, 10):
                        continue
                    target = a["start"] + U // 2
                    delta = target - t
                    if not 35 * U <= 100 * abs(delta) <= 200 * U:
                        continue
                    reflected = t - delta
                    if {r["line"] for r in other if abs(r["start"] - target) <= U} != {a["line"]}:
                        continue
                    if any(abs(r["start"] - reflected) <= U for r in other):
                        continue
                    if any(r["start"] in (target, reflected) for r in group):
                        continue
                    placements = [[click + shift for click in b["clicks"]]
                                  for shift in (0, delta, -delta)]
                    legal = True
                    for clicks in placements:
                        start, end = clicks[0], clicks[-1]
                        if not left < start <= end < right:
                            legal = False
                        if any(start <= r["last"] and end >= r["start"] for r in group
                               if r["line"] in flags or r["focal"] is None):
                            legal = False
                        if any(start <= r["last"] + 7 * U and end >= r["last"] for r in other
                               if not r["complete"]):
                            legal = False
                        if any(abs(ac - bc) <= U // 1000 for ac in a["clicks"] for bc in clicks):
                            legal = False
                    if legal:
                        results.append((
                            dates[tag], b["line"], a["line"], tag, delta,
                            min(a["start"], *(p[0] for p in placements)) - U,
                            max(a["end"], *(p[-1] for p in placements)) + U,
                        ))
    chosen = {d: min(e[3] for e in results if e[0] == d) for d in {e[0] for e in results}}
    return sorted(e for e in results if chosen[e[0]] == e[3]), len(results)


def manifests(options):
    generator = random.Random(28181715)
    for _ in range(64):
        candidates = options.copy()
        generator.shuffle(candidates)
        occupied = defaultdict(list)
        chosen = []
        for e in candidates:
            date, b, a, _, _, lo, hi = e
            used = occupied[date]
            if len(used) == 4:
                continue
            if any(lo <= old[6] and old[5] <= hi or a in old[1:3] or b in old[1:3] for old in used):
                continue
            used.append(e)
            chosen.append(e)
        yield sorted(chosen)


def check_same(tag, expected, result):
    assert set(expected) == set(result), (tag, "case IDs")
    for line, case in expected.items():
        assert (case.date, case.origin, case.elapsed, case.t, case.x, case.controls) == result[line], (
            tag, line, "case or controls"
        )


def independent_panels(all_cases, common, world):
    designs = {p: [] for p in PANELS}
    for line in sorted(common):
        date, _, _, _, case, controls = all_cases[line]
        all_rows = list(controls)
        isolated = [key for key in all_rows if controls[key][2]]
        ranks = lambda key: (sha256(f"28181715|{world}|{line}|{key}".encode()).hexdigest(), key)
        thinned = sorted(all_rows, key=ranks)[:len(isolated)]
        for panel, selection in zip(PANELS, (all_rows, isolated, thinned)):
            counts = Counter([case])
            counts.update(controls[key][1] for key in selection)
            designs[panel].append((date, case, counts))
    return designs


def legacy_ratios(designs):
    legacy = S["pinned_legacy"]("wearer_join_check.py")["fit"]
    output = {}
    for panel, design in designs.items():
        model = [(case, list(risk.items())) for _, case, risk in design]
        beta, _ = legacy(model, 6)
        output[panel] = beta[0] - beta[1]
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("dates", type=Path)
    parser.add_argument("--score", type=Path, help="optional saved score to compare instead of rerunning")
    args = parser.parse_args()
    groups, dates, flags, layouts = S["load"](args.retag, args.dates)
    original = {}
    for tag, rows in groups.items():
        expected = S["tag_cases"](rows, dates[tag], flags, layouts[tag])
        original[tag] = scan(rows, dates[tag], layouts[tag], flags, direct=True)
        check_same(tag, expected, original[tag])
    flat = {line: case for cases in original.values() for line, case in cases.items()}
    observed = legacy_ratios(independent_panels(flat, flat, 0))
    assert len(flat) == 930
    for panel, expected in (("guarded", 1.55602400), ("isolated", 1.08764662)):
        assert abs(exp(observed[panel]) - expected) < 1e-7, (panel, observed[panel])
    result = (json.loads(args.score.read_text(encoding="utf-8-sig")) if args.score
              else S["run"](args.retag, args.dates))
    options, before = admissible(groups, dates, flags, layouts, original)
    expected_options, _, _ = S["candidates"](groups, dates, flags, layouts, original)
    assert options == [(e.date, e.b, e.a, e.tag, e.shift, e.lo, e.hi) for e in expected_options]
    assert len(options) == result["candidate_pairs"] and before == result["candidates_before_tag_choice"]
    assert len(result["worlds"]) == 64

    reconstructed = {"all": [0, 0, 0], "without_dominant": [0, 0, 0]}
    seen = set()
    direct_done = False
    for score, options_used in zip(result["worlds"], manifests(options)):
        assert len(options_used) == score["edits"]
        assert dict(Counter(e[0] for e in options_used)) == score["dates"]
        assert sum(e[4] < 0 for e in options_used) == score["advanced"]
        manifest = tuple(options_used)
        repeated = manifest in seen
        seen.add(manifest)
        if repeated or score["edits"] < 12 or len(score["dates"]) < 4:
            assert score["all"]["errors"] and score["without_dominant"]["errors"]
            continue

        changes = defaultdict(dict)
        for _, wearer, _, tag, shift, *_ in options_used:
            changes[tag][wearer] = shift
        cases = []
        for sign in (1, -1):
            all_cases = flat.copy()
            for tag, shifts in changes.items():
                displaced = []
                for row in groups[tag]:
                    shift = sign * shifts.get(row["line"], 0)
                    if shift:
                        clicks = [t + shift for t in row["clicks"]]
                        row = dict(row, start=clicks[0], clicks=clicks, last=clicks[-1], end=clicks[-1])
                    displaced.append(row)
                for line in original[tag]:
                    all_cases.pop(line)
                found = scan(displaced, dates[tag], layouts[tag], flags, direct=not direct_done)
                if not direct_done:
                    current = S["tag_cases"](displaced, dates[tag], flags, layouts[tag])
                    check_same(tag, current, found)
                all_cases.update(found)
            cases.append(all_cases)
        plant, sham = cases
        common = flat.keys() & plant.keys() & sham.keys()
        assert len(common) == score["case_sets"]["intersection"]
        if any(b not in common or plant[b][4][:2] != (1, 0) or sham[b][4][:2] != (0, 0)
               for _, b, *_ in options_used):
            assert score["all"]["errors"] == ["rebuilt intended case or lag/lead failed"]
            continue
        designs = [independent_panels(scenario, common, score["world"]) for scenario in cases]
        if not direct_done:
            reference = [legacy_ratios(design) for design in designs]
            for panel in PANELS:
                assert abs(reference[0][panel] - reference[1][panel] - score["all"]["delta"][panel]) < 1e-7
        direct_done = True
        for scope, omitted in (("all", None), ("without_dominant", result["dominant_date"])):
            remaining = [e for e in options_used if e[0] != omitted]
            if len(remaining) < 12 or len({e[0] for e in remaining}) < 4:
                assert score[scope]["errors"] == ["placement support"]
                continue
            coefficients = [S["contrasts"](design, omitted) for design in designs]
            delta = {panel: coefficients[0][panel] - coefficients[1][panel] for panel in PANELS}
            for panel in PANELS:
                assert abs(delta[panel] - score[scope]["delta"][panel]) < 1e-7
            counts = reconstructed[scope]
            counts[0] += 1
            counts[1] += delta["count_matched"] > 0
            counts[2] += delta["count_matched"] > 0 and delta["isolated"] < .75 * delta["count_matched"]
    assert len(seen) == result["distinct_manifests"]
    for scope, counts in reconstructed.items():
        assert counts == [result["summary"][scope][k] for k in
                          ("valid", "comparator_positive", "attenuation")]
    print(f"Independent timestamp scan: {len(flat)} original cases; "
          f"original ratios {exp(observed['guarded']):.8f} and {exp(observed['isolated']):.8f}.")
    print(f"Independent placement enumeration: {len(options)} pairs after tag choice, "
          f"{before} before; {len(seen)} distinct assignments.")
    print("Independent decision counts [valid, positive comparison, attenuation]:", reconstructed)
    if not direct_done:
        print("No assignment qualified for a calibration fit.")


if __name__ == "__main__":
    main()
