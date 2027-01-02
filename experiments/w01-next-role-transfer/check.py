"""Independent replay with rational clocks and indexed three-mark links."""
import bisect
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

DATES = "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()
LIMIT = dict(zip("sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split(),
                 zip(DATES, (9925, 0, 0, 0, 0, 0, 0),
                     (30598, 23339, 31572, 26738, 35538, 34153, 32423))))
HERE = Path(__file__).resolve().parent
FLAGGED = set(map(int, """
106 110 156 161 166 169 175 176 182 269 293 396 465 550 552 555 558 644 779 781 859 860 883 892 896 1013 1038 1072 1194 1198 1206 1237 1238 1340 1347 1376 1379 1391 1432 1458 1473 1637 1644 1645 1650 1657 1695 1699 1753 1802 1843 1882 1883 2197 2238 2254 2420 2452 2459 2555 2571 2605 2708 2773 2774 2838 2860 3137 3165 3228 3313 3367 3368 3415 3462 3641
""".split()))
EPS = F(1, 1000)


def load(path, sha, secondary=False):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha
    result = {}
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6] if secondary else row["Tag"]
            block = "" if secondary else row["Bout"]
            if tag not in LIMIT or not row["Whale"] or not row["REC"] or not (secondary or block):
                continue
            _, start, stop = LIMIT[tag]
            try:
                time = F(row["TsTo"])
            except ValueError:
                continue
            if start <= time < stop:
                gaps = []
                marks = [time]
                for index in range(1, int(F(row["nClicks"] or 1))):
                    try:
                        gap = F(row.get(f"ICI{index}", ""))
                    except ValueError:
                        break
                    if gap <= 0:
                        break
                    gaps.append(gap)
                    marks.append(marks[-1] + gap)
                result[number] = (tag, row["REC"], block, row["Whale"], marks, gaps)
    return result


def match(left, right, shift=0):
    onsets = defaultdict(list)
    for rid, (tag, _, _, _, marks, gaps) in right.items():
        if len(gaps) >= 2:
            onsets[tag].append((marks[0], rid))
    for values in onsets.values():
        values.sort()
    outgoing = defaultdict(list)
    incoming = Counter()
    for lid, (tag, _, _, _, marks, gaps) in left.items():
        if len(gaps) < 2:
            continue
        values = onsets[tag]
        begin = bisect.bisect_left(values, (marks[0] - shift - EPS, 0))
        end = bisect.bisect_right(values, (marks[0] - shift + EPS, float("inf")))
        for _, rid in values[begin:end]:
            remote = right[rid][5]
            if max(abs(gaps[0] - remote[0]), abs(gaps[1] - remote[1])) <= EPS:
                outgoing[lid].append(rid)
                incoming[rid] += 1
    return {lid: rids[0] for lid, rids in outgoing.items()
            if len(rids) == 1 and incoming[rids[0]] == 1}


def clock(data, row):
    return data[row][4][0]


def opens(data, row):
    tag, _, _, _, marks, gaps = data[row]
    if len(marks) < 9 or marks[8] + 10 >= LIMIT[tag][2]:
        return False
    measured = [1000 * gap for gap in gaps[:8]]
    if min(measured) < 15 or max(measured[:2]) > 230:
        return False
    offset = 0 if max(measured[:2]) < 100 else measured.index(max(measured[:2])) + 1
    values = sorted(measured[offset:offset + 6])
    return 60 <= values[2] + values[3] <= 120


def record(data, a, ordered):
    t = data[a][4][8]
    for b in ordered:
        if clock(data, b) < t and data[b][3] != data[a][3]:
            break
    else:
        return ()
    if not (t - 10 <= clock(data, b) < clock(data, a)):
        return ()
    others = [row for row in ordered if data[row][3] == data[b][3]]
    for prior in others:
        if t - 40 <= clock(data, prior) < clock(data, b):
            break
    else:
        return ()
    if clock(data, b) - clock(data, prior) > 30 or any(
        clock(data, a) <= mark < t for row in others if clock(data, row) < t
        for mark in data[row][4]
    ):
        return ()
    target = next((row for row in reversed(others)
                   if t <= clock(data, row) <= t + 10), None)
    if target is not None:
        target = min(row for row in others if clock(data, row) == clock(data, target))
    return prior, b, target


def order(data, rows):
    return sorted(rows, key=lambda row: (-clock(data, row), row))


def first_warning(data, row):
    _, _, _, _, marks, gaps = data[row]
    for index in range(8, len(marks)):
        if gaps[index - 1] >= F(1, 10) and marks[index] - marks[8] <= 10:
            return marks[index]
    return None


