"""One owner per listed slow mark across all uses. See plan.md."""

import csv
import gzip
import struct
import sys
import zlib
from bisect import bisect_left as left
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import pairwise, product
from math import hypot, isfinite
from pathlib import Path

U = 1_000_000
SPAN = (4346, 79299.5)
CODES = ("SC", "RC", "BUZZ", "SON")
GAP = 2.2


def checked(path, expected, *, normalize_crlf=False):
    data = path.read_bytes()
    if normalize_crlf:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    return data


def inputs(folder):
    raw = checked(
        folder / "243200000-1800000",
        "8201014026dd9b04eb07ca4de622aef71ab68217b4f055bec4341e4365e7ba83",
    )

    def inflate(byte):
        dec = zlib.decompressobj(-15, zdict=byte * 32768)
        return dec.decompress(raw[38493:])[355995 : 355995 + 7607010]

    d = inflate(b"\0")
    assert d == inflate(b"\xff") and b"duration" in d[7606762:]
    assert struct.unpack_from(">II", d, 0) == (0x313, 17)
    for ind, tag in [(6, b"sw09_141a"), (29, b"sw19_241a"), (30, b"sw19_241b")]:
        pos = 214308 + (ind - 1) * 17
        assert d[pos : pos + 9] == tag

    def strings(pos):
        assert struct.unpack_from(">II", d, pos) == (16, 53567)
        pos += 8
        values = []
        for _ in range(53567):
            flag, n = struct.unpack_from(">Ii", d, pos)
            assert flag & 255 == 9 and -1 <= n < 65536
            pos += 8
            values.append(d[pos : pos + max(0, n)])
            pos += max(0, n)
        return values, pos

    labels, pos = strings(1500790)
    notes, _ = strings(pos)
    ids = struct.unpack_from(">53567i", d, 16)
    sec = struct.unpack_from(">53567d", d, 215090)
    times = defaultdict(list)
    tagged, unsure = [], []
    for ind, t, code, note in zip(ids, sec, labels, notes, strict=True):
        if code == b"SC" and note.strip().upper() == b"TAGGED WHALE":
            assert ind == 6 and isfinite(t)
            tagged.append(t)
        if ind not in (29, 30) or code.decode() not in CODES:
            continue
        assert isfinite(t)
        side = "ab"[ind - 29]
        t += 4230 * (ind - 29)
        times[side, code.decode()].append(t)
        if code == b"SC" and note != b"slc":
            assert note == b"slc c- maybe nf"
            unsure.append((side, t))
    tagged.sort()
    gaps = [y - x for x, y in pairwise(tagged)]
    print(
        "141a labelled, min gap, below 2.2",
        len(tagged),
        round(min(gaps), 6),
        sum(g < GAP for g in gaps),
    )
    for v in times.values():
        v.sort()
    data = gzip.decompress(
        checked(
            folder / "Supplementary_data.Rdata",
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
        )
    )
    assert data[212732:212741] == b"sw19_241a" and data[212749:212758] == b"sw19_241b"
    ind = struct.unpack_from(">17710i", data, 141854)
    utc = struct.unpack_from(">17710d", data, 64)
    depth = struct.unpack_from(">17710d", data, 1275856)
    tracks = {}
    for i, side in enumerate("ab", 1):
        track = sorted(
            (round((t - 1567067566.040627) * U), z)
            for k, t, z in zip(ind, utc, depth)
            if k == i
        )
        speeds = [
            abs(z - w) * U / (t - s)
            for (s, w), (t, z) in pairwise(track)
            if s <= SPAN[1] * U and t >= SPAN[0] * U
        ]
        assert max(speeds) <= 5 and all(isfinite(z) for t, z in track)
        tracks[side] = list(zip(*track))
        print(
            side,
            "starts SC RC BUZZ SON",
            *(len(times[side, c]) for c in CODES),
            "pressure rows, max speed",
            len(track),
            round(max(speeds), 6),
        )
    return times, unsure, tracks


