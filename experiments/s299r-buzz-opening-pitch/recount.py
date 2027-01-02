"""Independent column-based reconstruction and inverse-weighted recount of S299R."""

import bisect
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
from fractions import Fraction as Q
from itertools import groupby
from pathlib import Path

PIN = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
Row = namedtuple("Row", "tag start kind next_kind exposure length n depth v first pitch")
Link = namedtuple("Link", "left right gap")
COLUMNS = ("ind sfromtot label nextLabel ExposureType duration ClickN depth_last "
           "vspeed_mean pitch_first pitch_mean").split()


def import_rows(filename):
    payload = Path(filename).read_bytes()
    if hashlib.sha256(payload).hexdigest() != PIN:
        raise SystemExit("S299R SHA-256 mismatch")
    reader = csv.reader(payload.decode("utf8").splitlines())
    names = next(reader)
    indexes = [names.index(field) for field in COLUMNS]
    table = {}
    for key, values in enumerate(reader, 1):
        fields = [values[i].strip() for i in indexes]
        for j in (1, 5, 6, 7, 8, 9, 10):
            if fields[j] in ("NA", ""):
                fields[j] = None
            else:
                value = Decimal(fields[j])
                fields[j] = value if value.is_finite() else None
        r = Row(*fields)
        if not r.tag or r.start is None:
            raise SystemExit("Unplaceable train")
        table[key] = r
    return table


def failure(x, y, cutoff, strict):
    if x is None or y is None:
        return "barrier"
    if (x.exposure, y.exposure) != ("BP", "BP") or y.start >= cutoff:
        return "exposure"
    if min(x.length or 0, y.length or 0) <= 0:
        return "duration"
    if strict and max(x.start + x.length, y.start + y.length) >= cutoff:
        return "end"
    for train in (x, y):
        if train is y and train.kind == "BUZZ" and x.next_kind == "BUZZ":
            continue
        if train.kind != "RC" or (train.n or 0) < 5:
            return "labels_or_rate"
        if strict:
            if train.n > train.length * 5:
                return "labels_or_rate"
        elif train.n / train.length > 5:
            return "labels_or_rate"
    if None in (x.depth, x.v, x.pitch, y.v, y.pitch):
        return "motion"
    delay = y.start - (x.start + x.length)
    if delay > 60 or (strict and delay < 0):
        return "gap"
    if None in (x.first, y.first):
        return "opening"
    return y.kind


def candidates(table, mode, audit):
    strict = mode != "parent"
    keys = sorted(table, key=lambda k: (table[k].tag, table[k].start))
    chronology = defaultdict(list)
    limits = {}
    for (tag, time), equal in groupby(keys, key=lambda k: table[k][:2]):
        if mode == "heading" and tag[:-1] not in {"sw17_180", "sw17_182", "sw17_186",
                                                  "sw17_188", "sw17_191"}:
            continue
        ids = list(equal)
        audit["extra_rows"] += len(ids) - 1
        checked = ids if strict else [ids[0]]
        if any(table[i].exposure in {"HPS", "MPS", "CAS"} for i in checked):
            limits.setdefault(tag, time)
        if len({table[i] for i in checked}) > 1:
            chronology[tag].append(None)
            audit["conflicting_starts"] += 1
        else:
            chronology[tag].append(ids[0])
    if not strict:
        table = {k: Row(*(float(x) if isinstance(x, Decimal) else x for x in r))
                 for k, r in table.items()}
    found = {"BUZZ": [], "RC": []}
    for tag, chain in chronology.items():
        stop = limits.get(tag, math.inf)
        if not strict:
            stop = float(stop)
        audit["adjacent"] += len(chain) - 1
        for j in range(1, len(chain)):
            i, k = chain[j-1:j+1]
            left, right = table.get(i), table.get(k)
            code = failure(left, right, stop, strict)
            audit[code] += 1
            if strict and code == "gap" and left.start + left.length > right.start:
                audit["negative_" + right.kind] += 1
                if (left.start + left.length - right.start) * 10**9 < 1:
                    audit["sub_ns_" + right.kind] += 1
            if code in found:
                found[code].append(Link(i, k, right.start - (left.start + left.length)))
    return table, found["BUZZ"], found["RC"]


def search(table, trials, ordinary, mode):
    # Search by end depth first, then enforce all strict boundaries on original values.
    index = sorted((table[q.left].depth, q) for q in ordinary)
    depth = [row[0] for row in index]
    bound = 0.2 if mode == "parent" else Decimal("0.2")
    for p in trials:
        x = table[p.left]
        pool = []
        lo = bisect.bisect_left(depth, x.depth - 101)
        hi = bisect.bisect_right(depth, x.depth + 101)
        for z, q in index[lo:hi]:
            y = table[q.left]
            if x.tag != y.tag or abs(z - x.depth) >= 100 or abs(y.v - x.v) >= bound:
                continue
            if mode != "parent" and any(i in q[:2] for i in p[:2]):
                continue
            if mode in ("windows", "heading"):
                a, b = table[p.right].length, table[q.right].length
                if abs(q.gap - p.gap) > 10 or max(a, b) > 2 * min(a, b):
                    continue
            pool.append(q)
        yield p, pool


