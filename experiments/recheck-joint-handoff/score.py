"""Exact sensitivity of fixed annotated coda pairs to one handoff per bout."""
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import median


SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MARCH = "2015-03-02"
DAYS = set("""
2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13
""".split())
MONTH = {"מרץ": "03", "אפר": "04", "מאי": "05"}


@dataclass(frozen=True)
class Call:
    line: int
    start: Fraction
    end: Fraction
    kind: tuple
    pulse: Fraction | None


@dataclass
class Edge:
    start_line: int
    end_line: int
    observed: int
    expected: Fraction
    pairs: int
    screen: str

    @property
    def excess(self):
        return self.observed - self.expected


def number(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def iso(text):
    day, month, year = text.split("-")
    return f"{year}-{MONTH.get(month, month).zfill(2)}-{day.zfill(2)}"


def roles_agree(row):
    focal, role = number(row["Focal"]), number(row["Whale"])
    return (role is not None and role.denominator == 1 and
            ((role == 1 and focal == 1) or (role > 1 and focal == 0)))


def call(line, row):
    n, start = number(row["nClicks"]), number(row["TsTo"])
    if start is None or n is None or n.denominator != 1 or not 3 <= n <= 41:
        return None
    gaps = [number(row.get(f"ICI{i}", "")) for i in range(1, int(n))]
    if any(gap is None or gap <= 0 for gap in gaps):
        return None
    low, high = min(gaps), max(gaps)
    if n > 10:
        kind = (11,)
    elif 2 * high < 3 * low:
        kind = (n, "R")
    else:
        kind = (n, *(gap * gap > low * high for gap in gaps))
    pulses = [number(row.get(f"IPI{i}", "")) for i in range(1, int(n) + 1)]
    pulses = [pulse for pulse in pulses if pulse is not None and pulse > 0]
    stable = len(pulses) >= 3 and max(pulses) - min(pulses) <= Fraction("0.10")
    return Call(line, start, start + sum(gaps), kind, median(pulses) if stable else None)


def read_bouts(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Incorrect S19A input version")
    sources, flow = defaultdict(lambda: defaultdict(list)), Counter()
    for line, row in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        flow["input rows"] += 1
        day = iso(row["Date"])
        if day not in DAYS:
            flow["outside dates"] += 1
        elif not row["Tag"].strip():
            flow["missing tag"] += 1
        else:
            sources[day][row["Tag"]].append((line, row))
    bouts = {}
    view_info = {}
    for day, views in sorted(sources.items()):
        good = {tag: rows for tag, rows in views.items()
                if all(roles_agree(row) for _, row in rows)}
        flow["inconsistent-tag rows"] += sum(len(rows) for tag, rows in views.items() if tag not in good)
        if not good:
            flow["no consistent tag dates"] += 1
            continue
        tag = min(good, key=lambda key: (-len(good[key]), key))
        rows = good[tag]
        flow["other consistent tag rows"] += sum(len(v) for key, v in good.items() if key != tag)
        flow["selected rows"] += len(rows)
        times = [number(row["TsTo"]) for _, row in rows]
        finite_times = [time for time in times if time is not None]
        span = max(finite_times) - min(finite_times) if finite_times else None
        view_info[day] = (tag, len(rows), format_number(span))
        groups = defaultdict(list)
        for line, row in rows:
            if row["Bout"].strip():
                groups[row["Bout"]].append((line, row))
            else:
                flow["missing bout rows"] += 1
        for bout, members in sorted(groups.items()):
            flow["listed bouts"] += 1
            marks = [call(line, row) for line, row in members]
            if any(mark is None for mark in marks):
                flow["unusable mark bouts"] += 1
                continue
            if len({mark.start for mark in marks}) != len(marks):
                flow["tied onset bouts"] += 1
                continue
            streams = defaultdict(list)
            for mark, (_, row) in zip(marks, members):
                streams[number(row["Whale"])].append(mark)
            if len(streams) != 2 or 1 not in streams:
                flow["not wearer plus one label bouts"] += 1
                continue
            if min(map(len, streams.values())) < 4:
                flow["short stream bouts"] += 1
                continue
            other = next(role for role in streams if role != 1)
            bouts[day, tag, bout] = [sorted(streams[role], key=lambda mark: mark.start)
                                     for role in (1, other)]
            flow["retained bouts"] += 1
    return bouts, flow, view_info


def pulse_screen(wearer, other):
    all_calls = wearer + other
    isolated = {}
    for mark in other:
        contact = any(mark.line != peer.line and mark.start <= peer.end and peer.start <= mark.end
                      for peer in all_calls)
        isolated[mark.line] = None if contact else mark.pulse
    return isolated


def paired_edges(bouts):
    edges = {}
    flow = Counter()
    for key, (wearer, other) in bouts.items():
        isolated = pulse_screen(wearer, other)
        flow["qualified companion calls"] += sum(value is not None for value in isolated.values())
        flow["unqualified companion calls"] += sum(value is None for value in isolated.values())
        ring = list(zip(other, other[1:] + other[:1]))
        rotated_change = Fraction(sum(a.kind != b.kind for a, b in ring), len(ring))
        edges[key] = []
        for left, right in zip(other, other[1:]):
            wearer_changes = []
            for a, b in zip(wearer, wearer[1:]):
                overlap = min(b.start, right.start) - max(a.start, left.start)
                if 2 * overlap > min(b.start - a.start, right.start - left.start):
                    wearer_changes.append(a.kind != b.kind)
            p, q = isolated[left.line], isolated[right.line]
            screen = "abstain" if p is None or q is None else (
                "flagged" if abs(q - p) >= Fraction("0.20") else "below")
            flow[f"all companion steps {screen}"] += 1
            if wearer_changes:
                changes = sum(wearer_changes)
                edges[key].append(Edge(left.line, right.line,
                                       changes * (left.kind != right.kind),
                                       changes * rotated_change,
                                       len(wearer_changes), screen))
                flow[f"paired companion steps {screen}"] += 1
    return {key: values for key, values in edges.items() if values}, flow


def count_dates(edges):
    counts = defaultdict(lambda: [0, Fraction(), 0])
    for (day, _, _), values in edges.items():
        for edge in values:
            counts[day][0] += edge.observed
            counts[day][1] += edge.expected
            counts[day][2] += edge.pairs
    return counts


def budget(edges, counts, screen, excess):
    def contribution(day, edge):
        return edge.excess / counts[day][2] / len(counts)

    pools = {key: [edge for edge in values if not screen or edge.screen == "flagged"]
             for key, values in edges.items()}
    candidates = []
    for key, pool in pools.items():
        if pool:
            best = max(pool, key=lambda edge: contribution(key[0], edge))
            value = contribution(key[0], best)
            if value > 0:
                candidates.append((value, key, best))
    candidates.sort(key=lambda item: (-item[0], item[1]))
    removed = Fraction()
    witness = []
    for value, key, edge in candidates:
        if removed >= excess:
            break
        removed += value
        witness.append((key, edge))
    feasible = removed >= excess
    result = {
        "eligible_bouts": sum(bool(pool) for pool in pools.values()),
        "eligible_steps": sum(map(len, pools.values())),
        "budget": len(witness) if feasible else None,
        "remaining": str(excess - removed),
        "removed_pairs": sum(edge.pairs for _, edge in witness),
    }
    if feasible and witness:
        rng = random.Random(1752)
        options = [[contribution(key[0], e) for e in pools[key] if e.pairs == chosen.pairs]
                   for key, chosen in witness]
        result["matched_singletons"] = sum(len(values) == 1 for values in options)
        result["matched_erase"] = sum(
            sum(rng.choice(values) for values in options) >= excess for _ in range(2000))
    details = [{"date": key[0], "tag": key[1], "bout": key[2],
                "lines": [edge.start_line, edge.end_line], "pairs": edge.pairs,
                "contribution": str(contribution(key[0], edge))}
               for key, edge in witness]
    return result, details


def analyze(edges, selected):
    sub = {key: values for key, values in edges.items() if key[0] in selected}
    counts = count_dates(sub)
    if not counts:
        return {"dates": 0}, {}
    excess = sum((o - e) / n for o, e, n in counts.values()) / len(counts)
    result = {"dates": len(counts), "bouts": len(sub),
              "pairs": sum(n for _, _, n in counts.values()),
              "observed": sum(o for o, _, _ in counts.values()),
              "expected": str(sum(e for _, e, _ in counts.values())),
              "date_excess": str(excess)}
    details = {}
    for label, screen in (("all", False), ("pulse", True)):
        result[label], details[label] = budget(sub, counts, screen, excess)
    return result, details


def format_number(x):
    return None if x is None else f"{float(x):.6f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--witness-out", type=Path)
    args = parser.parse_args()
    bouts, flow, view_info = read_bouts(args.s19a)
    edges, pulse_flow = paired_edges(bouts)
    counts = count_dates(edges)
    groups = {"without_march_2": DAYS - {MARCH}, "march_2": {MARCH}, "pooled": DAYS}
    groups.update({f"omit_{day}": DAYS - {MARCH, day} for day in sorted(counts) if day != MARCH})
    results, detail = {}, {}
    for label, dates in groups.items():
        results[label], detail[label] = analyze(edges, dates)
    output = {
        "flow": dict(flow), "pulse": dict(pulse_flow), "views": view_info,
        "dates": {day: [o, str(e), n] for day, (o, e, n) in sorted(counts.items())},
        "groups": results,
    }
    counts_primary = results["without_march_2"]["dates"]
    output["primary_coverage"] = counts_primary >= 2
    print(json.dumps(output, indent=2, sort_keys=True))
    if args.witness_out:
        args.witness_out.write_text(json.dumps(detail, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