def forecast(streams, tracks, mode):
    def time(side, x):
        if mode == "early" and side == "b":
            x += 0.114388 + (0.853096 - 0.114388) * (x - 31714) / 38070
        return round(x * U)

    series = {key: [time(key[0], x) for x in seq] for key, seq in streams.items()}
    for side in "ab":
        ts, zs = tracks[side]
        for j in range(3, 1251):
            m = (4230 + 60 * j) * U
            k = left(ts, m) - 1
            assert (
                k >= 1
                and m - ts[k] <= 61 * U
                and abs(ts[k] - ts[k - 1] - 60 * U) <= 10000
            )
            assert isfinite(zs[k]) and isfinite(zs[k - 1]) and ts[-1] > m + 68 * U

    def state(t, sender, target, others):
        def n(seq, start, end=0):
            return left(seq, t - end * U) - left(seq, t - start * U)

        if n(target, 14):
            return "recent target", None
        if n(sender, 2):
            return "recent sender", None
        key = (
            min(n(sender, 64, 4), 2),
            bool(n(target, 64, 14)),
            *(bool(n(seq, 60)) for seq in others),
        )
        return ("cue" if n(sender, 4, 2) else "control"), key

    hits, controls = [], Counter()
    raw = screened = Fraction()
    count = kept = 0
    for a, b in ("ab", "ba"):
        sender = [t + (60 * U if mode == "shift" else 0) for t in series[a, "SC"]]
        target = series[b, "SC"]
        others = [series[s, code] for s in (a, b) for code in CODES[1:]]
        flow = Counter()
        for j in range(3, 1251):
            m = (4230 + 60 * j) * U
            groups = defaultdict(list)
            for t in range(m, m + 60 * U, 2 * U):
                arm, key = state(t, sender, target, others)
                if key:
                    cut = [
                        v[left(v, t - 64 * U) : left(v, t)]
                        for v in (sender, target, *others)
                    ]
                    for add in ([], [t]):
                        assert state(t, cut[0], cut[1] + add, cut[2:]) == (arm, key)
                    groups[key].append((t, arm))
                flow[arm] += 1
            for group in groups.values():
                for t, arm in group:
                    if arm != "cue":
                        continue
                    matches = [
                        u
                        for u, kind in group
                        if kind == "control" and abs(u - t) >= 10 * U
                    ]
                    if not matches:
                        continue
                    flow["matched"] += 1
                    count += 1
                    cue = (sender[left(sender, t - 2 * U) - 1], a)
                    for u in [t, *matches]:
                        k = left(target, u)
                        if k == len(target) or target[k] >= u + 10 * U:
                            continue
                        event = (target[k], b)
                        clear = all(abs(x - target[k]) > 1.5 * U for x in sender)
                        if u == t:
                            hits.append((cue, event, t))
                            flow["hits"] += 1
                            kept += clear
                        else:
                            controls[event] += Fraction(1, len(matches))
                            flow["control hits"] += 1
                            raw += Fraction(1, len(matches))
                            if clear:
                                screened += Fraction(1, len(matches))
        print(a, dict(flow), "misses", flow["matched"] - flow["hits"])
    print(
        "matched, hits, unique, control %, raw pp, screened pp",
        count,
        len(hits),
        len({v for _, v, _ in hits}),
        *(
            round(float(q * 100 / count), 5)
            for q in (raw, len(hits) - raw, kept - screened)
        ),
    )
    return series, time, count, hits, controls


def depth(tracks, i, t):
    xs, ys = tracks[i]
    k = left(xs, t * U)
    assert 0 < k < len(xs)
    return ys[k - 1] + (ys[k] - ys[k - 1]) * (t * U - xs[k - 1]) / (xs[k] - xs[k - 1])


def envelope(tracks):
    data = checked(
        Path(__file__).resolve().parents[1] / "click-imprint/transmission_slots.csv",
        "f07091cb027cd3d114674fb862f94c8215ad8f5728871b9dbfb7e0d25f28816f",
        normalize_crlf=True,
    )
    slots = [
        (float(row["t_s"]), float(row["range_a_m"]), float(row["range_b_m"]))
        for row in csv.DictReader(StringIO(data.decode("ascii"), newline=""))
    ]
    assert len(slots) == 363

    @lru_cache(None)
    def distance(t):
        return max(300, max(abs(a - b) - 2 * abs(t - x) for x, a, b in slots))

    flat = 0
    for x, a, b in slots:
        dz = depth(tracks, "a", x) - depth(tracks, "b", x)
        flat += hypot(300, dz) < abs(a - b)
        assert abs(a - b) <= distance(x) <= hypot(distance(x), dz) <= a + b
    ts, zs = tracks["b"]
    speed = max(
        abs(z - w) * U / (t - s)
        for s, t, w, z in zip(ts, ts[1:], zs, zs[1:])
        if s <= SPAN[1] * U and t >= SPAN[0] * U
    )
    assert hypot(speed, 2) <= 5
    print(
        "ship slots, flat violations, maximum lower m, b speed cap",
        len(slots),
        flat,
        round(max(abs(a - b) for x, a, b in slots), 3),
        round(hypot(speed, 2), 6),
    )
    return distance


def emissions(tracks, r, side, distance):
    other = "b" if side == "a" else "a"
    level = depth(tracks, side, r)

    def back(t):
        return (
            r
            - hypot(
                300 if distance is None else distance(r if side == "b" else t),
                depth(tracks, other, t) - level,
            )
            / 1500
        )

    e = r
    for _ in range(12):
        e = back(e)
    assert abs(e - back(e)) < 1e-6
    return {side: r, other: e}


