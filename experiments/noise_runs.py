"""Do adjacent shipping-noise labels give independent opportunities?"""
from collections import Counter, defaultdict
from decimal import Decimal
from datetime import datetime
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean
import argparse
import csv
import openpyxl

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def key(r):
    n = int(r["nClicks"])
    return (r["REC"], Decimal(str(r["TsTo"])), n,
            tuple(Decimal(str(r[f"ICI{i}"] or 0)) for i in range(1, n)))


def join(path, sheet):
    if sha256(path.read_bytes()).hexdigest() != S01 or sha256(sheet.read_bytes()).hexdigest() != S82R:
        raise ValueError("Check the S01 and S82R versions")
    wb = openpyxl.load_workbook(sheet, read_only=True, data_only=True)
    rows = wb["allcodas"].values
    fields = next(rows)
    labels, dates = {}, {}
    extended = defaultdict(list)
    extra_tags = defaultdict(set)
    shortened, origins = [], defaultdict(list)
    wearers = {}
    for j, values in enumerate(rows, 2):
        r = dict(zip(fields, values))
        if not str(r["REC"]).startswith("sw") or not isinstance(r["Date"], datetime):
            continue
        tag = r["REC"][:6]
        if r["Tag"] != tag:
            raise ValueError("Inconsistent recording and tag")
        d = r["Date"].date().isoformat()
        if dates.setdefault(tag, d) != d:
            raise ValueError("Inconsistent date for a tag")
        extra_tags[d].add(tag)
        if r["Focal"] == 1:
            if wearers.setdefault(tag, r["Name"]) != r["Name"]:
                raise ValueError("Inconsistent wearer for a tag")
            y = int(r["URN"]) if r["URN"] in (0, 1) else None
            extended[d, r["REC"]].append((Decimal(str(r["TsTo"])), j, y))
            if r["REC"] == "sw061b00":
                shortened.append((key(r)[1:], j, y))
        if r["Focal"] == 1 and r["URN"] in (0, 1) and r["nClicks"] <= 29:
            k = key(r)
            if k in labels:
                raise ValueError("Ambiguous workbook key")
            labels[k] = int(r["URN"])
    wb.close()
    by_rec, tags = defaultdict(list), defaultdict(set)
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            k = key(r)
            if k in seen:
                raise ValueError("Ambiguous S01 key")
            seen.add(k)
            tag = k[0][:6]
            tags[dates[tag]].add(tag)
            if r["Whale"] == "1":
                by_rec[dates[tag], k[0]].append((k[1], line, labels.get(k)))
                if tag == "sw061b":
                    origins[k[1:]].append((k[0], line))
    counts = Counter(y for group in by_rec.values() for t, line, y in group)
    print("focal labels", counts, "segments with focal rows", len(by_rec))
    if counts[1] + counts[0] != 1083:
        raise ValueError("Expected 1083 labels")
    # Post hoc audit only. Never fill any missing S01 label from this link.
    mapped = []
    for k, j, y in sorted(shortened):
        if len(origins[k]) > 1:
            raise ValueError("Ambiguous shortened key")
        rec, line = next(iter(origins[k]), (None, None))
        mapped.append((rec, line, j, y))
    print("shortened key, S01 groups", Counter(r[0] for r in mapped))
    for u, v in pairwise(mapped):
        if u[-1] != v[-1]:
            print("switch, workbook and S01 lines", u[2], v[2], u[1], v[1])
    return (by_rec, tags), (extended, extra_tags), wearers


def chains(by_rec):
    ties, warm = 0, 0
    for (d, rec), rows in sorted(by_rec.items()):
        counts = Counter(t for t, _, _ in rows)
        chain = []
        for t, line, y in sorted(rows):
            if y is None or counts[t] > 1:
                ties += int(y is not None)
                if chain:
                    yield d, rec, chain
                chain = []
            else:
                chain.append((line, y))
                warm += len(chain) < 4
        if chain:
            yield d, rec, chain
    print("tied labeled, initial labeled rows", ties, warm)