def touches(data, rows, members, bad, t):
    return any(row in bad and (row in members or
               any(-40 <= mark - t <= 10 for mark in data[row][4])) for row in rows)


def short_or_shared(data, a, recipient):
    rows = [row for row in recipient if row is not None]
    if any(200 * gap < 3 for row in (a, *rows) for gap in data[row][5]):
        return True
    for row in rows:
        for mark in data[a][4]:
            at = bisect.bisect_left(data[row][4], mark - EPS)
            if at < len(data[row][4]) and data[row][4][at] <= mark + EPS:
                return True
    return False


def summarize(retag, s01):
    links = match(retag, s01)
    assert not match(retag, s01, -30) and not match(retag, s01, 30)
    reverse = {r: l for l, r in links.items()}
    groups = defaultdict(list)
    recs = defaultdict(list)
    totals = defaultdict(Counter)
    strict = Counter()
    for row, fields in retag.items():
        groups[fields[:3]].append(row)
    for row, fields in s01.items():
        recs[fields[1]].append(row)
    for rows in groups.values():
        order_a = order(retag, rows)
        seen = set()
        for a in sorted((row for row in rows if opens(retag, row)),
                        key=lambda row: (retag[row][4][8], row)):
            rec_a = record(retag, a, order_a)
            if not rec_a:
                continue
            prior_a, last_a, target_a = rec_a
            key = (retag[last_a][3], clock(retag, last_a))
            if key in seen:
                continue
            seen.add(key)
            counts = totals[LIMIT[retag[a][0]][0]]
            counts["roster"] += 1
            t = retag[a][4][8]
            if touches(retag, rows, (a, *rec_a), FLAGGED, t):
                counts["retag_excluded"] += 1
                continue
            if a not in links:
                counts.update(("cue_unknown", "joint_unknown"))
                continue
            b = links[a]
            rec_rows = recs[s01[b][1]]
            common = set(links[row] for row in rows if row in links).intersection(rec_rows)
            b_opens = opens(s01, b)
            rec_b = record(s01, b, order(s01, common)) if b_opens else ()
            if touches(s01, rec_rows, (b, *rec_b), {52, 129, 3514}, t):
                counts["dialogue_excluded"] += 1
                continue
            if any(reverse[row] in FLAGGED for row in rec_b if row is not None):
                counts["retag_excluded"] += 1
                continue
            u = first_warning(retag, a)
            v = first_warning(s01, b) if b_opens else None
            same = b_opens and (u == v or u is not None and v is not None and abs(u - v) <= EPS)
            warning_same = same and u is not None
            event = Counter(("cue_same" if same else "cue_changed",))
            if warning_same:
                event["warning_same"] += 1
            if any(row not in reverse and -40 <= clock(s01, row) - t <= 10 for row in rec_rows):
                event.update(("unmapped_s01", "joint_unknown"))
            else:
                past, future = "unknown", "unknown"
                if rec_b and prior_a in links and last_a in links:
                    past = "same" if rec_b[:2] == (links[prior_a], links[last_a]) else "changed"
                if target_a in links and rec_b and rec_b[2] is not None:
                    future = "same" if rec_b[2] == links[target_a] else "changed"
                event.update(("anchor_" + past, "target_" + future))
                if "changed" in (past, future):
                    event["joint_changed"] += 1
                    event["warning_joint_changed"] += int(warning_same)
                elif past == future == "same":
                    event["joint_same"] += 1
                else:
                    event["joint_unknown"] += 1
                if future == "same":
                    event["score_pairs"] += 1
                    for label, emit, response in (
                        ("retag_warning", u, clock(retag, target_a)),
                        ("retag_nine", t, clock(retag, target_a)),
                        ("dialogue_warning", v, clock(s01, rec_b[2])),
                        ("dialogue_nine", s01[b][4][8], clock(s01, rec_b[2])),
                    ):
                        event[label] += int(emit is not None and 0 < response - emit <= 2)
            counts.update(event)
            if not short_or_shared(retag, a, rec_a) and not short_or_shared(s01, b, rec_b):
                strict.update(event)

    def pool(keys):
        result = Counter()
        for date in keys:
            result.update(totals[date])
        return result

    return {
        "links": len(links),
        "by_date": totals,
        "pooled": pool(totals),
        "strict": strict,
        "omit": {date: pool(set(totals) - {date}) for date in totals},
    }


def main():
    a, b = sys.argv[1:]
    result = summarize(
        load(a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
        load(b, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", True),
    )
    replay = subprocess.check_output([sys.executable, "-I", HERE / "score.py", a, b], text=True)
    observed = json.loads(replay)
    assert observed == result, (observed, result)
    print(replay, end="")
    print("CHECK PASS: independent opportunity, linkage and score recount")


if __name__ == "__main__":
    main()
