"""Recount from the original marks and integer PCM sums. No scorer imports."""

import csv
import hashlib
import sys
import wave
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import log10
from pathlib import Path
from statistics import mean, median
from struct import unpack

data = Path(sys.argv[1])
pins = {
    Path(p).name: h
    for h, p in (
        s.split()
        for s in (Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256")
        .read_text()
        .splitlines()
    )
}


def verify(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pins[key]:
        raise ValueError(path.name)


verify(data / "retagged.csv", "dswp-2014-2016-retagged-maor-2025.csv")
with (data / "retagged.csv").open(newline="", encoding="utf-8-sig") as file:
    rows = dict(enumerate(csv.DictReader(file), 2))

tag, rec, time, gaps, hits, focal, external = {}, {}, {}, {}, {}, set(), set()
events = defaultdict(list)
for i, r in rows.items():
    tag[i], rec[i], time[i] = r["Tag"], r["REC"], F(r["TsTo"])
    n = int(r["nClicks"])
    gaps[i] = [F(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
    hits[i] = [time[i]]
    for gap in gaps[i]:
        hits[i].append(hits[i][-1] + gap)
    events[tag[i]].extend((t, i) for t in hits[i])
    if r["Focal"] == "1.0" and int(r["Whale"]) == 1:
        focal.add(i)
    if (
        5 <= n <= 40
        and min(gaps[i]) > 0
        and r["Focal"] == "0.0"
        and int(r["Whale"]) > 1
    ):
        external.add(i)


def clean(i):
    return not any(
        abs(t - u) <= F(1, 500)
        for u, k in events[tag[i]]
        if k != i
        for t in hits[i][:3]
    )


def prior(i, allow=False):
    cand = [k for k in external if rec[k] == rec[i] and (time[k], k) < (time[i], i)]
    if not cand:
        return
    j = max(cand, key=lambda k: (time[k], k))
    if not F(1, 5) <= time[i] - hits[j][-1] <= 30 or {i, j} & {52, 129}:
        return
    ipi = [F(rows[j][k] or 0) for k in ("IPI1", "IPI2", "IPI3")]
    if min(ipi) <= 0 or 65535 in ipi or not (allow or (clean(i) and clean(j))):
        return
    return j, all(abs(x - y) <= F(9, 100) for x, y in product(ipi, repeat=2))


def match(i, j):
    return len(gaps[i]) == len(gaps[j]) and all(
        abs(x - y) <= F(1, 500) for x, y in zip(gaps[i], gaps[j])
    )


def supported(i, j):
    # Rebuild the reciprocal follow-up links without using the earlier report.
    for a, b in ((i, j), (j, i)):

        def partners(u, v, k):
            return [
                z
                for z in rows
                if rec[z] == rec[v]
                and match(k, z)
                and abs(time[z] - time[v] - time[k] + time[u]) <= F(1, 10)
            ]

        for k in focal:
            if (
                rec[k] != rec[a]
                or len(gaps[k]) < 3
                or not F(3, 10) <= time[k] - hits[a][-1] <= 3
            ):
                continue
            other = partners(a, b, k)
            if len(other) == 1:
                z = other[0]
                if (
                    rows[z]["Focal"] == "0.0"
                    and int(rows[z]["Whale"]) > 1
                    and partners(b, a, z) == [k]
                ):
                    return True
    return False


# Only tag dates in #1063's matched panel. Other dates cannot enter the totals.
def recount(code, allow):
    idx = [i for i in rows if tag[i][2:5] == code]
    own = focal.intersection(idx)
    e = external.intersection(idx)
    links = {(i, j) for i in e for j in e if tag[i] < tag[j] and match(i, j)}
    valid = set()
    for i, j in links:
        if (
            sum(
                (a == i and tag[b] == tag[j]) or (b == j and tag[a] == tag[i])
                for a, b in links
            )
            != 1
        ):
            continue
        if not any(
            tag[k] in (tag[i], tag[j]) and (match(i, k) or match(j, k))
            for k in own
            if 4 <= len(gaps[k]) <= 39 and min(gaps[k]) > 0
        ):
            valid.add((i, j))
    clear = 0
    endpoints = set()
    splits = set()
    picks = defaultdict(list)
    for i, j in valid:
        delays = [
            time[a] - time[b]
            for a, b in valid
            if (rec[a], rec[b]) == (rec[i], rec[j])
            and time[i] - 120 <= time[a]
            and hits[a][-1] < time[i]
            and time[j] - 120 <= time[b]
            and hits[b][-1] < time[j]
        ]
        if not delays or abs(median(delays) - time[i] + time[j]) > F(1, 10):
            continue
        if any(
            rec[k] == rec[m]
            and hits[k][-1] >= time[m]
            and time[k] < hits[m][-1] + F(3, 10)
            for k in own
            for m in (i, j)
        ):
            continue
        clear += 1
        if supported(i, j):
            endpoints.add((i, j))
        left, right = prior(i, allow), prior(j, allow)
        if not left or not right:
            continue
        a, x = left
        b, y = right
        if (
            (a, b) in valid
            and abs(time[i] - time[a] - time[j] + time[b]) <= F(1, 10)
            and x != y
        ):
            picks[rec[i], rec[j]].append(x)
            splits.add((i, j))
    assert (
        endpoints == endpoints & splits == ({(2218, 2505)} if code == "090" else set())
    )
    return (
        len(valid),
        clear,
        sum(map(len, picks.values())),
        sum(len(set(v)) > 1 for v in picks.values()),
    )


for allow in (False, True):
    counts = [recount(code, allow) for code in ("119", "078", "090", "091", "100")]
    print("shared allowed", allow, counts)
    assert list(map(sum, zip(*counts))) == [111, 73, 11 if allow else 10, 0]


# Variance numerator n*sum(x^2)-sum(x)^2. The denominator cancels.
def power(samples, start):
    x = samples[start : start + 1200]
    assert len(x) == 1200 and min(x) > -32768 and max(x) < 32767
    return len(x) * sum(t * t for t in x) - sum(x) ** 2


lines = list(range(2, 220))
order = list(dict.fromkeys(rec[i] for i in lines))
lines.sort(key=lambda i: (order.index(rec[i]), int(rows[i]["Whale"]), i))
panel = defaultdict(list)
for pos, i in enumerate(lines):
    if i not in external or not (p := prior(i)):
        continue
    path = data / f"{1204 + pos + int(pos >= 186)}.wav"
    verify(path, path.name)
    with wave.open(str(path)) as w:
        frames = w.getnframes()
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (120000, 2, 2)
        assert abs(frames - 120000 * (1 + F(rows[i]["Duration"]))) <= 2
        samples = unpack(f"<{2 * frames}h", w.readframes(frames))
    values = []
    for side in range(2):
        ch = samples[side::2]
        noise = median(power(ch, 120 * k) for k in range(320, 480, 10))
        click = median(
            power(ch, round((t - time[i] + F(498, 1000)) * 120000)) for t in hits[i][:3]
        )
        values.extend([10 * log10(noise), 10 * log10(click / noise)])
    panel[rec[i]].append((time[i], i, p[1], values))

assert sum(map(len, panel.values())) == 38
for placebo in (False, True):
    result = []
    for group in panel.values():
        group.sort()
        if len({v for _, _, v, _ in group}) < 2:
            continue
        n = len(group)
        shifts = range(1, n) if placebo else [0]
        effects = []
        for shift in shifts:
            subsets = [
                list(
                    zip(
                        *(
                            group[k][3]
                            for k in range(n)
                            if group[(k - shift) % n][2] == label
                        )
                    )
                )
                for label in (True, False)
            ]
            effects.append([median(x) - median(y) for x, y in zip(*subsets)])
        result.append(list(map(mean, zip(*effects))))
    assert len(result) == 2
    measured = [round(mean(x), 6) for x in zip(*result)]
    print("rotated" if placebo else "observed", measured)
    assert measured == (
        [0.089514, 0.059394, -0.198872, 0.603761]
        if placebo
        else [2.073329, -5.125642, 1.544174, -6.848948]
    )