def bounds(rows):
    """Extreme switch counts over all binary fillings. State = last label."""
    low = high = {}
    if len({t for t, _, _ in rows}) != len(rows):
        raise ValueError("Bounds require distinct onsets in the pinned input")
    for _, _, y in sorted(rows):
        choices = [0, 1] if y is None else [y]
        if not low:
            low = high = {k: 0 for k in choices}
            continue
        low = {k: min(v + (j != k) for j, v in low.items()) for k in choices}
        high = {k: max(v + (j != k) for j, v in high.items()) for k in choices}
    return min(low.values()), max(high.values())


def run(data, tags, details, wearers, short=False):
    print("all fourth or later, with known target",
          sum(max(len(z)-3, 0) for z in data.values()),
          sum(y is not None for z in data.values() for t, line, y in sorted(z)[3:]))
    for z in data.values():
        known = [(i, line, y) for i, (_, line, y) in enumerate(sorted(z)) if y is not None]
        for (i, a, before), (j, b, after) in pairwise(known):
            if j-i > 1 and before != after:
                print("forced change across missing values, rows", a, b, j-i-1)

    print("availability", Counter(y for rows in data.values() for _, _, y in rows))
    print("all completions, min/max", *(sum(a) for a in zip(*(bounds(v) for v in data.values()))))
    other = Counter()
    for (day, _), group in data.items():
        for _, _, y in group:
            if y is not None:
                other[day] += 2*y-1
    samples = defaultdict(list)
    changes, adjacent, expected = Counter(), Counter(), Counter()
    lengths = Counter()
    for d, rec, chain in chains(data):
        lengths[len(chain)] += 1
        a = [y for line, y in chain]
        switches = sum(i != j for i, j in pairwise(a))
        if switches:
            print("mixed", d, rec[:6], len(chain), "switches", switches, "first row", chain[0][0])
        changes[d] += switches
        adjacent[d] += len(a)-1
        expected[d] += 2*sum(a)*(len(a)-sum(a))/len(a)
        constant = int(sum(other.values())-other[d] > 0)
        for i in range(3, len(a)):
            last, vote = a[i-1], int(sum(a[i-3:i]) >= 2)
            controls = (last, vote, a[i-3], constant)
            samples[d].append((rec[:6], *(int(x == a[i]) for x in controls)))
            if details and last != vote:
                print("disagreement at line", chain[i][0], d, "last won", last == a[i])
    print("chains, of length >=4", sum(lengths.values()), sum(n for k,n in lengths.items() if k>=4))
    print("switches, adjacent, expected", sum(changes.values()), sum(adjacent.values()), sum(expected.values()))
    print("day adjacent changes expected n correct(last majority old constant) splits")
    for d in sorted(adjacent):
        z = samples[d]
        print(d, adjacent[d], changes[d], round(expected[d],3), len(z),
              *(sum(row[i] for row in z) for i in range(1,5)),
              sum(row[1]!=row[2] for row in z))

    def evaluate(name, dates, omit=()):
        groups = [[r for r in samples[d] if r[0] not in omit] for d in dates]
        groups = [z for z in groups if z]
        if not groups:
            print(name, "no data")
            return
        splits = [sum(r[1]!=r[2] for r in z) for z in groups]
        score = [mean(mean(row[i] for row in z) for z in groups) for i in range(1,5)]
        bound = mean(n/len(z) for n,z in zip(splits,groups))
        if name == "all":
            print("correct counts", *(sum(r[i] for z in groups for r in z) for i in range(1, 5)))
            print("headroom over vote", 1-score[1])
        print(name, len(groups), sum(map(len,groups)), "days disagree", sum(n>0 for n in splits),
              "splits", sum(splits), "last wins", sum(r[1]>r[2] for z in groups for r in z),
              "accuracies", *("%.7f"%x for x in score), "gain, ceiling", score[0]-score[1], bound)
    all_days = sorted(samples)
    evaluate("all", all_days)
    evaluate("early", [d for d in all_days if d < "2015-04-01"])
    evaluate("later", [d for d in all_days if d >= "2015-04-01"])
    evaluate("one-tag dates", [d for d in all_days if len(tags[d])==1])
    if short:
        return
    for d in all_days:
        evaluate("minus "+d, [k for k in all_days if k!=d])
    active = sorted({r[0] for rows in samples.values() for r in rows})
    for tag in active:
        evaluate("minus "+tag, all_days, [tag])
    for name in dict.fromkeys(wearers[tag] for tag in active):
        if name and name != "Unidentified":
            omit = [tag for tag in active if wearers[tag] == name]
            evaluate("minus group " + ",".join(omit), all_days, omit)


