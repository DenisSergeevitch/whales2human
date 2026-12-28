"""A new closest match against two clocks. Run from repository root, see plan.md."""

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction as F
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trio_replies as parent

S, MS = parent.SEC, parent.MS


def histories(data, retag):
    """Use one view. Break any possible link across an unknown conversation."""
    bouts = defaultdict(list)
    for _, row in retag:
        tag = row["Tag"].lower()[2:]
        if tag in parent.DEV and row["Bout"].strip():
            number = Decimal(row["Bout"])
            if number.is_finite() and number == int(number):
                bouts[tag].append((parent.ns(row["TsTo"]), int(number)))

    recs = defaultdict(list)
    for line, row in data:
        rec, tag = row["REC"], row["REC"][2:6]
        if tag not in parent.DEV:
            continue
        times = tuple(accumulate(parent.intervals(row), initial=parent.ns(row["TsTo"])))
        if times[-1] < (parent.DEV[tag] - 30) * S:
            recs[rec].append(parent.Call(line, rec, int(row["Whale"]), times))

    scope = {}
    for rec, calls in recs.items():
        calls.sort(key=lambda c: (c.t, c.line))
        last = None
        for c in calls:
            candidates = {b for t, b in bouts[rec[2:6]] if abs(c.t - t) <= 2 * MS}
            bout = candidates.pop() if len(candidates) == 1 else None
            if bout is None or bout != last:
                start = c.line
            scope[c.line] = start if bout is not None else None
            last = bout
    return recs, scope


def pulse_lookup(data, retag):
    def key(tag, row):
        return tag, parent.ns(row["TsTo"]), parent.intervals(row)

    count = Counter(key(row["REC"][2:6], row) for _, row in data)
    links = defaultdict(list)
    for _, row in retag:
        if int(row["nClicks"]) <= 41:
            links[key(row["Tag"].lower()[2:], row)].append(row)

    pulses = {}
    for line, row in data:
        k = key(row["REC"][2:6], row)
        if count[k] == len(links[k]) == 1:
            values = [Decimal(links[k][0][f"IPI{i}"] or 0) for i in range(1, 41)]
            good = [v for v in values if v.is_finite() and 0 < v != 65535]
            if len(good) >= 3:
                pulses[line] = median(good)
    return pulses


def pulse_vote(case, pulses):
    values = [pulses.get(c.line) for c in (case.a, case.b, case.c, case.target)]
    if None in values:
        return "missing"
    cut = Decimal("0.10")
    if any(abs(x - y) <= cut for x, y in combinations(values[:3], 2)):
        return "close"
    gaps = [abs(v - values[3]) for v in values[:3]]
    if min(gaps) <= Decimal("0.05") and sorted(gaps)[1] > cut:
        return "ABC"[gaps.index(min(gaps))]
    return "ambiguous"


def distance(x, y):
    def positions(c):
        return [F(t - c.t) / F(c.times[4] - c.t) for t in c.times[1:4]]

    return sum((u - v) ** 2 for u, v in zip(positions(x), positions(y)))


@dataclass(frozen=True)
class Forecast:
    clock: str
    rule: str
    size: int
    probability: F


def predict(case, calls, scope):
    a, b, c = case.a, case.b, case.c
    t = a.times[4]
    group = scope[a.line]
    if group is None or group != scope[b.line] or group != scope[c.line]:
        return "scope"
    counts = Counter(x.t for x in calls if x.t < a.t)
    prior = [x for x in calls if a.t - 60 * S <= x.t < a.t and scope[x.line] == group]
    due = []
    for template in (b, c):
        starts = [
            F(x.t)
            for x in prior
            if x.role == template.role and t - 30 * S <= x.t and counts[x.t] == 1
        ]
        if len(starts) < 2:
            return "pace"
        due.append(starts[-1] + median([v - u for u, v in pairwise(starts[-4:])]))
    if due[0] == due[1]:
        return "tie"
    d, r, first, second = (b, c, "B", "C") if due[0] < due[1] else (c, b, "C", "B")
    marks = [(u, x.line) for x in calls for u in x.times if u <= t]
    pool = [a] + [
        x
        for x in prior
        if x.role == a.role
        and x.valid
        and x.times[4] < a.t
        and not parent.contested(x, x.times[:5], marks, t)
    ]
    if len(pool) < 2:
        return "no-peer"
    gaps = [distance(x, r) for x in pool]
    best = gaps.index(min(gaps))
    possible = gaps.count(gaps[best]) == 1 and gaps[best] < distance(pool[best], d)
    return Forecast(
        first, second if possible and best == 0 else first, len(pool), F(int(possible), len(pool))
    )


