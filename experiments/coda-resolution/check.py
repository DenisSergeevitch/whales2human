"""A finite power calculation for two annotation lists. Python 3.11+, stdlib."""
import bisect
import collections
import functools
import gzip
import hashlib
import math
import struct
import sys

SHA = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
US = 1_000_000
OFFSET = 4230
WIDTH = 1_500_000


def read(path):
    """Primitive XDR field offsets from T-2648 intervals.py and pings.py."""
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected S2648R experiment_clean.RData v1")
    with gzip.open(path) as f:
        ship = f.read(6_600_000)
        base = 527381899
        f.seek(base)
        marks = f.read(534988661 - base + 1024)

    def numbers(block, start, n, kind="d"):
        assert struct.unpack_from(">I", block, start - 4)[0] == n
        return struct.unpack_from(f">{n}{kind}", block, start)

    def strings(block, offset, n):
        out = []
        for _ in range(n):
            flag, size = struct.unpack_from(">Ii", block, offset)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos = offset + 8
            offset = pos + max(0, size)
            out.append(block[pos:offset])
        return out, offset

    n = 53567
    fields, _ = strings(marks, 534988661 - base + 8, 17)
    assert fields[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    levels = marks.index(struct.pack(">II", 16, 44), 16 + n*4, 527596981 - base)
    names = strings(marks, levels + 8, 44)[0][28:30]
    assert names == [b"sw19_241a", b"sw19_241b"]
    ids = numbers(marks, 527381907 - base + 8, n, "i")
    t, utc, duration = [numbers(marks, k - base + 8, n)
                        for k in (527596981, 528025525, 528454145)]
    codes, _ = strings(marks, 528882689 - base + 8, n)
    codas, sonar = [[], []], [[], []]
    for tag, start, when, width, code in zip(ids, t, utc, duration, codes):
        if tag not in (29, 30):
            continue
        side = tag - 29
        shift = side * OFFSET
        if code == b"CODA":
            assert all(map(math.isfinite, (start, when, width))) and width > 0
            codas[side].append((round(start*US) + shift*US, round((start+width)*US) + shift*US, when))
        elif code == b"SON":
            sonar[side].append(start + shift)
    assert list(map(len, codas)) == [37, 17]
    a, b = map(sorted, codas)
    assert all((abs(x[0]-y[0]) <= WIDTH) == (abs(x[2]-y[2]) <= 1.5) for x in a for y in b)

    size = 18180
    stride = 8 + size * 8
    assert ship[2666795:2666801] == b"RLdata"
    times = numbers(ship, 2666809 + stride + 8, size)
    wav, end = strings(ship, 2957781 + stride*3 + 8, size)
    signal, _ = strings(ship, end + 8, size)
    distance = numbers(ship, 4636757 + stride*7 + 8, size)
    tables = [sorted((times[i], signal[i], distance[i]*1000)
                     for i, w in enumerate(wav) if w.startswith(name)) for name in names]
    keys = [[(t, s) for t, s, _ in tab] for tab in tables]
    assert keys[0] == keys[1] and len(set(keys[0])) == len(keys[0]) == 363
    return [[v[:2] for v in side] for side in (a, b)], sonar, tables


def twice_median(values):
    ordered = sorted(values)
    return ordered[len(ordered)//2] + ordered[(len(ordered)-1)//2]


def errors(sonar, tables):
    """Keep consecutive, within-session blocks of differential errors."""
    arrivals = []
    for times, records in zip(sonar, tables):
        possible = [[i for i, s in enumerate(times)
                     if abs(s - ((t - 1567067566.040627) + r/1500)) <= 7]
                    for t, _, r in records]
        degree = collections.Counter(i for q in possible for i in q)
        arrivals.append({j: (times[q[0]], records[j][2]) for j, q in enumerate(possible)
                         if len(q) == 1 and degree[q[0]] == 1})
    a, b = arrivals
    blocks = []
    for session, n in enumerate([101, 86, 80]):
        common = [j for j in sorted(a.keys() & b.keys()) if j//121 == session]
        assert len(common) == n
        data = [round(US * (b[j][0] - a[j][0] - (b[j][1] - a[j][1])/1500)) for j in common]
        median2 = twice_median(data)
        # Units of half a microsecond preserve medians of even-sized lists.
        centered = [2*x - median2 for x in data]
        spread = list(map(abs, centered))
        print(session+1, "SON pairs", n, "median_us", median2/2, "MAD_us",
              twice_median(spread)/4, "max_abs_centered_us", max(spread)/2)
        blocks.extend(centered[j:j+16] for j in range(n-15))
    return blocks


def graph(a_starts, b):
    return tuple(tuple(range(bisect.bisect_left(a_starts, t-WIDTH),
                             bisect.bisect_right(a_starts, t+WIDTH))) for t, _ in b)


def maximum(edges, skip=None):
    """Augment paths without imposing temporal order."""
    owners = {}

    def add(j, seen):
        for i in edges[j]:
            if i in seen or (i, j) == skip:
                continue
            seen.add(i)
            if i not in owners or add(owners[i], seen):
                owners[i] = j
                return True
        return False

    for j in range(len(edges)):
        add(j, set())
    return tuple(sorted(owners.items()))


@functools.lru_cache(None)
def solve(edges):
    links = maximum(edges)
    # If removing any selected link keeps the maximum size, it was not unique.
    unique = all(len(maximum(edges, pair)) < len(links) for pair in links)
    return links, unique


def grid(values):
    return next(q for q in (US, 100000, 10000, 1000, 100, 10, 1)
                if all(min(t % q, -t % q) <= 1 for t in values))


def rounded(t2, q):
    i, rest = divmod(t2, 2*q)
    return (i + (rest > q or (rest == q and i % 2 == 1))) * q


def design(a, b):
    starts = [s for s, _ in a]
    adj = graph(starts, b)
    counts = collections.Counter(i for row in adj for i in row)
    mutual = sum(len(row) == 1 and counts[row[0]] == 1 for row in adj)
    links, unique = solve(adj)
    print("CODA A B edges mutual maximum unique", len(a), len(b), sum(counts.values()),
          mutual, len(links), unique)
    assert len(links) == 16 and unique and mutual == 14
    for shift in (-120, -30, 30, 120):
        distractors = [(s + shift*US, e + shift*US) for s, e in b]
        pairs, forced = solve(graph(starts, distractors))
        print("false shift_s", shift, "maximum", len(pairs), "unique", forced)
    grids = [tuple(map(grid, zip(*v))) for v in (a, b)]
    print("observed grid_us A and B (start, end)", *grids)
    return links, grids[1]


def run(a, b, blocks):
    links, (q, r) = design(a, b)
    planted = set(links)
    starts = [x for x, _ in a]

    @functools.lru_cache(None)
    def simulations(shift_ms, session=0):
        scores = []
        bad_duration = ambiguous = too_few = wrong = 0
        rows = blocks if not session else blocks[(0,86,157)[session-1]:(86,157,222)[session-1]]
        for block in rows:
            moved = b.copy()
            for (i, j), residual in zip(links, block, strict=True):
                dt2 = residual + 2000*shift_ms
                moved[j] = rounded(2*a[i][0]+dt2, q), rounded(2*a[i][1]+dt2, r)
            if any(s >= e for s, e in moved):
                bad_duration += 1
                continue
            matched, unique = solve(graph(starts, moved))
            if not unique:
                ambiguous += 1
            elif len(matched) < 14:
                too_few += 1
            else:
                wrong += any(edge not in planted for edge in matched)
                # Signed differences in twice the midpoint. Score in quarter-us.
                scores.append(abs(twice_median([sum(moved[j])-sum(a[i]) for i, j in matched])))
        assert len(scores) + bad_duration + ambiguous + too_few == len(rows)
        return sorted(scores), bad_duration, ambiguous, too_few, wrong

    n = len(blocks)
    for tag, offsets in (("primary", [-110, 0, 110]), ("stress", [-525, -110, 0, 110, 525])):
        # At most floor(n/20) strict exceedances at each offset.
        limit = max((scores[-1-n//20] if len(scores) > n//20 else 0)
                    for scores, *_ in map(simulations, offsets))
        print(tag, "blocks", n, "cutoff_us", limit/4)

        def tally(offset, signed_lag):
            scores, invalid, tied, few, wrong = simulations(offset + signed_lag)
            hits = len(scores) - bisect.bisect_right(scores, limit)
            return hits, offset, signed_lag, invalid, tied, few, wrong

        print("null hits offset_ms lag_ms invalid tied short wrong")
        for offset in offsets:
            cell = tally(offset, 0)
            assert 20*cell[0] <= n
            print("null", *cell)
        print("abs_lag_ms min_hits offset_ms signed_lag_ms invalid tied short wrong"
              " total_abstain total_wrong over min_percent")
        first, lost = None, []
        ceilings = []
        for lag in range(50, 1501, 50):
            cells = [tally(o, h) for o in offsets for h in (-lag, lag)]
            worst = min(cells)
            refusals = sum(sum(row[3:6]) for row in cells)
            ceilings.append(1 - refusals / (n*len(cells)))
            wrong = sum(row[-1] for row in cells)
            print(lag, *worst, refusals, wrong, n*len(cells), f"{100*worst[0]/n:.2f}")
            if 5*worst[0] >= 4*n:
                first = first or lag
            elif first is not None:
                lost.append(lag)
        print(tag, "first_ms", first, "subsequent_losses_ms", lost)
        if "--audit" in sys.argv:
            print("post hoc", tag, "upper bound from pooled answer rates, min/max",
                  round(min(ceilings), 6), round(max(ceilings), 6))
            if tag == "primary":
                for session in (1, 2, 3):
                    # Same combined shift in the published +1050 ms, +110 ms example.
                    scores, inv, amb, short, wrong = simulations(1160, session)
                    hits = len(scores) - bisect.bisect_right(scores, limit)
                    print("post hoc session", session, "blocks answered detected",
                          len(scores)+inv+amb+short, len(scores), hits)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    intervals, pings, schedule = read(sys.argv[1])
    run(*intervals, errors(pings, schedule))
