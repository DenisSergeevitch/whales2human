"""Independent full-report check for moved_boundary_independent.py; no project imports."""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31",
}


def opening(gaps):
    if len(gaps) < 8 or min(gaps[:8]) < .015 - 1e-8 or max(gaps[:2]) > .23 + 1e-7:
        return None
    branch = 1 if gaps[1] > gaps[0] else 0
    values = gaps[branch + 1:branch + 7] if gaps[branch] >= .1 - 1e-10 else gaps[:6]
    pace = median(values)
    return pace if .030 <= pace <= .060 else None


def load_dominica(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    result = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in DATES or int(row["nClicks"]) < 1:
                continue
            n = int(row["nClicks"])
            result.append({"source": "dominica", "date": DATES[tag], "rec": row["REC"],
                           "tag": tag, "role": row["Whale"], "row": row_number,
                           "start": float(row["TsTo"]), "part": "",
                           "gaps": tuple(float(row[f"ICI{i}"]) for i in range(1, n))})
    return result


def load_birth(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
    result = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            rec = row["Recording"]
            result.append({"source": "birth", "date": "2023-07-08", "rec": rec,
                           "tag": rec, "role": row["SegmentWhale"], "row": row_number,
                           "start": float(row["TfS"]), "part": "", "gaps": tuple(gaps)})
    return result


def eligible(rows, source):
    seen = defaultdict(list)
    answer = []
    for row in rows:
        gaps = row["gaps"]
        if len(gaps) < 8:
            continue
        if source == "dominica":
            old = seen[row["date"], len(gaps)]
            if any(row["tag"] != tag and max(abs(a - b) for a, b in zip(gaps, old_gaps)) < .002
                   for tag, old_gaps in old):
                continue
            old.append((row["tag"], gaps))
        if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        rounded = tuple(round(gap, 7) for gap in gaps)
        pace = opening(rounded)
        if pace is None:
            continue
        answer.append({**row, "gaps": rounded, "pace": pace})
    return answer


def crossing(gaps):
    for i in range(7, len(gaps)):
        if gaps[i] >= .100:
            return i + 1
    return None


def clicks(row):
    return len(row["gaps"]) + 1


def click_times(row):
    times = [row["start"]]
    for gap in row["gaps"]:
        times.append(times[-1] + gap)
    return times


def last_time(row):
    return click_times(row)[-1]


def identity(row):
    return row["source"], row["rec"], row["row"], row.get("part", "")


def forecasts(rows):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    result = []
    for date in sorted(by_date):
        for row in by_date[date]:
            k = crossing(row["gaps"])
            if k is None:
                continue
            remaining = len(row["gaps"]) - k
            elapsed = sum(row["gaps"][:k])
            choices = []
            for peer in by_date[date]:
                if len(peer["gaps"]) < k or max(peer["gaps"][7:k]) >= .100:
                    continue
                dt = abs(sum(peer["gaps"][:k]) - elapsed)
                dp = abs(peer["pace"] - row["pace"])
                if dt <= .100 and dp <= .010:
                    choices.append((dt + 4 * dp, peer))
            choices = sorted(choices, key=lambda choice: choice[0])[:3]
            controls = tuple((peer, len(peer["gaps"]) - k) for _, peer in choices)
            expected = (Fraction(sum(left <= 2 for _, left in controls), len(controls))
                        if controls else Fraction(0))
            result.append({"call": row, "k": k, "remaining": remaining,
                           "hit": remaining <= 2, "controls": controls, "expected": expected})
    return result


def key(row, any_voice=False):
    # S05 role is the SegmentWhale overlap index, not a proven caller.
    if row["source"] == "dominica":
        return ((row["source"], row["tag"]) if any_voice
                else (row["source"], row["tag"], row["role"]))
    return ((row["source"], row["rec"]) if any_voice
            else (row["source"], row["rec"], row["role"]))


def start_at(row, k):
    return click_times(row)[k]


def joined_left(row, k, pool, threshold, any_voice=False):
    # Birth same-index joining is sensitivity, not caller continuity.
    start = start_at(row, k)
    last = last_time(row)
    candidates = [other for other in pool
                  if identity(other) != identity(row)
                  and key(other, any_voice) == key(row, any_voice)
                  and other["start"] > start]
    candidates.sort(key=lambda other: (other["start"], other["rec"], other["row"],
                                       other.get("part", "")))
    added = 0
    for other in candidates:
        if other["start"] - last >= threshold:
            break
        added += clicks(other)
        last = max(last, last_time(other))
    return len(row["gaps"]) - k + added


def window_left(row, k, pool):
    start = start_at(row, k)
    return sum(start < time <= start + 1
               for other in pool if key(other) == key(row)
               for time in click_times(other))


def plain_left(row, k):
    return len(row["gaps"]) - k


def score_detail(items, pool, mode, threshold=.6, any_voice=False):
    if mode == "joined":
        left = lambda row, k: joined_left(row, k, pool, threshold, any_voice)
    elif mode == "window":
        left = lambda row, k: window_left(row, k, pool)
    else:
        left = plain_left
    rows = []
    for item in items:
        remaining = left(item["call"], item["k"])
        controls = tuple((control, left(control, item["k"]))
                         for control, _ in item["controls"])
        expected = (Fraction(sum(peer_left <= 2 for _, peer_left in controls), len(controls))
                    if controls else Fraction(0))
        rows.append({"item": item, "remaining": remaining, "hit": remaining <= 2,
                     "controls": controls, "expected": expected})
    matched = [row for row in rows if row["controls"]]
    observed = sum(row["hit"] for row in matched)
    expected = sum((row["expected"] for row in matched), Fraction(0))
    return {"raw": sum(row["hit"] for row in rows), "n": len(rows),
            "observed": observed, "matched": len(matched), "expected": expected,
            "score": observed - expected, "rows": rows}


def score_tuple(detail):
    return (detail["raw"], detail["n"], detail["observed"], detail["matched"],
            detail["expected"], detail["score"])


def score(items, pool, mode, threshold=.6, any_voice=False):
    return score_tuple(score_detail(items, pool, mode, threshold, any_voice))


def hit_to_miss(detail):
    result = []
    for row in detail["rows"]:
        original = row["item"]
        if original["hit"] != row["hit"]:
            call = original["call"]
            result.append((call["row"], call["rec"], original["remaining"], row["remaining"]))
    return result


def later_mark(row, k, pool):
    # The plan's coverage wording is applied after the forecast click.
    start = start_at(row, k)
    return any(start < time
               for other in pool if key(other, True) == key(row, True)
               for time in click_times(other))


def coverage_filter(items, pool):
    kept = []
    dropped_forecasts = dropped_peers = 0
    for item in items:
        if not later_mark(item["call"], item["k"], pool):
            dropped_forecasts += 1
            continue
        controls = []
        for control, left in item["controls"]:
            if later_mark(control, item["k"], pool):
                controls.append((control, left))
            else:
                dropped_peers += 1
        expected = (Fraction(sum(left <= 2 for _, left in controls), len(controls))
                    if controls else Fraction(0))
        kept.append({**item, "controls": tuple(controls), "expected": expected})
    return kept, dropped_forecasts, dropped_peers


def diagnostics(items, pool):
    filtered, dropped_forecasts, dropped_peers = coverage_filter(items, pool)
    coverage_score = score_detail(filtered, pool, "joined", .6)
    peer_ge3 = sum(any(left >= 3 for _, left in item["controls"]) for item in items)
    forecast_ge12 = sum(clicks(item["call"]) >= 12 for item in items)
    peer_ge12 = sum(clicks(control) >= 12 for item in items for control, _ in item["controls"])
    return {"coverage": coverage_score, "dropped_forecasts": dropped_forecasts,
            "dropped_peers": dropped_peers, "peer_ge3": peer_ge3,
            "forecast_ge12": forecast_ge12, "peer_ge12": peer_ge12}


def planted_check(items, threshold=.6):
    total = abstained = 0
    failures = []
    post_total = post_recoverable = post_recovered = 0
    post_failures = []
    for item in items:
        call = item["call"]
        k = item["k"]
        total += 1
        left = {**call, "gaps": call["gaps"][:k - 1], "part": "L"}
        trigger = crossing(left["gaps"])
        if trigger is None:
            abstained += 1
        else:
            failures.append((call["row"], "trigger cut changed the forecast", trigger))
        if item["remaining"] == 0:
            continue
        post_total += 1
        post_left = {**call, "gaps": call["gaps"][:k], "part": "L"}
        post_right = {**call, "start": click_times(call)[k + 1],
                      "gaps": call["gaps"][k + 1:], "part": "R"}
        before = (crossing(post_left["gaps"]) == k
                  and opening(post_left["gaps"]) is not None
                  and len(post_left["gaps"]) - k <= 2)
        after = joined_left(post_left, k, [post_left, post_right], threshold)
        if call["gaps"][k] < threshold:
            post_recoverable += 1
            if after == item["remaining"]:
                post_recovered += 1
            else:
                post_failures.append((call["row"], item["remaining"], after))
        if not before:
            post_failures.append((call["row"], "post-forecast left was not a hit", after))
    ok = (abstained == 0 and not failures and post_recovered == post_recoverable
          and not post_failures)
    return {"total": total, "abstained": abstained, "failures": failures,
            "post_total": post_total, "post_recoverable": post_recoverable,
            "post_recovered": post_recovered, "post_failures": post_failures, "ok": ok}


def deletion_reports(name, calls, original_items):
    groups = sorted({row["date"] if name == "dominica" else row["rec"] for row in calls})
    reports = []
    for group in groups:
        if name == "dominica":
            filtered = [row for row in calls if row["date"] != group]
        else:
            filtered = [row for row in calls if row["rec"] != group]
        filtered_items = forecasts(eligible(filtered, name))
        base = score_detail(filtered_items, filtered, "plain")
        joined = score_detail(filtered_items, filtered, "joined", .6)
        retention = (float(joined["score"] / base["score"])
                     if base["score"] else float("nan"))
        reports.append({"group": group, "base": base, "joined": joined,
                        "retention": retention,
                        "omitted": len(original_items) - len(filtered_items)})
    return reports


def first_half(items, pool, launch_score):
    for step in range(2, 101):
        threshold = step * .05
        if score_detail(items, pool, "joined", threshold)["score"] <= launch_score / 2:
            return threshold
    return None


def print_score(label, detail):
    print(f"{label}: raw {detail['raw']}/{detail['n']}; "
          f"matched {detail['observed']}/{detail['matched']} vs {float(detail['expected']):.4f}; "
          f"O-E={float(detail['score']):+.4f}")


def choose_verdict(fails, survives, planted_ok):
    if not planted_ok:
        return "no verdict"
    if fails:
        return "fails"
    return "survives" if survives else "qualified"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dominica", type=Path, required=True)
    parser.add_argument("--birth", type=Path, required=True)
    args = parser.parse_args()
    pools = {"dominica": load_dominica(args.dominica), "birth": load_birth(args.birth)}

    expected_counts = {"dominica": (115, 41, 74), "birth": (96, 12, 84)}
    expected_baseline = {
        "dominica": (71, 74, 52, 54, Fraction(98, 3), Fraction(58, 3)),
        "birth": (79, 84, 72, 76, Fraction(253, 6), Fraction(179, 6)),
    }
    expected_joined = {
        "dominica": (68, 74, 50, 54, Fraction(95, 3), Fraction(55, 3)),
        "birth": (64, 84, 57, 76, Fraction(33), Fraction(24)),
    }
    expected_any = {
        "dominica": (60, 74, 44, 54, Fraction(91, 3), Fraction(41, 3)),
        "birth": (55, 84, 48, 76, Fraction(88, 3), Fraction(56, 3)),
    }
    expected_window = {
        "dominica": (68, 74, 50, 54, Fraction(95, 3), Fraction(55, 3)),
        "birth": (61, 84, 54, 76, Fraction(169, 6), Fraction(155, 6)),
    }
    expected_coverage = {
        "dominica": (68, 74, 49, 53, Fraction(92, 3), Fraction(55, 3)),
        "birth": (64, 84, 57, 76, Fraction(33), Fraction(24)),
    }
    expected_diagnostics = {
        "dominica": (0, 1, 38, 71, 134),
        "birth": (0, 0, 57, 83, 211),
    }
    expected_planted = {
        "dominica": (74, 74, 66, 66, 0, False),
        "birth": (84, 84, 69, 69, 0, False),
    }
    expected_hit_to_miss = {
        "dominica": [
            (400, "sw061b002_14375", 1, 24),
            (401, "sw061b002_14375", 2, 7),
            (1362, "sw078a001_3209", 1, 19),
        ],
        "birth": [
            (394, "CETI23-277", 1, 6), (960, "CETI23-279", 2, 6),
            (1040, "CETI23-279", 2, 7), (1157, "CETI23-279", 0, 15),
            (1243, "CETI23-279", 1, 5), (1855, "CETI23-282", 1, 6),
            (1895, "CETI23-283", 1, 13), (1993, "CETI23-283", 0, 8),
            (2048, "CETI23-283", 1, 15), (2115, "CETI23-285", 2, 7),
            (2742, "CETI23-287", 1, 6), (4442, "CETI23-292", 2, 7),
            (4751, "CETI23-292", 1, 6), (4978, "CETI23-292", 2, 7),
            (5004, "CETI23-292", 1, 11),
        ],
    }
    expected_retention = {
        "dominica": {
            "2014-04-16": "0.947", "2014-04-24": "0.948", "2014-04-29": "0.948",
            "2015-03-02": "1.000", "2015-03-19": "0.948", "2015-03-26": "0.944",
            "2015-03-31": "0.935",
        },
        "birth": {
            "CETI23-277": "0.778", "CETI23-278": "0.804", "CETI23-279": "0.902",
            "CETI23-280": "0.791", "CETI23-281": "0.906", "CETI23-282": "0.821",
            "CETI23-283": "0.890", "CETI23-285": "0.844", "CETI23-286": "0.804",
            "CETI23-287": "0.650", "CETI23-288": "0.804", "CETI23-289": "0.807",
            "CETI23-290": "0.804", "CETI23-291": "0.804", "CETI23-292": "0.752",
            "CETI23-293": "0.776", "CETI23-294": "0.784",
        },
    }
    expected_omissions = {
        "dominica": {
            "2014-04-16": 8, "2014-04-24": 0, "2014-04-29": 0,
            "2015-03-02": 40, "2015-03-19": 5, "2015-03-26": 10,
            "2015-03-31": 11,
        },
        "birth": {
            "CETI23-277": 3, "CETI23-278": 0, "CETI23-279": 15,
            "CETI23-280": 2, "CETI23-281": 4, "CETI23-282": 2,
            "CETI23-283": 14, "CETI23-285": 3, "CETI23-286": 0,
            "CETI23-287": 3, "CETI23-288": 0, "CETI23-289": 1,
            "CETI23-290": 0, "CETI23-291": 0, "CETI23-292": 29,
            "CETI23-293": 5, "CETI23-294": 3,
        },
    }
    expected_sweep = {"dominica": 2.3000000000000003, "birth": 1.55}

    eligible_rows = {}
    items = {}
    baseline = {}
    for name in ("dominica", "birth"):
        eligible_rows[name] = eligible(pools[name], name)
        items[name] = forecasts(eligible_rows[name])
        baseline[name] = score_detail(items[name], pools[name], "plain")
        counts = (len(eligible_rows[name]),
                  len(eligible_rows[name]) - len(items[name]), len(items[name]))
        assert counts == expected_counts[name], (name, "counts", counts)
        assert score_tuple(baseline[name]) == expected_baseline[name], (name, "unjoined")
        print(f"{name}: eligible {counts[0]}; no forecast {counts[1]}; forecasts {counts[2]}")
        print_score(f"{name} unjoined", baseline[name])

    joined = {}
    any_voice = {}
    no_boundaries = {}
    planted_results = {}
    diagnostic_results = {}
    for name in ("dominica", "birth"):
        joined[name] = score_detail(items[name], pools[name], "joined", .6)
        any_voice[name] = score_detail(items[name], pools[name], "joined", .6, True)
        no_boundaries[name] = score_detail(items[name], pools[name], "window")
        assert score_tuple(joined[name]) == expected_joined[name], (name, "joined")
        assert score_tuple(any_voice[name]) == expected_any[name], (name, "any")
        assert score_tuple(no_boundaries[name]) == expected_window[name], (name, "window")
        planted_results[name] = planted_check(items[name])
        p = planted_results[name]
        planted_actual = (p["total"], p["abstained"], p["post_recoverable"],
                          p["post_recovered"], len(p["failures"]) + len(p["post_failures"]), p["ok"])
        assert planted_actual == expected_planted[name], (name, "planted", planted_actual)
        assert p["post_total"] == sum(item["remaining"] != 0 for item in items[name])
        diagnostic_results[name] = diagnostics(items[name], pools[name])
        d = diagnostic_results[name]
        assert score_tuple(d["coverage"]) == expected_coverage[name], (name, "coverage")
        diagnostic_actual = (d["dropped_forecasts"], d["dropped_peers"], d["peer_ge3"],
                             d["forecast_ge12"], d["peer_ge12"])
        assert diagnostic_actual == expected_diagnostics[name], (name, "diagnostics", diagnostic_actual)
        assert hit_to_miss(joined[name]) == expected_hit_to_miss[name], (name, "hit-to-miss")

        print_score(f"{name} joined T=0.600", joined[name])
        print_score(f"{name} any-voice T=0.600", any_voice[name])
        print_score(f"{name} no boundaries 1s", no_boundaries[name])
        print(f"{name} planted cuts: literal trigger-gap abstentions {p['abstained']}/{p['total']}; "
              f"post-forecast recovery {p['post_recovered']}/{p['post_recoverable']}; "
              f"failures {len(p['failures']) + len(p['post_failures'])}; valid {p['ok']}")
        print(f"coverage: dropped forecasts {d['dropped_forecasts']}; dropped peer entries {d['dropped_peers']}")
        print_score("coverage joined T=0.600", d["coverage"])
        print(f"short calls: forecasts with peer remaining>=3 {d['peer_ge3']}; "
              f"forecasts total>=12 {d['forecast_ge12']}; peer total>=12 entries {d['peer_ge12']}")
        for row, rec, before, after in hit_to_miss(joined[name]):
            print(f"  hit-to-miss {name} row {row} {rec}: remaining {before} -> {after}")

    launch = {name: baseline[name]["score"] for name in baseline}
    fails = any(joined[name]["score"] <= launch[name] / 2 for name in joined)
    survives = all(joined[name]["score"] >= launch[name] * Fraction(4, 5)
                   and any_voice[name]["score"] > launch[name] / 2 for name in joined)
    score_verdict = "fails" if fails else "survives" if survives else "qualified"
    planted_ok = all(result["ok"] for result in planted_results.values())
    verdict = choose_verdict(fails, survives, planted_ok)
    assert choose_verdict(True, True, False) == "no verdict"
    assert choose_verdict(False, True, True) == "survives"
    assert score_verdict == "survives" and not planted_ok and verdict == "no verdict"
    print(f"score rule: {score_verdict}; planted control valid: {planted_ok}")
    print(f"verdict: {verdict}")

    deletion_results = {name: deletion_reports(name, pools[name], items[name]) for name in pools}
    for name in ("dominica", "birth"):
        reports = deletion_results[name]
        assert {report["group"] for report in reports} == set(expected_retention[name])
        for report in reports:
            group = report["group"]
            assert f"{report['retention']:.3f}" == expected_retention[name][group], (name, group)
            assert report["omitted"] == expected_omissions[name][group], (name, group, "omitted")
            print(f"{name} delete {group}: unjoined O-E={float(report['base']['score']):+.4f}; "
                  f"joined O-E={float(report['joined']['score']):+.4f}; "
                  f"retention={report['retention']:.3f}; omitted forecasts={report['omitted']}")

    sweep_results = {}
    for name in ("dominica", "birth"):
        sweep_results[name] = first_half(items[name], pools[name], launch[name])
        assert sweep_results[name] == expected_sweep[name], (name, "sweep", sweep_results[name])
        print(f"{name} sweep: first T at half launch score = {sweep_results[name]}")
    print("independent full-report check passed")


if __name__ == "__main__":
    main()