def history_bounds(records):
    """Post hoc sensitivity. Score known targets only, never a filled target."""
    from fractions import Fraction
    from itertools import product

    # At most three missing labels per recording can affect these scores.
    # After setting those bits, connect successive anchors as cheaply as
    # possible. This attains the minimum changes for each score.
    cases, missing = Counter(), Counter()
    choices = {}
    for (day, rec), rows in sorted(records.items()):
        times, lines, labels = zip(*sorted(rows))
        if len(set(times)) != len(times):
            raise ValueError("Ties in linked records")
        target = [i for i in range(3, len(labels)) if labels[i] is not None]
        cases[day] += len(target)
        bits = sorted({j for i in target for j in range(i-3, i) if labels[j] is None})
        missing[len(bits)] += 1
        if len(bits) > 3:
            raise ValueError("Unexpected number of relevant unknowns")
        options = set()
        for values in product((0, 1), repeat=len(bits)):
            x = list(labels)
            for j, value in zip(bits, values):
                x[j] = value
            changes = sum(a != b for a, b in pairwise(y for y in x if y is not None))
            last = sum(x[i-1] == labels[i] for i in target)
            vote = sum((sum(x[i-3:i]) >= 2) == labels[i] for i in target)
            options.add((changes, last - vote))
            if 3321 in lines:
                print("S01 row 3321, changes, net wins in REC",
                      x[lines.index(3321)], changes, last - vote)
        choices[day, rec] = options

    def margins(days):
        # Keep extreme equal-day contributions at each possible minimum cost.
        state = {0: (0, 0)}
        for (day, rec), options in choices.items():
            if day not in days:
                continue
            next_state = {}
            for prev, (low, high) in state.items():
                for changes, net in options:
                    cost = prev + changes
                    gain = Fraction(100 * net, cases[day] * len(days))
                    a, b = next_state.get(cost, (low + gain, high + gain))
                    next_state[cost] = min(a, low + gain), max(b, high + gain)
            state = next_state
        base = min(state)
        extra = min((c - base for c, (a, b) in state.items() if a < 0), default=None)
        print("days, known targets, minimum changes", len(days), sum(cases[d] for d in days), base,
              "gain in points at minimum %.6f %.6f" % state[base],
              "unrestricted %.6f %.6f" % (min(a for a, b in state.values()),
                                            max(b for a, b in state.values())),
              "extra changes to lose", extra)

    print("recordings by relevant unknowns", sorted(missing.items()))
    dates = sorted(day for day in cases if cases[day])
    margins(dates)
    margins([d for d in dates if d < "2015-04-01"])
    margins([d for d in dates if d >= "2015-04-01"])
    for skip in dates:
        print("omit", skip)
        margins([d for d in dates if d != skip])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s82r", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--bounds", action="store_true", help="Only run the missing-history sensitivity")
    args = parser.parse_args()
    linked, extended, wearers = join(args.s01, args.s82r)
    if args.bounds:
        history_bounds(linked[0])
        raise SystemExit(0)

    def short_chains(data):
        # Post hoc. Separate observations more than ten seconds apart.
        output = defaultdict(list)
        for (d, rec), rows in data.items():
            part, prev = 0, None
            for t, line, y in sorted(rows):
                if prev is not None and t - prev > 10:
                    part += 1
                output[d, rec+"#"+str(part)].append((t, line, y))
                prev = t
        return output

    print("S01 links")
    run(*linked, args.details, wearers)
    print("S82R exploratory expansion")
    run(*extended, args.details, wearers)
    for (d, rec), rows in extended[0].items():
        if d not in linked[1]:
            print("additional day", d, rec[:6], len(rows), bounds(rows))
    for label, (data, tags) in (("linked",linked), ("expanded", extended)):
        print("Exploratory 10 s break", label)
        run(short_chains(data), tags, False, wearers, True)
    print("Expanded without merged key")
    run({k:v for k,v in extended[0].items() if k[1] != "sw061b00"},
        extended[1], False, wearers, True)