def change(table, link):
    a, b = table[link.left], table[link.right]

    def angle(value):
        return round(float(value) * (180 / math.pi) * 10**6)

    entry = angle(b.first) - angle(a.pitch)
    within = angle(b.pitch) - angle(b.first)
    before = angle(a.pitch) - angle(a.first)
    speed = round(float(b.v) * 10**6) - round(float(a.v) * 10**6)
    return (entry + within, entry, within, before, speed)


def weights(records, table):
    # Each day receives unit weight, divided equally over its tags and then cases.
    n = Counter(table[r.left].tag for r in records)
    tags_per_day = Counter(tag[:8] for tag in n)
    by_tag = {t: Q(1, count * tags_per_day[t[:8]]) for t, count in n.items()}
    return {r: by_tag[table[r.left].tag] for r in records}


def combine(columns, factors):
    return [sum(columns[key][j] * factors[key] for key in factors)
            for j in range(len(next(iter(columns.values()))))] if factors else []


def render(seq):
    return [round(float(Q(v, 10**6)), 6) for v in seq]


def infer(days):
    # Undo the replication of shared May dates directly in each day's weight.
    group = {d: "sw16_134" if "sw16_134" <= d <= "sw16_136" else d for d in days}
    size = Counter(group.values())
    groups = sorted(size)
    estimates = [sum(days[d][-1] for d in days if group[d] == g) / size[g] for g in groups]
    total = sum(estimates)
    count = 0
    for mask in range(1 << len(groups)):
        reversed_sum = sum(v for i, v in enumerate(estimates) if mask & (1 << i))
        if abs(total - 2 * reversed_sum) >= abs(total):
            count += 1
    omit = {g: render([(total - x) / (len(groups) - 1)])[0]
            for g, x in zip(groups, estimates) if len(groups) > 1}
    block = combine(days, {d: Q(1, size[group[d]] * len(groups)) for d in days})
    return dict(blocks=len(groups), block_mean=render(block), tail=[count, 1 << len(groups)], omit=omit)


def recount(source, mode):
    audit = Counter()
    table, trials, ordinary = candidates(source, mode, audit)
    owner = {p: table[p.left].tag for p in trials}
    freq = Counter(owner.values())
    raw = {p: change(table, p) for p in trials if freq[owner[p]] >= 5}
    audit["raw_n"] = len(raw)
    raw_days = {owner[p][:8] for p in raw}
    raw_mean = combine(raw, {k: w / len(raw_days) for k, w in weights(raw, table).items()})
    found = {p: pool for p, pool in search(table, trials, ordinary, mode) if pool}
    support = Counter(owner[p] for p in found)
    keep = {p: pool for p, pool in found.items() if support[owner[p]] >= 5}
    audit["unmatched"] = len(trials) - len(found)
    audit["below_floor"] = len(found) - len(keep)
    audit["tags"] = sum(v >= 5 for v in support.values())
    refs = Counter(q for qs in keep.values() for q in qs)
    ordinary_scores = {q: change(table, q) for q in refs}
    signatures = sorted((*p[:2], *q[:2]) for p, qs in keep.items() for q in qs)
    checksum = hashlib.sha256()
    for ids in signatures:
        checksum.update((",".join(map(str, ids)) + "\n").encode("ascii"))
    gain, totals, score_records = Counter(), {}, []
    for p, pool in keep.items():
        sums = [sum(col) for col in zip(*(ordinary_scores[q] for q in pool))]
        score_records.append((p.left, *raw[p], *sums))
        ref = [Q(v, len(pool)) for v in sums]
        diff = [a - b for a, b in zip(raw[p], ref)]
        sign = (diff[2] > 0) - (diff[2] < 0)
        gain[("negative", "tie", "positive")[1 + sign]] += 1
        totals[p] = list(raw[p]) + ref + diff + [2 * diff[2] - diff[0]]
    w = weights(totals, table)
    daily, report = {}, {}
    for day in sorted({owner[p][:8] for p in keep}):
        subset = {p: w[p] for p in keep if owner[p][:8] == day}
        daily[day] = combine(totals, subset)
        report[day] = [len(subset), len({owner[p] for p in subset}), *render(daily[day][-6:])]
    pooled = combine(totals, {p: w[p] / len(daily) for p in keep})
    scores = "".join(("%d," * 10 + "%d\n") % row for row in sorted(score_records))
    return dict(flow={k: n for k, n in audit.items() if n},
                scores_sha256=hashlib.sha256(scores.encode()).hexdigest(),
                raw=render(raw_mean), W_signs=dict(gain), daily=report,
                day_mean=render(pooled),
                control_use=[len(refs), len(signatures), max(refs.values(), default=0)],
                matches_sha256=checksum.hexdigest(), **infer(daily))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: recount.py Supplement_data.csv")
    rows = import_rows(sys.argv[1])
    results = {m: recount(rows, m) for m in ["heading", "windows", "clean", "parent"]}
    parent = results["parent"]
    count = sum(parent["W_signs"].values())
    if (count, len(parent["daily"]), f"{parent['day_mean'][-6]:.2f}") != (834, 12, "5.96"):
        raise SystemExit("Reference mismatch")
    print(json.dumps(results, sort_keys=True, indent=2))
