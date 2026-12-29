"""Compare elapsed ship signal times within pairs of audio files."""

import gzip
import hashlib
import sys
from collections import defaultdict
from itertools import combinations
from math import isfinite
from statistics import mean, median
from struct import unpack_from
from typing import NamedTuple

SHA = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
TAGS = (b"sw19_241a", b"sw19_241b")
SESSIONS = ("HPC", "HPD", "HP6")
RATES = (-5.406, 0, 5.406)


class Mark(NamedTuple):
    wav: bytes
    time: float
    start: float
    distance: float


class Ping(NamedTuple):
    slot: int
    t: float
    files: tuple
    a: float
    b: float
    distance: float  # A minus B, metres


def schedule(path):
    # Read primitive vectors only, following click-imprint/pings.py on this release.
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected S2648R experiment_clean.RData v1")
    with gzip.open(path) as f:
        data = f.read(6600000)
    n = 18180

    def numbers(pos):
        kind, size = unpack_from(">II", data, pos-8)
        if kind & 255 != 14 or size != n:
            raise ValueError("Unexpected column length")
        return unpack_from(f">{n}d", data, pos)

    def strings(pos):
        if unpack_from(">II", data, pos) != (16, n):
            raise ValueError("Unexpected string column")
        pos += 8
        result = []
        for _ in range(n):
            flag, size = unpack_from(">Ii", data, pos)
            if flag & 255 != 9 or not -1 <= size <= 160:
                raise ValueError("Unexpected string")
            pos += 8
            result.append(data[pos:pos+max(size, 0)])
            pos += max(size, 0)
        return result, pos

    utc = numbers(2812265)
    marker = numbers(2957789)
    start = numbers(3103237)
    wav, end = strings(3394125)
    signal, _ = strings(end)
    distance = numbers(5654901)
    sides = []
    for tag in TAGS:
        ids = sorted((i for i, w in enumerate(wav) if w.startswith(tag)), key=utc.__getitem__)
        rows = {(utc[i], signal[i].decode()): Mark(wav[i], marker[i], start[i], distance[i]*1000)
                for i in ids}
        if len(ids) != 363 or len(rows) != 363:
            raise ValueError("Check the transmission count or duplicate keys")
        sides.append(rows)
    a, b = sides
    if list(a) != list(b) or [s for _, s in a] != [s for s in SESSIONS for _ in range(121)]:
        raise ValueError("Check session order and paired transmission keys")
    return {s: [(t, a[t, s], b[t, s]) for t, name in a if name == s] for s in SESSIONS}


def usable(mark, shifted):
    return (isfinite(mark.time) and isfinite(mark.distance) and mark.distance >= 0
            and (not shifted or isfinite(mark.start)))


def pair(rows, shifted=False):
    out = []
    for slot, (t, a, b) in enumerate(rows, 1):
        if usable(a, shifted) and usable(b, shifted):
            out.append(Ping(slot, t, (a.wav, b.wav), a.time + (a.start if shifted else 0),
                            b.time + (b.start if shifted else 0), a.distance-b.distance))
    return out


def groups(pings):
    result = defaultdict(list)
    for p in pings:
        result[p.files].append(p)
    return result.values()


def timing(pings):
    worst = 0
    increasing = True
    for group in groups(pings):
        first = last = group[0]
        for p in group[1:]:
            increasing &= p.a > last.a and p.b > last.b
            elapsed = p.t-first.t
            worst = max(worst, abs(p.a-first.a-elapsed), abs(p.b-first.b-elapsed))
            last = p
    return increasing and worst <= 7, worst


def residual(p, c):
    return p.a-p.b - (p.distance/c if c else 0)


def resolution(pings, c):
    # Each file pair gets its own intercept. Report half-spans in ms.
    errors = [0.0]*3
    longest = 0
    for group in groups(pings):
        longest = max(longest, group[-1].b-group[0].b)
        for k, r in enumerate(RATES):
            y = [residual(p, c) - r*p.b/1e6 for p in group]
            errors[k] = max(errors[k], (max(y)-min(y))*500)
    return longest, longest*abs(RATES[0])/4000, errors


