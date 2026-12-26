"""Independently recount T-3216 with Decimal seconds and direct scans."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import mean, median
import subprocess
import sys

MS2 = D(".002")
NANO = 10**9
GROUPS = dict(zip(("sw106a", "sw114a", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"),
                  ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
                   "2015-03-26", "2015-03-31")))
SPLIT = {"sw061b002", "sw061b003", "sw061b004"}


def checked_rows(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Invalid input digest: {path.name}")
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def reconstruct(dialogues, retag):
    table = defaultdict(list)
    for line, row in enumerate(checked_rows(dialogues,
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"), 2):
        rec = row["REC"]
        if rec[:6] not in GROUPS:
            continue
        onset = D(row["TsTo"])
        clicks = [onset]
        n, role = int(row["nClicks"]), int(row["Whale"])
        if min(n, role) < 1 or onset * NANO % 1:
            raise ValueError(f"Bad S01 line {line}")
        for i in range(1, n):
            gap = D(row[f"ICI{i}"])
            if gap <= 0 or gap * NANO % 1:
                raise ValueError(f"Bad S01 gap at line {line}")
            clicks.append(clicks[-1] + gap)
        table[rec].append((onset, line, role, clicks))
    for rows in table.values():
        rows.sort()

    alternate = []
    for row in checked_rows(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        if row["Tag"].lower() == "sw061b" and row["Bout"]:
            bout = D(row["Bout"])
            if bout.is_finite() and bout % 1 == 0:
                alternate.append((retag_time(row["TsTo"]), int(bout), row))
    return table, alternate


def retag_time(text):
    return D(int(D(text) * NANO)) / NANO


def conversations(rec, rows, alternate):
    if rec not in SPLIT:
        return [0 for _ in rows], [0 for _ in rows]
    direct = []
    for start, _, _, clicks in rows:
        possible = []
        for t, bout, row in alternate:
            if -MS2 <= start - t <= MS2:
                possible.append((bout, row))
        distinct = {bout for bout, _ in possible}
        if len(distinct) > 1:
            consistent = set()
            for bout, row in possible:
                if D(row["nClicks"]) != len(clicks):
                    continue
                gaps = [clicks[i] - clicks[i - 1] for i in (1, 2) if i < len(clicks)]
                checks = [row[f"ICI{i}"] and abs(retag_time(row[f"ICI{i}"]) - gap) <= MS2
                          for i, gap in enumerate(gaps, 1)]
                if all(checks):
                    consistent.add(bout)
            distinct = consistent
        direct.append(distinct.pop() if len(distinct) == 1 else None)

    bracketed = direct.copy()
    known = [i for i, bout in enumerate(direct) if bout is not None]
    for first, last in zip(known, known[1:]):
        if direct[first] == direct[last]:
            bracketed[first:last] = [direct[first]] * (last - first)
    return direct, bracketed


def nearby(other_clicks, row, time, through):
    return any(source != row[1] and abs(time - click) <= MS2 and click <= through
               for click, source in other_clicks)


def gap_matches(x, y):
    if len(x[3]) < 5 or len(y[3]) < 5:
        return False
    return max(abs((x[3][k + 1] - y[3][k + 1]) - (x[3][k] - y[3][k]))
               for k in range(4)) <= MS2


def parent_rows(rows, all_clicks, frequency):
    for i in range(len(rows) - 2):
        a, b, c = rows[i:i + 3]
        ts_b = b[0]
        if a[2] == b[2] or ts_b - a[0] > D("1.5") or not ts_b + 1 < c[0] <= ts_b + 5:
            continue
        if frequency[a[0]] != 1 or frequency[ts_b] != 1:
            continue
        if not any(a[0] - 30 <= row[0] and row[2] != a[2] and row[2] != b[2]
                   for row in rows[:i]):
            continue
        if nearby(all_clicks, a, a[0], ts_b + 1) or nearby(all_clicks, b, ts_b, ts_b + 1):
            continue
        if gap_matches(a, b) and max(a[3][4], b[3][4]) <= ts_b + 1:
            continue
        if any(row[3][-1] >= c[0] for row in rows[:i + 2]):
            continue
        if not nearby(all_clicks, c, c[0], c[0] + MS2):
            yield i + 2, c[2] not in (a[2], b[2])


def rank_order(values):
    return ("AB" if values[0] < values[1] else "BA" if values[0] > values[1] else "tie")


def followup(i, rows, times, frequency, scope):
    a, b, c = rows[i - 2:i + 1]
    now = c[3][-1]
    result = dict(anchor=[a[1], b[1], c[1]], t=int(now * NANO),
                  forecast="issued", clock="unavailable", scaled="unavailable",
                  strict=None, loose=None, follow=[])
    marked = scope[i]
    if marked is None or any(scope[j] != marked for j in (i - 2, i - 1)):
        result["forecast"] = "anchor scope"
        return result
    if any(row[0] <= now for row in rows[i + 1:]):
        result["forecast"] = "anchor competing start or click"
        return result
    if any(nearby(times, row, click, now) for row in (a, b, c) for click in row[3]):
        result["forecast"] = "anchor competing start or click"
        return result
    if any(gap_matches(x, y) for x, y in combinations((a, b, c), 2)):
        result["forecast"] = "anchor prefix copy"
        return result

    history = defaultdict(list)
    for j in range(i, -1, -1):
        start, _, role, clicks = rows[j]
        if start < now - 30 or scope[j] != marked:
            break
        if frequency[start] == 1 and clicks[-1] <= now:
            history[role].append(start)
    if all(len(history[row[2]]) >= 2 for row in (a, b)):
        recent = [history[row[2]][0] for row in (a, b)]
        periods = []
        for anchor in (a, b):
            life = history[anchor[2]][:4]
            periods.append(median(x-y for x, y in zip(life, life[1:])))
        result["clock"] = rank_order([x + y for x, y in zip(recent, periods)])
        result["scaled"] = rank_order([(x - now) / y for x, y in zip(recent, periods)])

    follow = []
    for j in (i + 1, i + 2):
        if j >= len(rows) or scope[j] != marked:
            result.update(strict="follow-up boundary", loose="follow-up boundary")
            return result
        candidate = rows[j]
        if candidate[0] > now + 8:
            result.update(strict="fewer than two in horizon", loose="fewer than two in horizon")
            return result
        result["follow"].append(candidate[1])
        follow.append(candidate)
    if any(frequency[row[0]] != 1 or nearby(times, row, row[0], row[0] + MS2) for row in follow):
        result.update(strict="follow-up tied or contested", loose="follow-up tied or contested")
        return result

    role_names = {a[2]: "A", b[2]: "B"}
    result["loose"] = "".join(role_names.get(row[2], "X") for row in follow)
    if any(nearby(times, row, click, click + MS2) for row in follow for click in row[3]):
        result["strict"] = "follow-up tied or contested"
    elif any(any(prior[0] < follow_row[0] <= prior[3][-1] for prior in rows)
             for follow_row in follow):
        result["strict"] = "follow-up overlap"
    else:
        result["strict"] = result["loose"]
    return result


def tally(cases):
    issued = [x for x in cases if x["forecast"] == "issued"]
    observed = [x for x in issued if x["strict"] in ("AB", "BA")]
    compared = [x for x in observed if x["clock"] in ("AB", "BA")]
    scaled = [x for x in observed if x["scaled"] in ("AB", "BA")]
    unmatched = [x for x in compared if x["clock"] == "BA"]
    order_wins = sum(x["strict"] == "AB" for x in unmatched)
    clock_wins = sum(x["strict"] == "BA" for x in unmatched)
    unknown = sum(x["clock"] == "BA" and x["strict"].startswith(("follow-up", "fewer"))
                  for x in issued)
    return dict(anchors=len(cases), forecast=dict(Counter(x["forecast"] for x in cases)),
                outcomes=dict(Counter(x["strict"] for x in issued)),
                loose_outcomes=dict(Counter(x["loose"] for x in issued)),
                clock=dict(Counter(x["clock"] for x in issued)), compared=len(compared),
                order_hits=sum(x["strict"] == "AB" for x in compared),
                clock_hits=sum(x["clock"] == x["strict"] for x in compared),
                scaled_compared=len(scaled), scaled_hits=sum(x["scaled"] == x["strict"] for x in scaled),
                disagreements=len(unmatched), AB_disagreements=order_wins, BA_disagreements=clock_wins,
                unknown_disagreements=unknown,
                unknown_completion=[(order_wins - clock_wins + signed)/(len(unmatched) + unknown)
                                    for signed in (-unknown, unknown)] if unmatched or unknown else None)


def group(cases):
    dates = {day: tally([case for case in cases if case["date"] == day]) for day in GROUPS.values()}
    diff = {day: (counts["AB_disagreements"] - counts["BA_disagreements"]) / counts["disagreements"]
            for day, counts in dates.items() if counts["disagreements"]}
    total = tally(cases)
    return dict(dates=dates, total=total, equal_date_gain=mean(diff.values()) if diff else None,
                leave_one_date_out={day: mean(x for d, x in diff.items() if d != day)
                                    if set(diff) - {day} else None for day in dates},
                support=(total["disagreements"] >= 10 and len(diff) >= 3
                         and bool(set(diff) - {"2015-03-02"})))


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict) and set(expected) == set(actual):
        for key in expected:
            compare(expected[key], actual[key], f"{path}/{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, pair in enumerate(zip(expected, actual)):
            compare(*pair, f"{path}/{index}")
    elif isinstance(expected, float) and isinstance(actual, float) and abs(expected - actual) < 1e-12:
        return
    elif expected != actual:
        raise AssertionError(f"Mismatch at {path}: {expected!r} != {actual!r}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dialogues", type=Path)
    cli.add_argument("retag", type=Path)
    cli.add_argument("--score-details", type=Path)
    args = cli.parse_args()
    table, alternate = reconstruct(args.dialogues, args.retag)
    parent, strict, relaxed = [], [], []
    for rec, rows in sorted(table.items()):
        clicks = [(click, line) for _, line, _, marks in rows for click in marks]
        frequency = Counter(row[0] for row in rows)
        direct, filled = conversations(rec, rows, alternate)
        for i, outside in parent_rows(rows, clicks, frequency):
            parent.append([rec, rows[i - 2][1], rows[i - 1][1], rows[i][1], outside])
            if outside:
                meta = {"rec": rec, "date": GROUPS[rec[:6]]}
                primary = followup(i, rows, clicks, frequency, direct)
                strict.append(meta | primary)
                relaxed.append(meta | followup(i, rows, clicks, frequency, filled))

                cutoff = rows[i][3][-1]
                visible = [row for row in rows if row[0] <= cutoff]
                replay = followup(i, visible, [(t, line) for t, line in clicks if t <= cutoff],
                                  Counter(row[0] for row in visible), direct[:len(visible)])
                for decision in ("forecast", "clock", "scaled"):
                    compare(primary[decision], replay[decision], f"{rec}/{rows[i][1]}/{decision}")
    if (len(parent), len(strict)) != (188, 77):
        raise AssertionError(f"Parent counts disagree: {len(parent)}, {len(strict)}")
    disjoint = []
    for rec in sorted(table):
        end = None
        for case in sorted((x for x in strict if x["rec"] == rec and x["forecast"] == "issued"),
                           key=lambda x: (x["t"], x["anchor"][2])):
            if end is None or case["t"] > end:
                disjoint.append(case)
                end = case["t"] + 8 * NANO
    result = dict(parent_scored=len(parent), parent_outside=len(strict), primary=group(strict),
                  bracketed=group(relaxed), disjoint=group(disjoint),
                  recordings={rec: tally([x for x in strict if x["rec"] == rec])
                              for rec in sorted({x["rec"] for x in strict})})
    if args.score_details:
        actual = json.loads(args.score_details.read_text(encoding="utf-8"))
        compare(dict(parent=parent, primary=strict, bracketed=relaxed, disjoint=disjoint, summary=result),
                actual)
    else:
        command = [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")),
                   str(args.dialogues), str(args.retag)]
        compare(result, json.loads(subprocess.check_output(command, text=True, encoding="utf-8")))
    print(f"PASS: {len(parent)} parent scores, {len(strict)} outside entries, "
          f"{result['primary']['total']['disagreements']} primary disagreements")


if __name__ == "__main__":
    main()
