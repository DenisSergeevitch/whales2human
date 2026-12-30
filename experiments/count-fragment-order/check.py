"""Independent one-link enumeration and raw crop insertion check. See plan.md."""

import csv
import hashlib
import sys
import wave
from collections import defaultdict
from decimal import Decimal
from itertools import combinations, permutations
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
FS = 44100


def table(path, sha):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    with path.open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def recount(path):
    source = table(path, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    loc = table(
        BASE / "id-audioindependence-components.csv",
        "9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c",
    )
    calls = {
        int(r["clip"]): source[int(r["line"]) - 2]
        for r in reversed(loc)
        if r["day"] == "2005-01-23"
    }
    links = table(
        BASE / "borrow-links.csv",
        "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466",
    )
    g, t, dur, role, count = {}, {}, {}, {}, {}
    for link in reversed(links):
        i = int(link["clip"] or 0)
        if i in calls:
            r = calls[i]
            assert link["uid"] == r["codaNUM2018"]
            g[i] = int(link["group"])
            t[i] = round(int(link["relative_ns"]) * FS / 1e9) - FS // 2
            dur[i] = Decimal(r["Duration"]) * FS
            role[i], count[i] = int(r["IDN"]), int(r["nClicks"])
    assert calls.keys() == t.keys()
    cross = [(i, j) for i, j in combinations(calls, 2) if role[i] != role[j]]
    connected = [(i, j) for i, j in cross if g[i] == g[j]]
    ordered = [
        (i, j)
        for i, j in permutations(calls, 2)
        if role[i] != role[j] and g[i] == g[j] and t[j] - t[i] > 2205
    ]
    print(
        "cross, linked, ordered, reversed, finished",
        len(cross),
        len(connected),
        len(ordered),
        sum(int(calls[i]["codaNUM2018"]) > int(calls[j]["codaNUM2018"]) for i, j in ordered),
        sum(t[j] - t[i] >= dur[i] + 13230 for i, j in ordered),
    )
    print("ambiguous", [(i, j) for i, j in connected if abs(t[i] - t[j]) <= 2205])

    # Rather than minimizing a cost, try each possible single new clock edge.
    buckets = defaultdict(lambda: defaultdict(list))
    for p, a, b in permutations(calls, 3):
        if role[p] != role[b] or role[a] == role[b] or count[a] == count[p]:
            continue
        parts = frozenset((g[p], g[a], g[b]))
        if len(parts) == 3:
            continue
        if g[p] == g[b] and not dur[p] - 2205 <= t[b] - t[p] <= 60 * FS + 2205:
            continue
        if g[a] == g[p] and t[a] - t[p] <= -2205:
            continue
        if g[a] == g[b] and t[b] - t[a] < dur[a] + 8820:
            continue
        edge = None if len(parts) == 1 else parts
        buckets[role[a], role[b], count[p]][edge].append((p, a, b))

    def changes(p, b, q, r):
        mid = count[p] + count[b]
        if count[b] > count[p]:
            return 2 * min(q, r) <= mid < 2 * max(q, r)
        return count[b] < count[p] and 2 * min(q, r) < mid <= 2 * max(q, r)

    witnesses = set()
    for by_edge in buckets.values():
        for edge in list(by_edge):
            choices = by_edge[edge] + (by_edge.get(None, []) if edge else [])
            for left, right in combinations(choices, 2):
                p, a, b = left
                x, c, y = right
                shared = set(left) & set(right)
                if shared and not (len(shared) == 1 and (p == y or x == b)):
                    continue
                q, r = count[a], count[c]
                if changes(p, b, q, r) or changes(x, y, q, r):
                    witnesses.add(tuple(sorted((left, right))))
    insertions = set()
    for both in sorted(witnesses):
        print("witness", both)
        forced = {(p, a, b) for p, a, b in both if g[p] == g[b] != g[a]}
        assert forced
        insertions.update(forced)
    print("one-link witnesses, insertions", len(witnesses), len(insertions))
    return t, g, dur, insertions


def pcm(directory, i):
    path = directory / f"{i}.wav"
    line = hashlib.sha256(path.read_bytes()).hexdigest() + "  S07/" + path.name
    assert line in (BASE / "lead-runs/more.sha256").read_text().splitlines()
    with wave.open(str(path)) as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 1, 2)
        return memoryview(f.readframes(f.getnframes()))


def raw(directory, times, groups, durations, insertions):
    for i, d in [(77, 84321), (84, 15084)]:
        u, v = pcm(directory, 66)[2 * d :], pcm(directory, i)
        n = min(len(u), len(v))
        assert u[:n] == v[:n] and u[: n - 2] != v[2:n]
        print("verified, one-frame shift fails", i, n // 2)
    total = 0
    for p, a, b in sorted(insertions):
        cue = pcm(directory, a)
        windows = {times[i] - times[p]: pcm(directory, i) for i in times if groups[i] == groups[p]}
        length = max(t + len(x) // 2 for t, x in windows.items())
        master = bytearray()
        for start, x in sorted(windows.items()):
            assert 0 <= start <= len(master) // 2
            overlap = min(len(master) - start * 2, len(x))
            if overlap:
                assert master[2 * start : 2 * start + overlap] == x[:overlap]
            master.extend(x[overlap:])
        assert len(master) == 2 * length
        low = -2204
        high = int(times[b] - times[p] - durations[a] - 8820)
        uncovered = fits = 0
        least = length
        for origin in range(low, high + 1):
            spans = [
                (max(origin, t), min(origin + len(cue) // 2, t + len(x) // 2), t, x)
                for t, x in windows.items()
            ]
            best = max(j - i for i, j, _, _ in spans)
            least = min(least, best)
            uncovered += best < 64
            fits += all(
                cue[2 * (i - origin) : 2 * (j - origin)] == x[2 * (i - t) : 2 * (j - t)]
                for i, j, t, x in spans
                if j > i
            )
        total += high - low + 1
        # One interior word must occur anywhere in the reconstructed recording.
        # The word is shared with the master for every allowed origin.
        assert low + 22050 >= 0 and high + 22050 + 64 <= length
        assert master.find(cue[44100 : 44100 + 128]) == -1
        print(
            "clip, bounds, placements, min coverage, uncovered, matches",
            a,
            low,
            high,
            high - low + 1,
            least,
            uncovered,
            fits,
        )
    print("placements", total)


if __name__ == "__main__":
    data = recount(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        raw(Path(sys.argv[2]), *data)