def contrasts(pings, c, gap):
    for p, q in combinations(pings, 2):
        if p.files == q.files and q.t-p.t >= gap:
            yield p.slot, q.slot, q.b-p.b, residual(q, c)-residual(p, c)


def score(pairs):
    return [median(1000*abs(y-r*x/1e6) for _, _, x, y in pairs) for r in RATES]


def slots(pairs):
    return len({s for p in pairs for s in p[:2]})


def supported(pairs):
    return len(pairs) >= 10 and slots(pairs) >= 6


def compare(pairs):
    wins, losses = [], []
    for i, j, x, y in pairs:
        change = abs(y-RATES[0]*x/1e6)-abs(y)
        if change < 0:
            wins.append((i, j))
        elif change > 0:
            losses.append((i, j))
    return len(wins), len(losses), len(pairs)-len(wins)-len(losses), wins[:1], losses[:1]


def fmt(values):
    return " ".join(f"{x:.6f}" for x in values)


def omissions(parts, scores):
    margins = []
    untouched = []
    for k, pairs in enumerate(parts):
        for block in range(11):
            keep = [p for p in pairs if all((s-1)//11 != block for s in p[:2])]
            if not supported(keep):
                print("insufficient after dropping", SESSIONS[k], block+1,
                      "contrasts/slots", len(keep), slots(keep))
                continue
            if len(keep) == len(pairs):
                untouched.append((SESSIONS[k], block+1))
            changed = scores.copy()
            changed[k] = score(keep)
            a, b, c = map(mean, zip(*changed))
            margins.append((b-a, c-a))
    print("blocks touching no comparisons", untouched)
    for label, values in zip(("zero", "reversed"), zip(*margins)):
        print("omit gain vs", label, "min/max ms", fmt((min(values), max(values))),
              "positive", sum(x > 0 for x in values), "of", len(values))
    if len(margins) != 11*len(parts):
        return None
    return all(min(row) > 0 for row in margins)


def run(data, c=1500, gap=600, shifted=False, primary=False):
    print("speed/gap/add tstart", c, gap, shifted, "ppm", RATES)
    parts, scores = [], []
    for name, rows in data.items():
        pings = pair(rows, shifted)
        ok, worst = timing(pings)
        print(name, "A/B", *(sum(usable(row[k], shifted) for row in rows) for k in (1, 2)),
              "joint", len(pings), "by file pair", [len(g) for g in groups(pings)],
              "timing", ok, "max s", round(worst, 6))
        pairs = list(contrasts(pings, c, gap))
        if not ok or not supported(pairs):
            print(name, "inconclusive", len(pairs), "contrasts")
            continue
        parts.append(pairs)
        scores.append(score(pairs))
        print(name, "contrasts/slots", len(pairs), slots(pairs), "ms", fmt(scores[-1]),
              "median ppm", round(median(1e6*y/x for _, _, x, y in pairs), 6))
        if primary:
            print("wins/losses/ties, first win/loss", *compare(pairs))
            span, limit, errors = resolution(pings, c)
            print("longest s, ambiguity ms", fmt((span, limit)), "half-spans ms", fmt(errors))
    if len(scores) != 3:
        return "inconclusive"
    print("session mean ms", fmt(map(mean, zip(*scores))))
    if primary:
        stable = omissions(parts, scores)
        if stable is None:
            return "inconclusive"
        return "pass" if stable and all(a < min(b, c) for a, b, c in scores) else "fail"


if __name__ == "__main__":
    data = schedule(sys.argv[1])
    print("Decision", run(data, primary=True))
    for speed in (1450, 1550, None):
        run(data, c=speed)
    run(data, gap=1200)
    run(data, shifted=True)
