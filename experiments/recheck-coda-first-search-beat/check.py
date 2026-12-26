"""Independent Decimal recount of the parent panel, witnesses and sham support."""

from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
from statistics import median
import sys


D = Decimal
TAGS = dict(zip(
    "sw106b sw061b sw078c sw090b sw091a sw091b sw097a sw133a".split(),
    "2014-04-16 2015-03-02 2015-03-19 2015-03-31 2015-04-01 2015-04-01 2015-04-07 2016-05-12".split(),
))
SHA = [
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
]


def parsed(value):
    try:
        return D(value)
    except InvalidOperation:
        return D("NaN")


def table(file):
    with file.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def year_first(text):
    fields = text.strip().replace("/", "-").split("-")
    if len(fields[0]) != 4:
        fields = fields[::-1]
    return f"{int(fields[0]):04}-{int(fields[1]):02}-{int(fields[2]):02}"


def own_clock(five):
    minute = [b[0] - a[0] for a, b in zip(five, five[1:])]
    period = median(minute)
    if min(minute) < max(D(".25"), D(".8") * period) or max(minute) > min(D("2.5"), D("1.2") * period):
        return None
    distance = five[-1][1] - five[0][1]
    return (period, five[-1][1], distance / (five[-1][0] - five[0][0]),
            (minute[-1] - minute[0]) / period)


def candidate_options(seq, times, coda_times, real, early, already, attrition):
    _, a, q, b, clock = real
    period, z, v, trend = clock
    low = q - (600 if early else 300)
    high = q - (300 if early else 60)
    result = []
    for i in range(max(4, bisect_left(times, low - D("2.5"))), bisect_right(times, high)):
        if i in already:
            continue
        attrition["start"] += 1
        history = seq[i - 4:i + 1]
        zone = own_clock(history)
        if zone is None or not all(n.is_finite() for n in zone):
            continue
        attrition["regular_depth"] += 1
        pc, zc, vc, tc = zone
        bc = times[i]
        ac = bc + (a - b) * pc / period
        qc = bc + (q - b) * pc / period
        if not (low <= qc <= high) or (early and qc == high) or qc + 3 * pc >= a:
            continue
        attrition["placement"] += 1
        if history[0][0] < ac - 10 or not bc < ac <= qc < bc + pc:
            continue
        if i + 1 < len(times) and times[i + 1] <= qc:
            continue
        attrition["prefix"] += 1
        if bisect_right(coda_times, qc) > bisect_left(coda_times, ac - 10):
            continue
        attrition["quiet"] += 1
        costs = [abs(zc - z) / 50, abs(vc - v) / D(".4"),
                 abs((pc / period).ln()) / D(".15"), abs(tc - trend) / D(".15")]
        if max(costs) > 1:
            continue
        attrition["matched"] += 1
        result.append((sum(costs), -qc, i, ac, pc))
    return min(result) if result else None


def strict_source(tag, a):
    return tag not in {"sw106b", "sw078c", "sw091a"} and not (
        tag == "sw090b" and D("28480") <= a <= D("28500"))


def positive_checks(times, marks, a, q, b, p):
    i = bisect_right(times, q)
    after = [value for value in times[i:i + 3] if value <= q + 3 * p]
    deadline = b + D("1.25") * p
    witness = bool(after and after[0] <= deadline)
    collision = {
        str(radius): any(bisect_right(marks, point + radius) > bisect_left(marks, point - radius)
                         for point in [b + p, *after[:1]])
        for radius in (D(".025"), D(".05"))
    }
    robust = (b < a - D(".05") and q + D(".05") < b + p
              and bisect_right(times, q + D(".05")) == bisect_left(times, a - D(".05")))
    return witness, collision, robust, robust and any(q + D(".05") < t <= deadline for t in after)


