"""Reconstruct paired annotations and audit the order on each tag."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import io
from itertools import accumulate, combinations, product
import json
from pathlib import Path
from statistics import median
import subprocess


D = Decimal
MS = D(".001")
PAIRS = ("sw14_119a sw14_119b", "sw15_078a sw15_078c",
         "sw15_090a sw15_090b", "sw15_091a sw15_091b")
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
BLOB = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Row:
    number: int
    rec: str
    focal: str
    marks: tuple
    gaps: tuple
    ipi: tuple
    complete: bool

    @property
    def start(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]

    @property
    def voice(self):
        values = [x for x in self.ipi[1:] if x is not None]
        return median(values) if len(values) >= 3 else None


def decimal(value):
    try:
        value = D(value or "")
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != RETAG:
        raise ValueError("S19A input hash differs from the plan")
    rows = defaultdict(list)
    known = {tag[:2] + tag[5:]: tag for pair in PAIRS for tag in pair.split()}
    for i, record in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        tag = known.get(record["Tag"])
        start = decimal(record["TsTo"])
        if tag is None or start is None:
            continue
        count = decimal(record["nClicks"])
        valid_count = count is not None and count > 0 and count == int(count)
        limit = min(40, int(count) - 1) if valid_count else 40
        gaps = []
        for k in range(1, limit + 1):
            gap = decimal(record.get(f"ICI{k}"))
            if gap is None or gap <= 0:
                break
            gaps.append(gap)
        ipi = []
        for k in range(1, len(gaps) + 2):
            value = decimal(record.get(f"IPI{k}"))
            ipi.append(round(value * 120) if value is not None and 0 < value < 20 else None)
        focal = record["Focal"]
        complete = valid_count and 5 <= count <= 40 and len(gaps) == count - 1 and focal in {"0.0", "1.0"}
        marks = tuple(accumulate(gaps, initial=start))
        rows[tag].append(Row(i, record["REC"].strip(), focal, marks, tuple(gaps), tuple(ipi), complete))
    return {tag: sorted(table, key=lambda r: (r.start, r.number)) for tag, table in rows.items()}


def read_wear():
    spec = f"{BASE}:experiments/behaviour-labels/deployments.csv"
    if subprocess.check_output(["git", "rev-parse", spec], text=True).strip() != BLOB:
        raise ValueError("Attachment metadata Git blob differs from plan")
    data = subprocess.check_output(["git", "cat-file", "blob", BLOB]).decode("utf-8-sig")
    return {r["tag"]: (D(r["on_whale_s"]), D(r["off_whale_s"]))
            for r in csv.DictReader(io.StringIO(data)) if r["on_whale_s"] and r["off_whale_s"]}


def attached(tag, low, high, wear):
    on, off = wear[tag]
    if low < on + 30 or high >= off - 30:
        return False
    skip = {"sw15_078c": 16346, "sw15_091a": 6432}.get(tag)
    if skip is not None and low <= skip <= high:
        return False
    return tag != "sw14_119b" or high < D("1019.2") or low > D("1023.2")


def gap_match(left, right):
    return all(abs(a - b) <= 2 * MS for a, b in zip(left, right))


def collisions(rows):
    marks = sorted((t, r.number, i, r.ipi[i]) for r in rows for i, t in enumerate(r.marks))
    times = [mark[0] for mark in marks]
    conflicts = set()
    for i, (time, number, _, _) in enumerate(marks):
        stop = bisect_right(times, time + 2 * MS)
        for _, other, _, _ in marks[i+1:stop]:
            if other != number:
                conflicts.update((number, other))
    return marks, times, conflicts


def close_rows(rows):
    for first, second in combinations(rows, 2):
        if second.start - first.start <= D(".50") and first.rec and first.rec == second.rec and first.focal != second.focal:
            yield (first, second) if first.focal == "1.0" else (second, first)


def calibrate(proposals, valid, keep):
    groups = defaultdict(list)
    for left, right, offset in proposals:
        if keep(left, right):
            groups[round(offset)].append((left, right, offset))
    order = sorted(groups.values(), key=len, reverse=True)
    if not order or len(order[0]) < 5 or (len(order) > 1 and len(order[0]) == len(order[1])):
        return []
    counts_a = Counter(a.number for a, _, _ in order[0])
    counts_b = Counter(b.number for _, b, _ in order[0])
    return [(a, b, offset) for a, b, offset in order[0]
            if counts_a[a.number] == counts_b[b.number] == 1
            and a.number in valid[0] and b.number in valid[1]]


def bracket(row, anchors, tags, wear):
    time = row.marks[1]
    before = [(a, b, offset) for a, b, offset in anchors if 1 < time-a.end <= 180]
    after = [(a, b, offset) for a, b, offset in anchors if 1 < a.start-time <= 180]
    if not before or not after:
        return None
    before.sort(key=lambda link: link[0].end, reverse=True)
    after.sort(key=lambda link: link[0].start)
    x, y = before[0], after[0]
    if (len(before) > 1 and x[0].end == before[1][0].end
            or len(after) > 1 and y[0].start == after[1][0].start
            or abs(x[2]-y[2]) > D(".15")):
        return None
    offset = (x[2]+y[2])/2
    edges = tuple((min(a.start, b.start), max(a.end, b.end)) for a, b in zip(x[:2], y[:2]))
    if not all(attached(tag, *edge, wear) for tag, edge in zip(tags, edges)):
        return None
    return offset, edges


def eligible(row, bounds, time):
    low, high = bounds
    return low <= min(row.start, time) and max(row.end, time) <= high


def source_diagnostic(q, datasets, tails, valid, marks, counts):
    # q orders the calls by emitter. Column zero is tag A and column one is tag B.
    counts["quartets"] += 1
    counts["near"] += all(abs(u.start - v.start) <= D(".15") for u, v in zip(*q))
    counts["opposite_parities"] += any(u.number % 2 != v.number % 2 for u, v in zip(*q))
    for data, u, v in zip(marks, *q):
        _, _, collision = data
        if u.number in collision or v.number in collision:
            counts["collision"] += 1
            return {"status": "collision"}
        short, long = sorted((u.gaps, v.gaps), key=len)
        if any(gap_match(short, long[k:k+len(short)]) for k in range(len(long)-len(short)+1)):
            counts["echo_copy"] += 1
            return {"status": "echo_copy"}
    references = []
    for rows, seen, attached_rows, data, own, other in zip(datasets, tails, valid, marks, *q):
        before = min(own.start, other.start)
        reference = [r.voice for r in rows if r.number in attached_rows and r.number not in seen
                     and r.number not in data[2] and r.focal == "1.0"
                     and before-3600 <= r.start and r.end < before and r.voice is not None]
        if len(reference) < 5:
            counts["missing_reference"] += 1
            return {"status": "missing_reference"}
        references.append(median(reference))
    if abs(references[0]-references[1]) < 12:
        counts["close_signatures"] += 1
        return {"status": "close_signatures"}
    for i, views in enumerate(q):
        for row in views:
            value = row.voice
            if value is None or abs(value-references[i]) > 12 or abs(value-references[i])+2 > abs(value-references[1-i]):
                counts["voice_disagreement"] += 1
                return {"status": "voice_disagreement"}
    counts["source_qualified"] += 1
    counts["qualified_near"] += all(abs(u.start - v.start) <= D(".15") for u, v in zip(*q))
    margins = []
    rival_lists = defaultdict(list)
    for j, (a, b) in enumerate(zip(*q)):
        own, remote = (a, b) if j == 0 else (b, a)
        sender = q[1-j][1-j]
        margin = remote.start-own.start
        margins.append(margin)
        data, times, _ = marks[j]
        lower = bisect_left(times, remote.start-D(".15"))
        upper = bisect_left(times, remote.start)
        prediction = remote.marks[1]-sender.gaps[0]
        earlier = [(t-own.start, n, ipi) for t, n, _, ipi in data[lower:upper]
                   if all(abs(t-mark) > 2*MS for mark in remote.marks[1:])]
        rival_lists["incl"].append([x for x, _, _ in earlier])
        rival_lists["broad"].append([x for x, n, _ in earlier if n != own.number])
        rival_lists["tail"].append([x for x, n, _ in earlier if n != own.number and abs(x+own.start-prediction) <= 2*MS])
        counts["broad_ipi_agreement"] += sum(ipi is not None and abs(ipi-references[1-j]) <= 12
                                            for _, n, ipi in earlier if n != own.number)
    counts["raw_double"] += min(margins) > 0
    for budget in (5, 20, 50):
        limit = budget*MS
        if min(margins) <= limit:
            continue
        counts[f"double_{budget}"] += 1
        for rival, by_tag in rival_lists.items():
            counts[f"{rival}_survivor_{budget}"] += not any(x <= limit for xs in by_tag for x in xs)
        if not any(x <= limit for xs in rival_lists["broad"] for x in xs):
            for lead in (5, 20, 50):
                counts[f"unlisted_survivor_{budget}_{lead}"] += min(margins)-limit > lead*MS
    return {"status": "source_qualified", "margins_ms": [str(x/MS) for x in margins],
            "lead_needed_at_20_ms": [str(max(0, x/MS-20)) for x in margins],
            "rival_margins_ms": {kind: [[str(x/MS) for x in xs] for xs in views]
                                 for kind, views in rival_lists.items()}}


def run_pair(pair, calls, wear):
    tags = pair.split()
    datasets = [calls[tag] for tag in tags]
    marks = [collisions(rows) for rows in datasets]
    complete = [[r for r in rows if r.complete] for rows in datasets]
    valid = [{r.number for r in rows if attached(tag, r.start, r.end, wear)}
             for tag, rows in zip(tags, complete)]
    full, tail_left, tail_right = [], defaultdict(list), defaultdict(list)
    for a, b in product(*complete):
        if len(a.gaps) != len(b.gaps) or not gap_match(a.gaps[1:], b.gaps[1:]):
            continue
        tail_left[a.number].append(b)
        tail_right[b.number].append(a)
        if abs(a.gaps[0]-b.gaps[0]) <= 2 * MS:
            full.append((a, b, b.start-a.start))
    counts = {mode: Counter() for mode in ("joint", "parity", "parity_agnostic")}
    rosters = {mode: {} for mode in counts}
    decoys = Counter()

    def insert(q, mode):
        ids = tuple(r.number for view in q for r in view)
        if ids in rosters[mode]:
            return
        rosters[mode][ids] = source_diagnostic(q, complete, (tail_left, tail_right), valid,
                                               marks, counts[mode])

    right_close = [(b, a) for a, b in close_rows(complete[1])
                   if {a.number, b.number} <= valid[1]]
    for a, b in close_rows(complete[0]):
        if not {a.number, b.number} <= valid[0]:
            continue
        for remotely_a, remotely_b in right_close:
            if remotely_a not in tail_left[a.number] or remotely_b not in tail_left[b.number]:
                continue
            q = ((a, remotely_a), (b, remotely_b))
            counts["joint"]["nominations"] += 1
            counts["joint"]["nominated_mixed_parity"] += len({r.number % 2 for view in q for r in view}) > 1
            blocked = {r.number for view in q for r in view}
            anchors = calibrate(full, valid, lambda x, y: x.number not in blocked and y.number not in blocked)
            projections = [bracket(x, anchors, tags, wear) for x, _ in q]
            if any(bound is None for bound in projections):
                continue
            counts["joint"]["bracketed"] += 1
            for shift in (0, -30, 30):
                passes = True
                for (x, y), (offset, edges) in zip(q, projections):
                    ox = offset + shift
                    tx, ty = y.marks[1]-ox, x.marks[1]+ox
                    candidates = [r for r in tail_left[x.number]
                                  if eligible(r, edges[1], ty) and abs(r.marks[1]-ty) <= D(".25")]
                    reverse = [r for r in tail_right[y.number]
                               if eligible(r, edges[0], tx) and abs(r.marks[1]-tx) <= D(".25")]
                    passes &= candidates == [y] and reverse == [x]
                if passes and shift == 0:
                    insert(q, "joint")
                if passes and shift:
                    decoys[f"joint_{shift}"] += 1

    for parity in (0, 1):
        anchors = calibrate(full, valid, lambda a, b: a.number % 2 == b.number % 2 == parity)
        anchor_ids = {r.number for link in anchors for r in link[:2]}
        for mode in ("parity", "parity_agnostic"):
            def permitted(row):
                return row.number not in anchor_ids and (mode == "parity_agnostic" or row.number % 2 != parity)
            for shift in (0, -30, 30):
                links = []
                for a in complete[0]:
                    if a.number not in valid[0] or not permitted(a):
                        continue
                    projection = bracket(a, anchors, tags, wear)
                    if projection is None:
                        continue
                    offset, edges = projection
                    projected = a.marks[1]+offset+shift
                    links.extend((a, b) for b in tail_left[a.number] if permitted(b)
                                 and eligible(b, edges[1], projected) and abs(b.marks[1]-projected) <= D(".25"))
                multiplicity = Counter(r.number for link in links for r in link)
                unique = [(a, b) for a, b in links if multiplicity[a.number] == multiplicity[b.number] == 1]
                if shift:
                    decoys[f"{mode}_{shift}"] += len(unique)
                    continue
                counts[mode]["anchor_links"] += len(anchors)
                counts[mode]["matched_links"] += len(unique)
                directed_a = [(a, b) for a, b in unique if (a.focal, b.focal) == ("1.0", "0.0")]
                directed_b = [(a, b) for a, b in unique if (a.focal, b.focal) == ("0.0", "1.0")]
                for first, second in product(directed_a, directed_b):
                    if all(x.rec and x.rec == y.rec and abs(x.start-y.start) <= D(".50")
                           for x, y in zip(first, second)):
                        insert((first, second), mode)

    for mode, roster in rosters.items():
        counts[mode]["unique_calls"] = len({tuple(ids[i:i+2]) for ids in roster for i in (0, 2)})
    counts["joint"]["excluded_by_original_parity"] = sum(len({i % 2 for i in ids}) > 1 for ids in rosters["joint"])
    result = {"input_rows": [len(x) for x in datasets], "complete_rows": [len(x) for x in complete],
              "full_proposals": len(full), "tail_proposals": sum(map(len, tail_left.values())),
              "funnels": counts, "decoys": decoys}
    detail = {mode: [{"ids": ids, **decision} for ids, decision in rows.items()] for mode, rows in rosters.items()}
    return result, detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--private-details", type=Path)
    args = parser.parse_args()
    calls = load(args.retag)
    wear = read_wear()
    summaries, details = {}, {}
    for pair in PAIRS:
        summaries[pair], details[pair] = run_pair(pair, calls, wear)
    print(json.dumps(summaries, indent=2))
    if args.private_details:
        args.private_details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