def audit(series, tracks, count, hits, controls, forced, distance):
    events = sorted(
        {
            (r, s)
            for s in "ab"
            for r in series[s, "SC"]
            if SPAN[0] * U <= r < SPAN[1] * U
        }
    )

    def rank(v):
        return v[1] + str(1 + left(series[v[1], "SC"], v[0]))

    emit = {v: emissions(tracks, v[0] / U, v[1], distance) for v in events}
    # Connected components keep every coupled assignment together.
    links = defaultdict(set)
    conflicts = defaultdict(list)
    for i, v in enumerate(events):
        for u in events[:i]:
            for s in "ab":
                # Two local starts can differ by exactly 2.2 s. Compare
                # their integer clocks before converting to seconds.
                if u[1] == v[1] == s:
                    conflict = v[0] - u[0] < 2_200_000
                else:
                    gap = abs(emit[u][s] - emit[v][s])
                    assert abs(gap - GAP) > 1e-9
                    conflict = gap < GAP
                if conflict:
                    conflicts[v].append((u, s))
                    links[u].add(v)
                    links[v].add(u)
    for u, v, _ in hits:
        links[u].add(v)
        links[v].add(u)
    assert set(controls).union(links) <= set(events)
    print("events, forced", len(events), [rank(v) for v in sorted(forced)])
    components = []
    seen = set()
    for start in events:
        if start in seen:
            continue
        block = {start}
        todo = [start]
        while todo:
            for v in links[todo.pop()] - block:
                block.add(v)
                todo.append(v)
        seen.update(block)
        components.append(sorted(block))
    print("blocks, max size", len(components), max(map(len, components)))
    lower = upper = 0
    best, same, fixed = {}, {}, {}
    for block in components:
        pairs = [(u, v) for u, v, _ in hits if u in block]
        options = []
        for names in product(*["?" if v in forced else "ab?" for v in block]):
            owner = dict(zip(block, names))
            if any(owner[v] == owner[u] == s for v in block for u, s in conflicts[v]):
                continue
            lost = names.count("?")
            changed = sum(s not in ("?", v[1]) for v, s in owner.items())
            credit = sum(owner[u] == u[1] and owner[v] == v[1] for u, v in pairs)
            cost = sum(controls[v] for v in block if owner[v] == v[1])
            options.append(
                (
                    (lost, changed, tuple("ab?".index(n) for n in names)),
                    credit - cost,
                    owner,
                )
            )
        options.sort(key=lambda x: x[0])
        best.update(options[0][2])
        valid = [(q, o) for k, q, o in options if k[0] == options[0][0][0]]
        lower += min(q for q, _ in valid)
        upper += max(q for q, _ in valid)
        for u, v in pairs:
            one = [k[0] for k, _, o in options if o[u] == o[v] != "?"]
            required = all(o[u] == u[1] and o[v] == v[1] for _, o in valid)
            print(
                rank(u),
                rank(v),
                "forced listed",
                required,
                "extra loss same",
                min(one) - options[0][0][0] if one else "impossible",
            )
        for dest, keep in ((same, False), (fixed, True)):
            for _, _, o in options:
                if all(
                    o[u] == o[v] != "?" and (not keep or o[u] == u[1]) for u, v in pairs
                ):
                    dest.update(o)
                    break
    print("joint pp", *(round(float(q * 100 / count), 5) for q in (lower, upper)))
    for label, owner in (
        ("fewest changes", best),
        ("same", same),
        ("same keep cue", fixed),
    ):
        if len(owner) != len(events):
            print(label, "impossible")
            continue
        lost = [rank(v) for v in events if owner[v] == "?"]
        moved = [rank(v) for v in events if owner[v] not in ("?", v[1])]
        credit = sum(owner[u] == u[1] and owner[v] == v[1] for u, v, _ in hits)
        cost = sum(w for v, w in controls.items() if owner[v] == v[1])
        print(
            label,
            "unresolved",
            lost,
            "moved",
            moved,
            "hits",
            credit,
            "control %, pp",
            round(float(100 * cost / count), 5),
            round(float(100 * (credit - cost) / count), 5),
        )
        if owner is not best:
            for u, v, t in hits:
                s = owner[u]
                print(rank(u), rank(v), s, round(emit[v][s] - emit[u][s], 6))
                if distance and owner is fixed:
                    assert s == u[1] == "b"
                    e = emit[u][s]
                    arrival = e
                    for _ in range(12):
                        arrival = (
                            e
                            + hypot(
                                distance(e),
                                depth(tracks, "b", e) - depth(tracks, "a", arrival),
                            )
                            / 1500
                        )
                    print(
                        "arrival to issue, target",
                        round(t / U - arrival, 6),
                        round(v[0] / U - arrival, 6),
                    )


if __name__ == "__main__":
    streams, unsure, tracks = inputs(Path(sys.argv[1]))
    distance = envelope(tracks) if "--ship" in sys.argv else None
    for mode in ("nominal", "early", "shift"):
        print(mode)
        series, clock, count, hits, controls = forecast(streams, tracks, mode)
        if mode != "shift":
            uncertain = {(clock(s, x), s) for s, x in unsure}
            print("maybe nf", [(s, left(series[s, "SC"], t) + 1) for t, s in uncertain])
            for forced in (set(), uncertain):
                audit(series, tracks, count, hits, controls, forced, distance)
