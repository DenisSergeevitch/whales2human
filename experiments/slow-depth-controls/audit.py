"""Replay the Norwegian runs and enumerate earlier comparisons. Python 3.11+."""
import gzip
import struct
from hashlib import file_digest
from bisect import bisect_left
from collections import defaultdict
from functools import cache
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "transit-dive-boundaries"))
from score import tables

GROUPS = ["199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
          "244a 245a", "255b 255c", "259a 259b"]
INF = float("inf")


# Adapted from @gulldan, #2648 intervals.py. Return names instead of indices.
OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def audit_columns(path):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Need OSF g698z experiment_clean.RData v1")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            yield data[pos : pos + size] if size >= 0 else b""
            pos += max(size, 0)

    n = 53567

    def vector(start, dtype):
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    names = list(strings(534988661 - base + 8, 17))
    assert names[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    assert names[8] == b"label_orig"
    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = list(strings(levels + 8, 44))
    assert tags[:4] == [b"sw05_196a", b"sw05_199a", b"sw05_199b", b"sw05_199c"]
    assert tags[28:30] == [b"sw19_241a", b"sw19_241b"]
    ids = vector(527381907, ">i4")
    t, utc, dur = [vector(start, ">f8") for start in (527596981, 528025525, 528454145)]
    labels = np.array(list(strings(528882689 - base + 8, n)))
    raw = np.array(list(strings(531172005 - base + 8, n)))
    return np.array(tags)[ids-1], t, utc, dur, labels, raw


def read(path):
    minutes = tables(path)
    names, t, utc, dur, labels, _ = audit_columns(path)
    audio, depths = {}, {}
    for tag in " ".join(GROUPS).split():
        name, = [n for n in set(names) if n.endswith(tag.encode())]
        mask = names == name
        offsets = (utc-t)[mask]
        zero = np.median(offsets)
        assert np.all(abs(offsets-zero) <= 1)
        x = np.rint((zero+t[mask])*1000).astype(np.int64)
        sc, intervals = [], []
        for start, length, kind in zip(x.tolist(), dur[mask], labels[mask]):
            if kind == b"SC":
                sc.append(start)
            if kind == b"RC" and np.isfinite(length) and length > 0:
                intervals.append((start, start+round(length*1000)))
        runs = []
        for start, end in sorted(intervals):
            if runs and start <= runs[-1][1]:
                runs[-1][1] = max(end, runs[-1][1])
            else:
                runs.append([start, end])
        audio[tag] = int(x.min()), int(x.max()), sorted(sc), runs
        m = minutes[name.decode()][1] if name.decode() in minutes else []
        if len(m):
            assert np.all(np.diff(m[:, 0]) > 0)
            ok = abs(m[:, 2]-m[:, 0]-zero) <= 1
            depths[tag] = (np.rint((zero+m[:, 0])*1000).astype(np.int64),
                           np.where(ok, m[:, 1], np.nan), round(zero*1000))
        print("depth", tag, len(m))
    return audio, depths


def graph(audio, depths, group, gap=None):
    @cache
    def state(tag, t):
        if tag not in depths:
            return
        time, z, _ = depths[tag]
        i = bisect_left(time, t)-1
        if i < 5 or t-time[i] > 60100 or not np.all(abs(np.diff(time[i-5:i+1])-60000) <= 100):
            return
        if tag == "199c" and gap and time[i-5] <= gap[1] and t+15000 >= gap[0]:
            return
        if np.isfinite(z[i-5:i+1]).all():
            return np.array([z[i], z[i]-z[i-1], z[i]-z[i-2], z[i]-z[i-5]])

    def distance(tag, t, c):
        x, y = state(tag, t), state(tag, c)
        if x is None or y is None:
            return INF
        return float(np.max(abs(x-y)/[200, 30, 60, 120]))

    candidates = defaultdict(list)
    for a, b in permutations(group.split(), 2):
        left, right, clicks, _ = audio[a]
        lo, hi, other, runs = audio[b]
        for rank, t in enumerate(clicks, 1):
            if rank > 1 and t-clicks[rank-2] <= 60000:
                continue
            if max(lo, left)+60000 <= t <= min(hi, right)-15000:
                for j, (x, y) in enumerate(runs):
                    if x+15000 <= t < y:
                        candidates[b, j].append((t, a, rank))
    edges = defaultdict(list)
    for (b, j), events in sorted(candidates.items()):
        t, a, rank = min(events)
        if sum(e[0] == t for e in events) > 1:
            continue
        left, _, clicks, _ = audio[a]
        lo, _, other, runs = audio[b]
        marks = sorted(clicks+other)
        for k, (start, end) in enumerate(runs[:j]):
            c = start+(t-runs[j][0])
            if not (max(left, lo)+60000 <= c < end and c+15000 < t):
                continue
            i = bisect_left(marks, c-60000)
            if i < len(marks) and marks[i] <= c+15000:
                continue
            y = int(runs[j][1]-t <= 15000)
            z = int(end-c <= 15000)
            edges[a, b, rank, j+1, y].append(((b, k+1), z, distance(a,t,c), distance(b,t,c)))
    return dict(edges)


def solve(edges, sign):
    # One unmatched dummy per cue. A single match outweighs any change in total score.
    keys = list(edges)
    ids = sorted({c for row in edges.values() for c, *_ in row})
    n, m = len(keys), len(ids)
    cost = np.zeros((n, m+n), dtype=int)
    cost[:, :m] = 1
    index = {v: j for j, v in enumerate(ids)}
    for i, key in enumerate(keys):
        for c, z, *_ in edges[key]:
            cost[i, index[c]] = -(2*n+1) - sign*(key[-1]-z)
    rows, cols = linear_sum_assignment(cost)
    result = {}
    for i, j in zip(rows, cols):
        if j < m:
            key = keys[i]
            z, = [z for c, z, *_ in edges[key] if c == ids[j]]
            result[key] = (ids[j], z)
    return len(result), sum(k[-1]-v[1] for k, v in result.items()), result


def panels(group, edges):
    for name, limit in [("age", INF), ("complete", 1e100), ("B", 1), ("half", .5),
                        ("both", 1), ("twice", 2)]:
        sub = {k: [r for r in rows if (r[3] if name == "B" else max(r[2:])) <= limit]
               for k, rows in edges.items()}
        yield name, sub
        if name == "both" and group.startswith("199"):
            for b in group.split():
                yield "omit-"+b, {k: v for k, v in sub.items() if k[1] != b}


def sweep(edges):
    # Any change of support or admissible contrast must occur at an edge cost.
    last = None
    for limit in sorted({max(r[2:]) for row in edges.values() for r in row if max(r[2:]) <= 2} | {1.}):
        sub = {k: [r for r in row if max(r[2:]) <= limit] for k, row in edges.items()}
        n, low, _ = solve(sub, -1)
        _, high, _ = solve(sub, 1)
        if last != (n, low, high) or limit == 1:
            print("sweep scale n low high", "%.8f" % limit, n, low, high)
        last = n, low, high


def robustness(audio, depths, group):
    zero = depths["199c"][2]
    for start in [7246, 7246+86400-61032, 7246+86400-(61032-7200)]:
        window = zero+1000*start, zero+1000*(start+1730)
        count = sum(l < window[1] and r > window[0] for l, r in audio["199c"][3])
        graph_gap = graph(audio, depths, group, window)
        sub = dict(panels(group, graph_gap))["both"]
        print("gap start, runs touching, n low high", start, count, *solve(sub,-1)[:2], solve(sub,1)[1])
    for shift in (0, -5000, -1000, 1000, 5000):
        # Move only 199b, including pressure history. A shared clock per tag.
        a, d = audio.copy(), depths.copy()
        l, h, sc, rc = a["199b"]
        a["199b"] = (l+shift, h+shift, [x+shift for x in sc],
                     [(x+shift, y+shift) for x, y in rc])
        t, z, origin = d["199b"]
        d["199b"] = t+shift, z, origin+shift
        sub = dict(panels(group, graph(a, d, group)))["both"]
        print("shift ms, n low high", shift, *solve(sub,-1)[:2], solve(sub,1)[1])
        if not shift:
            fast = [k for k in sub if sub[k] and
                    a[k[1]][3][k[3]-1][1]-a[k[0]][2][k[2]-1] <= 1000]
            other = {k: v for k,v in sub.items() if k not in fast}
            print("within 1s", fast, "remaining", *solve(other,-1)[:2], solve(other,1)[1])
            cue = a["199b"][2][6]
            start, end = a["199c"][3][152]
            print("199b 7 on 199c ms from start and to end", cue-start, end-cue)


def main(path):
    audio, depths = read(path)
    for group in GROUPS:
        edges = graph(audio, depths, group)
        print("group", group, "targets", len(edges))
        for key, options in edges.items():
            (b, run), z, da, db = options[-1]
            print("old A B rank run y control z A-distance B-distance", *key, run, z,
                  "%.4f %.4f" % (da, db))
        latest = [row[-1] for row in edges.values()]
        print("old complete B-pass both-pass",
              sum(np.isfinite(max(r[2:])) for r in latest),
              sum(r[3] <= 1 for r in latest), sum(max(r[2:]) <= 1 for r in latest))
        for name, sub in panels(group, edges):
            n, low, lo = solve(sub, -1)
            m, high, hi = solve(sub, 1)
            assert m == n
            print(name, "edges eligible matched low high", sum(map(len, sub.values())),
                  sum(map(bool, sub.values())), n, low, high)
            if name == "both" and group.startswith("199"):
                sweep(edges)
                robustness(audio, depths, group)
                cue_runs = {(r[1], r[3]) for r in edges}
                other = {k: [r for r in v if r[0] not in cue_runs] for k, v in sub.items()}
                zero = depths["199c"][2]
                window = (zero+7246000, zero+8976000)
                gap = dict(panels(group, graph(audio, depths, group, window)))["both"]
                print("gap losses", [k for k in sub if sub[k] and not gap[k]])
                for variant, g in [("no-cue-controls", other), ("gap", gap)]:
                    print(variant, "n low high", *solve(g, -1)[:2], solve(g, 1)[1])
                for side, result in [("low", lo), ("high", hi)]:
                    for k, ((b, run), z) in result.items():
                        print("example", side, *k, run, z)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