def check_cutoff(case, calls, scope, prediction):
    t = case.a.times[4]
    prefix = [replace(x, times=tuple(u for u in x.times if u <= t)) for x in calls if x.t <= t]
    a = next(x for x in prefix if x.line == case.a.line)
    marks = [(u, x.line) for x in prefix for u in x.times]
    check = parent.forecast(a, prefix, marks)
    assert (check.b.line, check.c.line) == (case.b.line, case.c.line)
    assert predict(check, prefix, scope) == prediction
    other = parent.Call(-1, a.rec, case.b.role, (t,))
    assert parent.forecast(a, prefix + [other], marks + [(t, -1)]) == "clash"


def evaluate(case, p, scope, pulses):
    outcome = case.outcome
    if outcome in ("A", "B", "C", "outside") and scope[case.target.line] != scope[case.a.line]:
        outcome = "boundary"
    unresolved = outcome not in ("A", "B", "C", "outside")
    vote = "-" if unresolved else pulse_vote(case, pulses)
    clock = int(p.clock == outcome)
    rule = int(p.rule == outcome)
    rival = int(outcome in ("B", "C")) - clock
    result = {
        "rule": rule,
        "clock": clock,
        "recent": int(outcome == "B"),
        "control": clock + p.probability * (rival - clock),
        "possible": int(bool(p.probability)),
        "best_posthoc": max(clock, rival if p.probability else 0),
        "switch": int(p.rule != p.clock),
        "resolved": int(p.rule != p.clock and outcome in ("B", "C")),
    }
    for mask, free in (
        ("gap", unresolved),
        ("pulse", unresolved or vote != outcome),
        ("all", True),
    ):
        radius = int(free and p.rule != p.clock)
        result[mask + "_lo"] = -radius if radius else rule - clock
        result[mask + "_hi"] = radius if radius else rule - clock
    return outcome, vote, result


def summarize(rows, omit=None):
    dates = [group for tag, group in rows.items() if tag != omit and group]
    if not dates:
        print("omit", omit, "undefined")
        return

    def average(key):
        return mean(F(sum(r[key] for r in group), len(group)) for group in dates)

    print(
        "omit",
        omit,
        "dates",
        len(dates),
        "possible dates",
        sum(any(r["possible"] for r in group) for group in dates),
        "gain vs clock",
        average("rule") - average("clock"),
        "vs control",
        average("rule") - average("control"),
    )
    if omit is None:
        print("post hoc best vs recent", average("best_posthoc") - average("recent"))
        for mask in ("gap", "pulse", "all"):
            print(mask, average(mask + "_lo"), average(mask + "_hi"))


def run(data, retag, name):
    issued, _, _ = parent.collect(data, parent.DEV, name)
    if name == "full":
        assert len(issued) == 186
    recs, scope = histories(data, retag)
    pulses = pulse_lookup(data, retag)
    rows = defaultdict(list)
    screens = defaultdict(Counter)
    print("issue REC A B C next clock rule pool control_switch outcome pulse")
    for case in issued:
        a = case.a
        calls = recs[a.rec]
        p = predict(case, calls, scope)
        check_cutoff(case, calls, scope, p)
        print(
            "issue",
            a.rec,
            a.line,
            case.b.line,
            case.c.line,
            case.target.line if case.target else "-",
            end=" ",
        )
        if isinstance(p, str):
            screens[case.tag][p] += 1
            print(p)
            continue
        outcome, vote, result = evaluate(case, p, scope, pulses)
        print(p.clock, p.rule, p.size, p.probability, outcome, vote)
        rows[case.tag].append(result)
        screens[case.tag]["kept"] += 1
        screens[case.tag]["target-" + outcome] += 1
    print("cutoff PASS", len(issued))
    for tag in parent.DEV:
        print(tag, dict(screens[tag]))
        if rows[tag]:
            print(tag, {k: sum(x[k] for x in rows[tag]) for k in rows[tag][0]})
    pooled = [r for day in rows.values() for r in day]
    if pooled:
        print("pooled", len(pooled), {k: sum(r[k] for r in pooled) for k in pooled[0]})
    summarize(rows)
    for tag in rows:
        if rows[tag]:
            summarize(rows, tag)


if __name__ == "__main__":
    dialogues = parent.read(Path(sys.argv[1]), parent.S01)
    retagged = parent.read(Path(sys.argv[2]), parent.S19A)
    run(dialogues, retagged, "full")
    run([(line, row) for line, row in dialogues if line not in (52, 129)], retagged, "without-two")
