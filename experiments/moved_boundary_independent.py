"""T03: test W01 after rejoining calls across short annotation boundaries.

Usage:
    python3 -I experiments/moved_boundary_independent.py --dominica S01.csv --birth S05.csv
    python3 -I experiments/moved_boundary_independent.py --dominica S01.csv --birth S05.csv --sweep
    python3 -I experiments/moved_boundary_independent.py --self-check

The unjoined baseline must reproduce closing.py before any joined result is
reported. Only the standard library is required. See moved-boundary-zom-plan.md.
"""
import argparse
import csv
import hashlib
import importlib.util
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("launch_closing", Path(__file__).with_name("closing.py"))
LAUNCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAUNCH)
opening = LAUNCH.opening
DATES = LAUNCH.DATES
HASHES = {
    "dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}


@dataclass(frozen=True)
class Call:
    source: str
    date: str
    recording: str
    tag: str
    role: str
    row: int
    start: object
    gaps: tuple
    pace: object = None
    part: str = ""

    @property
    def clicks(self):
        return len(self.gaps) + 1

    @property
    def last(self):
        return self.click_times()[-1]

    @property
    def identity(self):
        return self.source, self.recording, self.row, self.part

    def click_times(self):
        times = [self.start]
        for gap in self.gaps:
            times.append(times[-1] + gap)
        return times


@dataclass(frozen=True)
class Forecast:
    call: Call
    k: int
    remaining: int
    hit: bool
    controls: tuple
    expected: Fraction


def read_dominica(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES["dominica"]:
        raise ValueError("Dominica CSV differs from the pinned S01 release")
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in DATES:
                continue
            n = int(row["nClicks"])
            if n < 1:
                continue
            gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            calls.append(Call("dominica", DATES[tag], row["REC"], tag,
                              row["Whale"], number, float(row["TsTo"]), gaps))
    return calls


def read_birth(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES["birth"]:
        raise ValueError("Birth CSV differs from the pinned S05 release")
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            recording = row["Recording"]
            calls.append(Call("birth", "2023-07-08", recording, recording,
                              row["SegmentWhale"], number, float(row["TfS"]), tuple(gaps)))
    return calls


def eligible(calls, source):
    """Apply closing.py's eligibility and duplicate rules, retaining row metadata."""
    seen = defaultdict(list)
    result = []
    for call in calls:
        gaps = call.gaps
        if len(gaps) < 8:
            continue
        if source == "dominica":
            previous = seen[call.date, len(gaps)]
            if any(call.tag != other_tag and
                   max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other_tag, old in previous):
                continue
            previous.append((call.tag, gaps))
        if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        rounded = tuple(round(gap, 7) for gap in gaps)
        pace = opening(rounded)
        if pace is None:
            continue
        result.append(replace(call, gaps=rounded, pace=pace))
    return result


def first_crossing(gaps):
    return next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)


def build_forecasts(calls):
    groups = defaultdict(list)
    for call in calls:
        groups[call.date].append(call)
    forecasts = []
    counts = Counter()
    for date in sorted(groups):
        for call in groups[date]:
            k = first_crossing(call.gaps)
            if k is None:
                counts["no_forecast"] += 1
                continue
            counts["forecasts"] += 1
            remaining = len(call.gaps) - k
            elapsed = sum(call.gaps[:k])
            options = []
            for control in groups[date]:
                if len(control.gaps) < k or max(control.gaps[7:k]) >= .100:
                    continue
                dt = abs(sum(control.gaps[:k]) - elapsed)
                dp = abs(control.pace - call.pace)
                if dt <= .100 and dp <= .010:
                    options.append((dt + 4 * dp, control, len(control.gaps) - k))
            nearest = sorted(options, key=lambda option: option[0])[:3]
            controls = tuple((control, left) for _, control, left in nearest)
            expected = (Fraction(sum(left <= 2 for _, left in controls), len(controls))
                        if controls else Fraction(0))
            forecasts.append(Forecast(call, k, remaining, remaining <= 2, controls, expected))
    return forecasts, counts


def voice_key(call, any_voice=False):
    # S01 TsTo uses the tag's timeline; S05 TfS is local to one recording.
    # For S05, role is the SegmentWhale overlap index, not a proven caller.
    if call.source == "dominica":
        return (call.source, call.tag) if any_voice else (call.source, call.tag, call.role)
    return (call.source, call.recording) if any_voice else (call.source, call.recording, call.role)


def forecast_time(call, k):
    # Use the same cumulative arithmetic as click_times() to exclude the forecast click exactly.
    return call.click_times()[k]


def join_remaining(call, k, pool, threshold, any_voice=False):
    """Return marked clicks after the forecast after recursively joining calls.

    For birth, same-overlap-index joining is a sensitivity rule, not proof of
    caller continuity; any_voice is the alternative sensitivity control.
    """
    start = forecast_time(call, k)
    key = voice_key(call, any_voice)
    candidates = [other for other in pool
                  if other.identity != call.identity
                  and voice_key(other, any_voice) == key and other.start > start]
    candidates.sort(key=lambda other: (other.start, other.recording, other.row, other.part))
    current_last = call.last
    joined = []
    for other in candidates:
        if other.start - current_last >= threshold:
            break
        joined.append(other)
        current_last = max(current_last, other.last)
    remaining = len(call.gaps) - k + sum(other.clicks for other in joined)
    return remaining, joined


def no_boundary_remaining(call, k, pool):
    start = forecast_time(call, k)
    key = voice_key(call)
    count = 0
    for other in pool:
        if voice_key(other) != key:
            continue
        count += sum(start < time <= start + 1 for time in other.click_times())
    return count


def score_custom(forecasts, remaining_function):
    rows = []
    for forecast in forecasts:
        remaining = remaining_function(forecast.call, forecast.k)
        controls = tuple((control, remaining_function(control, forecast.k))
                         for control, _ in forecast.controls)
        expected = (Fraction(sum(left <= 2 for _, left in controls), len(controls))
                    if controls else Fraction(0))
        rows.append({"forecast": forecast, "remaining": remaining,
                     "hit": remaining <= 2, "controls": controls, "expected": expected})
    matched = [row for row in rows if row["controls"]]
    observed = sum(row["hit"] for row in matched)
    expected = sum((row["expected"] for row in matched), Fraction(0))
    return {"rows": rows, "raw_hits": sum(row["hit"] for row in rows),
            "raw_n": len(rows), "matched_n": len(matched), "observed": observed,
            "expected": expected, "score": observed - expected}


def unjoined_score(forecasts):
    return score_custom(forecasts, lambda call, k: len(call.gaps) - k)


def joined_score(forecasts, pool, threshold, any_voice=False):
    return score_custom(forecasts,
                        lambda call, k: join_remaining(call, k, pool, threshold, any_voice)[0])


def no_boundary_score(forecasts, pool):
    return score_custom(forecasts, lambda call, k: no_boundary_remaining(call, k, pool))


def later_mark(call, k, pool):
    # The plan's coverage wording is applied after the forecast click.
    start = forecast_time(call, k)
    key = voice_key(call, True)
    return any(start < time
               for other in pool if voice_key(other, True) == key
               for time in other.click_times())


def coverage_filter(forecasts, pool):
    kept = []
    dropped_forecasts = dropped_peers = 0
    for forecast in forecasts:
        if not later_mark(forecast.call, forecast.k, pool):
            dropped_forecasts += 1
            continue
        controls = []
        for control, left in forecast.controls:
            if later_mark(control, forecast.k, pool):
                controls.append((control, left))
            else:
                dropped_peers += 1
        expected = (Fraction(sum(left <= 2 for _, left in controls), len(controls))
                    if controls else Fraction(0))
        kept.append(replace(forecast, controls=tuple(controls), expected=expected))
    return kept, dropped_forecasts, dropped_peers


def diagnostics(forecasts, pool):
    filtered, dropped_forecasts, dropped_peers = coverage_filter(forecasts, pool)
    print(f"coverage: dropped forecasts {dropped_forecasts}; dropped peer entries {dropped_peers}")
    print_score("coverage joined T=0.600", joined_score(filtered, pool, .6))
    peer_ge3 = sum(any(left >= 3 for _, left in forecast.controls) for forecast in forecasts)
    forecast_ge12 = sum(forecast.call.clicks >= 12 for forecast in forecasts)
    peer_ge12 = sum(control.clicks >= 12 for forecast in forecasts for control, _ in forecast.controls)
    print(f"short calls: forecasts with peer remaining>=3 {peer_ge3}; "
          f"forecasts total>=12 {forecast_ge12}; peer total>=12 entries {peer_ge12}")


def deletion_report(name, calls, original_forecasts):
    groups = sorted({call.date if name == "dominica" else call.recording for call in calls})
    for group in groups:
        if name == "dominica":
            filtered = [call for call in calls if call.date != group]
        else:
            filtered = [call for call in calls if call.recording != group]
        filtered_eligible = eligible(filtered, name)
        filtered_forecasts, _ = build_forecasts(filtered_eligible)
        base = unjoined_score(filtered_forecasts)
        joined = joined_score(filtered_forecasts, filtered, .6)
        retention = (float(joined["score"] / base["score"]) if base["score"] else float("nan"))
        omitted = len(original_forecasts) - len(filtered_forecasts)
        print(f"{name} delete {group}: unjoined O-E={float(base['score']):+.4f}; "
              f"joined O-E={float(joined['score']):+.4f}; retention={retention:.3f}; "
              f"omitted forecasts={omitted}")


def print_score(label, score):
    print(f"{label}: raw {score['raw_hits']}/{score['raw_n']}; "
          f"matched {score['observed']}/{score['matched_n']} vs {float(score['expected']):.4f}; "
          f"O-E={float(score['score']):+.4f}")


def planted_check(forecasts, threshold=.6):
    """Check literal trigger-gap cuts and a separate post-forecast sensitivity control."""
    total = abstained = 0
    failures = []
    post_total = post_recoverable = post_recovered = 0
    post_failures = []
    for forecast in forecasts:
        call = forecast.call
        k = forecast.k
        total += 1
        # Literal early cut: remove the W01 triggering gap gaps[k-1]. The left
        # segment then has no forecast, so joining cannot rescue that forecast.
        left = replace(call, gaps=call.gaps[:k - 1], part="L")
        if first_crossing(left.gaps) is None:
            abstained += 1
        else:
            failures.append((call.row, "trigger cut changed the forecast", first_crossing(left.gaps)))

        # A separate control cuts after the forecast click. It tests only the
        # following gap and is not a substitute for the literal trigger-cut test.
        if forecast.remaining == 0:
            continue
        post_total += 1
        post_left = replace(call, gaps=call.gaps[:k], part="L")
        post_right = replace(call, start=call.click_times()[k + 1],
                             gaps=call.gaps[k + 1:], part="R")
        before = (first_crossing(post_left.gaps) == k and opening(post_left.gaps) is not None
                  and len(post_left.gaps) - k <= 2)
        after, _ = join_remaining(post_left, k, [post_left, post_right], threshold)
        if call.gaps[k] < threshold:
            post_recoverable += 1
            if after == forecast.remaining:
                post_recovered += 1
            else:
                post_failures.append((call.row, forecast.remaining, after))
        if not before:
            post_failures.append((call.row, "post-forecast left was not a hit", after))
    ok = (abstained == 0 and not failures and post_recovered == post_recoverable
          and not post_failures)
    return {"total": total, "abstained": abstained, "failures": failures,
            "post_total": post_total, "post_recoverable": post_recoverable,
            "post_recovered": post_recovered, "post_failures": post_failures, "ok": ok}


def choose_verdict(fails, survives, planted_ok):
    if not planted_ok:
        return "no verdict"
    if fails:
        return "fails"
    return "survives" if survives else "qualified"


def self_check():
    base = Call("dominica", "d", "r", "sw000000", "1", 1, 0.0,
                (.04, .04, .04, .04, .04, .04, .04, .15, .04), .04)
    k = first_crossing(base.gaps)
    assert k == 8
    # The continuation starts after the forecast but before the original last
    # click, so this is a genuine overlap, not merely a near neighbour.
    overlap = replace(base, row=2, start=.45, gaps=(.04, .04), part="R")
    after, joined = join_remaining(base, k, [base, overlap], .6)
    assert after == 4 and len(joined) == 1
    recursive = replace(overlap, row=3, start=.52, gaps=(.04,), part="R2")
    after, joined = join_remaining(base, k, [base, overlap, recursive], .6)
    assert after == 6 and len(joined) == 2
    distant = replace(overlap, start=2.0)
    after, joined = join_remaining(base, k, [base, distant], .6)
    assert after == 1 and not joined
    # A 700 ms triggering gap followed by a 40 ms gap must not be hidden by
    # testing only the post-forecast gap in the literal planted-cut control.
    triggered = replace(base, gaps=(.04, .04, .04, .04, .04, .04, .04, .70, .04, .04))
    triggered_k = first_crossing(triggered.gaps)
    forecast = Forecast(triggered, triggered_k, len(triggered.gaps) - triggered_k,
                        True, (), Fraction(0))
    planted = planted_check([forecast])
    assert planted["abstained"] == 1 and not planted["ok"]
    window_left = replace(base, gaps=base.gaps[:k], part="W")
    window_start = forecast_time(window_left, k)
    near = replace(window_left, row=4, start=window_start + .5e-9, gaps=(), part="near")
    far = replace(window_left, row=5, start=window_start + 1 + .5e-9, gaps=(), part="far")
    assert no_boundary_remaining(window_left, k, [window_left, near, far]) == 1
    assert not later_mark(window_left, k, [window_left])
    assert later_mark(window_left, k, [window_left, near])
    assert choose_verdict(True, True, False) == "no verdict"
    assert choose_verdict(True, True, True) == "fails"
    assert choose_verdict(False, True, True) == "survives"
    print("self-check passed: overlap, recursion, windows, coverage and verdict precedence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica", type=Path)
    parser.add_argument("--birth", type=Path)
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--baseline-only", action="store_true")
    parser.add_argument("--sweep", action="store_true")
    parser.add_argument("--deletions", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        self_check()
        return
    if not args.dominica or not args.birth:
        parser.error("provide both --dominica and --birth or --self-check")

    sources = {
        "dominica": read_dominica(args.dominica),
        "birth": read_birth(args.birth),
    }
    eligible_calls = {name: eligible(calls, name) for name, calls in sources.items()}
    forecasts = {}
    baseline = {}
    for name in sources:
        forecasts[name], counts = build_forecasts(eligible_calls[name])
        baseline[name] = unjoined_score(forecasts[name])
        print(f"{name}: eligible {len(eligible_calls[name])}; no forecast {counts['no_forecast']}; "
              f"forecasts {counts['forecasts']}")
        print_score(f"{name} unjoined", baseline[name])
    assert len(eligible_calls["dominica"]) == 115
    assert baseline["dominica"]["raw_hits"] == 71 and baseline["dominica"]["raw_n"] == 74
    assert baseline["dominica"]["observed"] == 52 and baseline["dominica"]["matched_n"] == 54
    assert abs(float(baseline["dominica"]["expected"]) - 32.6666666667) < 1e-6
    assert len(eligible_calls["birth"]) == 96
    assert baseline["birth"]["raw_hits"] == 79 and baseline["birth"]["raw_n"] == 84
    assert baseline["birth"]["observed"] == 72 and baseline["birth"]["matched_n"] == 76
    assert abs(float(baseline["birth"]["expected"]) - 42.1666666667) < 1e-6
    if args.baseline_only:
        return

    joined = {name: joined_score(forecasts[name], sources[name], .6)
              for name in sources}
    any_voice = {name: joined_score(forecasts[name], sources[name], .6, True)
                 for name in sources}
    no_boundaries = {name: no_boundary_score(forecasts[name], sources[name])
                     for name in sources}
    planted_results = {}
    for name in sources:
        print_score(f"{name} joined T=0.600", joined[name])
        print_score(f"{name} any-voice T=0.600", any_voice[name])
        print_score(f"{name} no boundaries 1s", no_boundaries[name])
        planted = planted_check(forecasts[name])
        planted_results[name] = planted
        print(f"{name} planted cuts: literal trigger-gap abstentions {planted['abstained']}/{planted['total']}; "
              f"post-forecast recovery {planted['post_recovered']}/{planted['post_recoverable']}; "
              f"failures {len(planted['failures']) + len(planted['post_failures'])}; valid {planted['ok']}")
        diagnostics(forecasts[name], sources[name])
        if args.details:
            for row in joined[name]["rows"]:
                original = row["forecast"]
                if original.hit != row["hit"]:
                    call = original.call
                    print(f"  hit-to-miss {name} row {call.row} {call.recording}: "
                          f"remaining {original.remaining} -> {row['remaining']}")
    launch = {name: baseline[name]["score"] for name in sources}
    fails = any(joined[name]["score"] <= launch[name] / 2 for name in sources)
    survives = all(joined[name]["score"] >= launch[name] * Fraction(4, 5) and
                   any_voice[name]["score"] > launch[name] / 2 for name in sources)
    score_verdict = "fails" if fails else "survives" if survives else "qualified"
    planted_ok = all(result["ok"] for result in planted_results.values())
    verdict = choose_verdict(fails, survives, planted_ok)
    print(f"score rule: {score_verdict}; planted control valid: {planted_ok}")
    print(f"verdict: {verdict}")

    if args.deletions:
        for name in sources:
            deletion_report(name, sources[name], forecasts[name])

    if args.sweep:
        for name in sources:
            first_half = None
            for step in range(2, 101):
                threshold = step * .05
                score = joined_score(forecasts[name], sources[name], threshold)["score"]
                if score <= launch[name] / 2:
                    first_half = threshold
                    break
            print(f"{name} sweep: first T at half launch score = {first_half}")


if __name__ == "__main__":
    main()
