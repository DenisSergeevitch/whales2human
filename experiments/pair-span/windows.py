"""Conditional #501 whole-pair containment. All internal times are 100 ns ticks."""
import csv
import hashlib
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path

SEC = 10_000_000
HOUR = 3600*SEC
DIGEST = "ed58090f5b21d69d9cbe2859757e1181c4914a2fbc7fb9f85a4b7c0ee82cffa4"
FLAGS = {"106a": 30655, "061b": 26830, "085a": 34260}


def parent(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Use the exact pairs.py pinned in README.md")
    spec = importlib.util.spec_from_file_location("pairs998", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write(out, name, data):
    with (out/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


@dataclass(frozen=True)
class Pair:
    key: tuple
    tag: str
    cost: int
    frozen: bool
    local: bool
    contrast: int
    start: int
    stop: int
    witness: int | None
    flag: bool
    limit: int | None


def panel(src, root):
    blocks, valid, _ = src.sources(root)
    edges, chosen = src.graph(root)
    assert len(edges) == 129 and len(chosen) == 15 and src.SEC == SEC
    result = []
    for edge in edges:
        left, right, proof = [], [], []
        for i in edge.key:
            x = valid[i]
            t = x.start+sum(x.gaps[:edge.click-1])
            row_end = max(x.end, t+2*SEC)
            block = blocks[x.rec]
            marks = [y.end for y in block if y.start >= x.start and y.end >= t+2*SEC]
            opposite = sorted((y.start, y.row, y.end) for y in block
                              if y.wearer != x.wearer and t < y.start <= t+2*SEC)
            assert (opposite[0][0]-t if opposite else 2*SEC) == (edge.a if i == edge.alarm else edge.b)
            left.append(x.start)
            right.append(row_end)
            if marks:
                proof.append(max(row_end, min(marks), opposite[0][-1] if opposite else 0))
        limit = (FLAGS[edge.tag]-30)*SEC if edge.tag in FLAGS else None
        result.append(Pair(edge.key, edge.tag, edge.cost, edge in chosen, edge.same_rec,
                           edge.wait, min(left), max(right), max(proof) if len(proof) == 2 else None,
                           limit is not None and max(right) >= limit, limit))
    assert sum(e.flag for e in result) == 10
    return sorted(result, key=lambda e: (e.key[0], e.cost, e.key[1]))


def duration(x):
    return None if x is None else round(x/SEC, 7)


def timelines(pairs):
    rows = []
    for e in pairs:
        rows.append(dict(tag=e.tag, alarm=e.key[0], peer=e.key[1], frozen=int(e.frozen),
                         same_rec=int(e.local), unequal=int(e.contrast != 0), flagged=int(e.flag),
                         span_s=duration(e.stop-e.start),
                         proof_s=duration(None if e.witness is None else e.witness-e.start)))
    return rows


def selected(pairs, local, trim, proof):
    # Fixed pre-screen. Retain the original full-file exclusions on every subset.
    out = []
    for e in pairs:
        if (local and not e.local) or (trim and e.flag):
            continue
        right = e.witness if proof else e.stop
        if right is None or (trim and proof and e.limit is not None and right >= e.limit):
            continue
        out.append((e, right))
    return out


@cache
def best(keys):
    """Maximum disjoint pairs. A node may appear in either role, never twice."""
    if not keys:
        return ()
    v = min(Counter(i for edge in keys for i in edge).items(), key=lambda x: (x[1], x[0]))[0]
    other = tuple(k for k in keys if v not in k)
    choices = [best(other)]
    for a, b in keys:
        if v in (a, b):
            choices.append(((a, b),)+best(tuple(k for k in other if a not in k and b not in k)))
    return min(choices, key=lambda z: (-len(z), z))


@cache
def scores(edges):
    locked = [e for e in edges if e.frozen]
    greedy, used = [], set()
    for e in edges:
        if used.isdisjoint(e.key):
            used.update(e.key)
            greedy.append(e)
    maxpairs = best(tuple(sorted(e.key for e in edges)))
    assert len(maxpairs) >= max(len(locked), len(greedy))
    return (len(locked), len(greedy), len(maxpairs),
            sum(e.contrast != 0 for e in locked), sum(e.contrast != 0 for e in greedy))


def distribution(intervals, width, overhead):
    # Piece boundaries at phi + m*width. Floor changes only at these residues.
    changes = {0, width}
    for edge, right in intervals:
        changes.update(((edge.start-overhead) % width, right % width))
    cut = sorted(changes)
    days = sorted({e.tag for e, _ in intervals})
    hist = {d: Counter() for d in days}
    joint = Counter()
    for lo, hi in zip(cut, cut[1:]):
        # Doubled midpoint avoids boundary ambiguity and rounding.
        phase = lo+hi
        kept = defaultdict(list)
        for e, right in intervals:
            if (2*(e.start-overhead)-phase)//(2*width) == (2*right-phase)//(2*width):
                kept[e.tag].append(e)
        entry = tuple(scores(tuple(kept[d])) for d in days)
        for d, case in zip(days, entry):
            hist[d][case] += hi-lo
        joint[entry] += hi-lo
    assert sum(joint.values()) == width
    return hist, joint


def expected(hist, field):
    return sum(F(sum(key[field]*w for key, w in day.items()), sum(day.values()))
               for day in hist.values())


def joint_floor(hist, joint, field):
    def passes(z):
        return sum(z) >= 10 and sum(n > 0 for n in z) >= 3
    simultaneous = F(sum(w for entry, w in joint.items() if passes([a[field] for a in entry])),
                     sum(joint.values()))
    by_counts = Counter({(0, 0): 1})
    for day in hist.values():
        nxt = Counter()
        for key, w in day.items():
            for (n, d), ways in by_counts.items():
                nxt[n+key[field], d+int(key[field] > 0)] += w*ways
        by_counts = nxt
    independent = F(sum(w for (n, d), w in by_counts.items() if n >= 10 and d >= 3), sum(by_counts.values()))
    return simultaneous, independent


def real(x):
    return round(float(x), 9)


def integrate(intervals, cfg, totals, by_date, exact):
    tags = sorted({e.tag for e, _ in intervals})
    for h, setup in product((1, 2, 4), (0, 15)):
        width, overhead = h*HOUR, 60*setup*SEC
        hist, joint = distribution(intervals, width, overhead)
        all_locked = sum(e.frozen for e, _ in intervals)
        frozen = sum(F(max(0, width-overhead-(right-e.start)), width)
                     for e, right in intervals if e.frozen)
        assert frozen == expected(hist, 0)
        base = dict(**cfg, hours=h, setup_min=setup)
        for j, name in enumerate(("frozen", "rematch", "max_count")):
            common, independent = joint_floor(hist, joint, j)
            before = sum(scores(tuple(e for e, _ in intervals if e.tag == d))[j] for d in tags)
            exp = expected(hist, j)
            if j != 1:
                assert exp <= before
            unequal = expected(hist, j+3) if j < 2 else None
            point = F(all_locked*(width-overhead), width) if j == 0 else None
            ident = dict(**base, rule=name)
            totals.append(dict(**ident, whole=before, point=real(point) if point is not None else "",
                               mean=real(exp), unequal=real(unequal) if unequal is not None else "",
                               p_count_common=real(common), p_count_indep=real(independent)))
            exact.append(dict(**ident, mean=str(exp), unequal=str(unequal) if j < 2 else "",
                              p_count_common=str(common), p_count_indep=str(independent)))
            for d, freq in hist.items():
                n = expected({d: freq}, j)
                by_date.append(dict(**ident, tag=d, mean=real(n), minimum=min(k[j] for k in freq),
                                    maximum=max(k[j] for k in freq),
                                    p_any=real(F(sum(w for k, w in freq.items() if k[j]), width)),
                                    unequal=real(expected({d: freq}, j+3)) if j < 2 else ""))


def capacity(intervals, length, single):
    result = {}
    for d in sorted({e.tag for e, _ in intervals}):
        day = [(e, end) for e, end in intervals if e.tag == d and end-e.start <= length]
        # Slide a single window to the earliest used series, or let
        # different pairs use their own windows on the same tag.
        starts = sorted({e.start for e, _ in day}) if single else [None]
        options = [()]+[best(tuple(sorted(e.key for e, end in day
                                         if t is None or (t <= e.start and end <= t+length))))
                         for t in starts]
        result[d] = min(options, key=lambda x: (-len(x), x))
    return result


def frontier(intervals, single):
    # With closed endpoints the optimal span is realized by a left
    # and right endpoint on the same tag. No continuous search needed.
    candidates = sorted({right-e.start for e, end in intervals for z, right in intervals
                         if e.tag == z.tag and (single or e == z) and right > e.start})
    low, high = -1, len(candidates)
    while high-low > 1:
        mid = (low+high)//2
        rows = capacity(intervals, candidates[mid], single).values()
        if sum(map(len, rows)) >= 10 and sum(bool(r) for r in rows) >= 3:
            high = mid
        else:
            low = mid
    if high == len(candidates):
        return None, capacity(intervals, max(candidates, default=0), single)
    return candidates[high], capacity(intervals, candidates[high], single)


def main(src, root, out):
    out.mkdir(exist_ok=True, parents=True)
    pairs = panel(src, root)
    write(out, "spans.csv", timelines(pairs))
    summary, by_date, exact, floors = [], [], [], []
    for local, trim, proof in product((False, True), repeat=3):
        intervals = selected(pairs, local, trim, proof)
        cfg = dict(local=int(local), trim=int(trim), proof=int(proof))
        integrate(intervals, cfg, summary, by_date, exact)
        for single in (False, True):
            threshold, witness = frontier(intervals, single)
            count = sum(map(len, witness.values()))
            assert count == sum(len(set(v for k in keys for v in k))//2 for keys in witness.values())
            if threshold is not None:
                previous = capacity(intervals, threshold-1, single)
                assert sum(map(len, previous.values())) < 10 or sum(bool(r) for r in previous.values()) < 3
            floors.append(dict(**cfg, window="one_per_tag" if single else "one_per_pair",
                               min_seconds="NA" if threshold is None else duration(threshold),
                               pairs=count, tags=sum(bool(z) for z in witness.values()),
                               witness=json.dumps(witness, separators=(",", ":"))))
        best.cache_clear()
        scores.cache_clear()
    write(out, "retention.csv", summary)
    write(out, "tags.csv", by_date)
    write(out, "fractions.csv", exact)
    write(out, "floors.csv", floors)


if __name__ == "__main__":
    main(parent(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
