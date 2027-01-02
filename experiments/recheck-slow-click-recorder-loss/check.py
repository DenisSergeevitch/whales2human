"""Independently scan the source clocks, count outcomes and check the saved summary."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
import io
import json
from math import sqrt
from pathlib import Path
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory

SOURCE_REVISION = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
EXPORTS = (
    ("2022", "59a408ef163af985558acaaf8cde454271fc2638"),
    ("2023", "acabb3cc29c1ec02b9f23cab0111a1387c591061"),
    ("2024", "f5a046ad3c739bfe9f8ec57d5780e022498413d3"),
)
DIRECT = "detector_backed"
COMPATIBLE = "interpolation_compatible"
EDGES = (-2500, 0, 2500, 5000, 7500, 10000)


def read_source():
    for season, blob in EXPORTS:
        raw = subprocess.check_output(["git", "show",
            f"{SOURCE_REVISION}:experiments/slow-click-beat/trains-{season}.csv.gz"])
        found = hashlib.sha1(b"blob %d\x00" % len(raw) + raw).hexdigest()
        if found != blob:
            raise ValueError(f"Incorrect source blob for {season}")
        for row in csv.DictReader(io.StringIO(gzip.decompress(raw).decode())):
            slow = tuple(int(Decimal(token).scaleb(4)) for token in row["slow_clicks"].split())
            hunt = tuple(int(Decimal(token).scaleb(4)) for token in row["hunting_clicks"].split())
            key = season, row["recording"], row["case"]
            yield key, (season, row["recording"], Decimal(row["caller"]), slow), hunt


def provenance(left, center, right):
    return COMPATIBLE if 2 * center in range(left + right - 2, left + right + 3) else DIRECT


def look_back(hunt, center):
    history = [mark for mark in hunt if 2500 < center - mark <= 20000]
    if len(history) < 3:
        return "prior_marks"
    gaps = (history[-1] - history[-2], history[-2] - history[-3])
    if any(gap <= 2500 or gap >= 16000 for gap in gaps):
        return "prior_pace"
    return "qualified" if Fraction(*sorted(gaps, reverse=True)) <= Fraction(5, 4) else "prior_pace"


def detection_bins(hunt, center):
    offsets = [mark - center for mark in hunt]
    return tuple(sum(lo <= offset < hi for offset in offsets) for lo, hi in zip(EDGES, EDGES[1:]))


def recount(sources):
    neighbors = defaultdict(set)
    for _, bout, _ in sources:
        neighbors[bout[:2]].update((bout, mark) for mark in bout[-1])
    audit = {}
    for key, bout, hunt in sources:
        slow = bout[-1]
        for index, center in enumerate(slow[1:-1], start=1):
            group = provenance(slow[index - 1], center, slow[index + 1])
            outcomes = ("",) * 5
            if not slow[0] + 20000 <= center <= slow[-1] - 10000:
                status = "edge"
            elif any(abs(center - mark) < 10000 and (peer != bout or mark != center)
                     for peer, mark in neighbors[bout[:2]]):
                status = "competing_tick"
            else:
                status = look_back(hunt, center)
                if status == "qualified":
                    outcomes = tuple(map(str, detection_bins(hunt, center)))
            audit[(*key, str(center))] = (group, status, *outcomes)
    return audit


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def synthetic():
    for a, b, c in [(0, 7, 14), (0, 8, 14), (1, 7, 15)]:
        require(provenance(a, b, c) == COMPATIBLE, "rounded subdivision")
    require(provenance(0, 9, 14) == DIRECT, "non-subdivision")
    require(detection_bins((-2500, -1, 0, 2499, 2500, 10000), 0) == (2, 2, 1, 0, 0),
            "outcome edges")
    baseline = (-17500, -12500, -7500)
    require(look_back(baseline, 0) == look_back(baseline + (-2500, -1, 0, 2499), 0) == "qualified",
            "history changed by outcome bins")


def assert_report(report, expected, sources):
    totals = Counter()
    case_counts = defaultdict(lambda: defaultdict(list))
    for key, (group, status, *outcomes) in expected.items():
        totals[group, status] += 1
        if status == "qualified":
            case_counts[key[:3]][group].append(tuple(map(int, outcomes)))
    for group, reasons in report["eligibility"].items():
        require(reasons == {reason: totals[group, reason] for reason in reasons}, "eligibility")
    require(report["input_cases"] == len(sources), "input case count")
    metadata = {key: bout for key, bout, _ in sources}
    common = {key for key, groups in case_counts.items() if {DIRECT, COMPATIBLE} <= groups.keys()}
    dates = {key: datetime.strptime(key[1].split(".")[1][:8], "%Y%m%d").date() for key in metadata}
    weeks = {key: day.fromordinal(day.toordinal() - day.weekday()).isoformat() for key, day in dates.items()}

    def panel(keys, groups):
        grouped = defaultdict(list)
        global_counts = [0] * 5
        included = []
        n = 0
        for key in keys:
            rows = [row for group in groups for row in case_counts[key].get(group, ())]
            if rows:
                n += len(rows)
                included.append(key)
                grouped[weeks[key]].append(Fraction(sum(before - after for before, after, *_ in rows), len(rows)))
                global_counts = [old + subtotal for old, subtotal in zip(global_counts, map(sum, zip(*rows)))]
        return {
            "cases": len(included), "bouts": len({metadata[key] for key in included}),
            "recordings": len({key[:2] for key in included}), "dates": len({dates[key] for key in included}),
            "weeks": len(grouped), "deployments": len({key[0] for key in included}), "case_ticks": n,
            "counts": global_counts, "after_before": round(global_counts[1] / global_counts[0], 9) if global_counts[0] else None,
            "loss": round(float(mean(map(mean, grouped.values()))), 9) if grouped else None,
        }

    panels = {
        "all_native": panel(case_counts, (DIRECT, COMPATIBLE)),
        "detector_native": panel(case_counts, (DIRECT,)),
        "all_common": panel(common, (DIRECT, COMPATIBLE)),
        "detector_common": panel(common, (DIRECT,)),
        "compatible_common": panel(common, (COMPATIBLE,)),
    }
    require(panels == report["panels"], "native or common panel mismatch")
    contrasts = defaultdict(list)
    contrasts_by_season = defaultdict(lambda: defaultdict(list))
    sizes = Counter()
    for key in common:
        groups = case_counts[key]
        direct_rate, compatible_rate = (Fraction(sum(a - b for a, b, *_ in groups[label]), len(groups[label]))
                                        for label in (DIRECT, COMPATIBLE))
        contrast = direct_rate - compatible_rate
        contrasts[weeks[key]].append(contrast)
        contrasts_by_season[key[0]][weeks[key]].append(contrast)
        sizes[weeks[key]] += sum(map(len, groups.values()))
    weekly = {week: mean(values) for week, values in contrasts.items()}
    actual = report["paired"]
    require(actual["weekly_case_means"] == {week: round(float(value), 9) for week, value in weekly.items()},
            "weekly paired difference")
    require(actual["deployment"] == {season: round(float(mean(map(mean, groups.values()))), 9)
                                     for season, groups in contrasts_by_season.items()}, "deployment differences")
    if weekly:
        point = mean(weekly.values())
        n = len(weekly)
        require(actual["difference"] == round(float(point), 9), "mean paired difference")
        largest = sorted(sizes, key=lambda week: (-sizes[week], week))[0]
        require(actual["largest_week"] == largest, "largest week selection")
        if n > 1:
            reduced = mean(value for week, value in weekly.items() if week != largest)
            require(actual["without_largest_week"] == round(float(reduced), 9), "largest week deletion")
        if n >= 3:
            sampled = [mean(value for week, value in weekly.items() if week != left) for left in weekly]
            se = sqrt(float(Fraction(n - 1, n) * sum((value - mean(sampled)) ** 2 for value in sampled)))
            require(actual["stderr"] == round(se, 9), "jackknife SE")
            require(actual["interval"] == [round(float(point) - 1.96 * se, 9), round(float(point) + 1.96 * se, 9)],
                    "jackknife interval")


def main():
    synthetic()
    sources = list(read_source())
    expected = recount(sources)
    here = Path(__file__).resolve().parent
    with TemporaryDirectory() as temporary:
        private_csv = Path(temporary) / "audit.csv"
        replay = subprocess.check_output(
            [sys.executable, "-I", "-W", "error", str(here / "score.py"), "--audit", str(private_csv)])
        with private_csv.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.reader(handle))[1:]
        observed = {tuple(row[:4]): tuple(row[4:]) for row in rows}
    require(len(rows) == len(observed), "duplicate emitted case-tick row")
    require(expected.keys() == observed.keys(), "per-tick inventory differs")
    for key, result in expected.items():
        require(observed[key] == result, "per-tick label, gate or count differs")
    report = json.loads(replay)
    require(report == json.loads((here / "score.json").read_text(encoding="utf-8")), "saved replay differs")
    assert_report(report, expected, sources)
    print(f"Independent recount agrees on {len(expected)} case-ticks, support, raw counts and grouped contrasts.")


if __name__ == "__main__":
    main()