def main():
    retag, source, date_file, cases_file = map(Path, sys.argv[1:])
    for path, expected in zip((retag, source, date_file), SHA):
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected
    dates = {}
    for rec in table(date_file):
        if rec["codaNUM2018"]:
            key = int(rec["codaNUM2018"])
            day = year_first(rec["Date"])
            assert dates.setdefault(key, day) == day
    codas = {tag: [] for tag in TAGS}
    votes = {tag: Counter() for tag in TAGS}
    for line, rec in enumerate(table(retag), 2):
        if (tag := rec["Tag"].strip()) not in codas:
            continue
        key = parsed(rec["codaNUM2018"])
        if key in dates:
            votes[tag][dates[key]] += 1
        a = parsed(rec["TsTo"])
        if a.is_finite():
            codas[tag].append((line, a, rec))
    for tag in TAGS:
        vote = votes[tag].most_common(2)
        assert vote[0][0] == TAGS[tag] and (len(vote) == 1 or vote[0][1] > vote[1][1])
    listed = {tag: [] for tag in TAGS}
    full_names = {f'sw{date[2:4]}_{tag[2:]}': tag for tag, date in TAGS.items()}
    with source.open(encoding="utf-8") as stream:
        next(stream)
        for line in stream:
            fields = line.split()
            if len(fields) < 4 or (tag := full_names.get(fields[2].strip('"'))) is None:
                continue
            t = D(fields[1])
            if tag == "sw091a" and t > 6432:
                t -= D("11.23")
            listed[tag].append((t, parsed(fields[3])))
    expected_cases = {case["row"]: case for case in json.loads(cases_file.read_text(encoding="utf-8"))["cases"]}
    independent = Counter()
    attrition = [Counter(), Counter()]
    for tag, raw in sorted(listed.items()):
        raw.sort(key=lambda item: item[0])
        before_dedup = [t for t, _ in raw]
        unique = {}
        for t, z in raw:
            unique.setdefault(t, z)
        seq = list(unique.items())
        times = list(unique)
        onsets = sorted(a for _, a, _ in codas[tag])
        coda_marks = []
        for _, a, rec in codas[tag]:
            n = parsed(rec["nClicks"])
            if not n.is_finite() or n != n.to_integral_value() or not 2 <= n <= 41:
                continue
            gaps = [parsed(rec[f"ICI{k}"]) for k in range(1, int(n))]
            if all(gap.is_finite() and gap > 0 for gap in gaps):
                coda_marks.append(a)
                for gap in gaps:
                    a += gap
                    coda_marks.append(a)
        coda_marks.sort()
        used = [set(), set()]
        targets = []
        for locator, a, rec in codas[tag]:
            if parsed(rec["Focal"]) != 0:
                continue
            prefix = before_dedup[bisect_left(before_dedup, a - 10):bisect_right(before_dedup, a)]
            if len(prefix) < 4 or a - prefix[-1] > 2 or any(
                not D(".25") <= t2 - t1 <= D("2.5") for t1, t2 in zip(prefix, prefix[1:])
            ):
                continue
            reported = expected_cases.pop(locator)
            independent["parent"] += 1
            reason = None
            n = parsed(rec["nClicks"])
            gap = parsed(rec["ICI1"])
            i = bisect_left(times, a)
            if tag == "sw091a" and round(a, 2) in (D("8041.20"), D("8049.10")):
                reason = "parent_copy"
            elif not (n.is_finite() and n == n.to_integral_value() and n >= 2 and gap.is_finite() and 0 < gap <= 1):
                reason = "invalid_coda_prefix"
            elif i < 5 or times[i - 5] < a - 10:
                reason = "short_history"
            else:
                profile = own_clock(seq[i - 5:i])
                q = a + gap
                b = times[i - 1]
                if profile is None:
                    reason = "irregular_history"
                elif not all(x.is_finite() for x in profile):
                    reason = "missing_depth"
                elif q >= b + profile[0]:
                    reason = "beat_due"
                elif i < len(times) and times[i] <= q:
                    reason = "search_mark_in_prefix"
                elif q + 3 * profile[0] > times[-1]:
                    reason = "short_file_extent"
                else:
                    targets.append((q, locator, a, b, profile, reported))
            if reason is not None:
                assert reported["status"] == reason, (locator, reason, reported["status"])
                independent[reason] += 1
        available_at = D("-Infinity")
        for q, locator, a, b, profile, reported in sorted(targets):
            if q < available_at:
                assert reported["status"] == "overlap_thinned"
                independent["overlap_thinned"] += 1
                continue
            p = profile[0]
            available_at = q + 3 * p
            assert reported["status"] == "eligible"
            on_time, collision, robust, robust_on_time = positive_checks(times, coda_marks, a, q, b, p)
            assert reported["real"]["witness"] == on_time
            assert reported["real"]["collision"] == collision
            assert reported["real"]["stress_eligible"] == robust
            assert reported["real"]["stress_witness"] == robust_on_time
            independent["eligible"] += 1
            independent["witness"] += on_time
            independent["strict_witness"] += on_time and strict_source(tag, a)
            independent["clock_robust_eligible"] += robust
            independent["clock_robust_witness"] += robust_on_time
            independent["clean_25ms_witness"] += on_time and not collision["0.025"]
            independent["clean_50ms_witness"] += on_time and not collision["0.05"]
            independent["strict_clean_50ms_clock_robust_witness"] += (
                robust_on_time and not collision["0.05"] and strict_source(tag, a))
            for arm, earlier in enumerate((False, True)):
                label = ("control", "lead")[arm]
                option = candidate_options(seq, times, onsets, (locator, a, q, b, profile),
                                           earlier, used[arm], attrition[arm])
                assert (option is None) == (label not in reported), (locator, label)
                if option is not None:
                    _, negative_qc, j, _, pc = option
                    used[arm].add(j)
                    i = bisect_right(times, -negative_qc)
                    control_hit = i < len(times) and times[i] <= times[j] + D("1.25") * pc
                    assert abs(float(-negative_qc) - reported[label]["event"]["q"]) < 1e-8
                    assert reported[label]["witness"] == control_hit
                    independent[label] += 1
    assert not expected_cases, f"Parent rows left unchecked: {list(expected_cases)}"
    print(json.dumps({"checks": independent, "control_candidates": attrition[0],
                      "earlier_lead_candidates": attrition[1]}, indent=2))
    print("VERIFY: PASS")


if __name__ == "__main__":
    main()
