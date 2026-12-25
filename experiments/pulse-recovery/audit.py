"""Independent recount and post-score challenges. No scorer imports."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import log, prod
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def sheets(folder):
    files, marks, exclude = {}, {}, {"sw140b_Coda_27", "sw143a_Coda_8"}
    wearers = []
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        h, rel = line.split()
        p = folder / rel
        if sha256(p.read_bytes()).hexdigest() != h:
            raise ValueError(rel)
        key = p.stem
        if p.suffix == ".flac":
            files[key] = p
            continue
        sheet = xlrd.open_workbook(p, on_demand=True).sheets()[0]
        a, b = [], []
        for row in list(sheet.get_rows())[1:]:
            if row[1].value == "":
                exclude.add(key)
                continue
            series = [round(c.value * 60000) for c in row[4 : 4 + int(row[0].value)]]
            (b if row[1].value else a).append(series)
        if not a or not b or any(abs(v - u) <= 120 for x in a for y in b for v in x for u in y):
            exclude.add(key)
        for row in b:
            wearers.append((key, np.diff(row)))
        marks[key] = sorted(a), sorted(b)
    for (p, x), (q, y) in combinations(wearers, 2):
        if p[4] == q[4] and p[5] != q[5] and len(x) == len(y) and np.max(np.abs(x - y)) <= 120:
            exclude.update((p, q))
    for name in sorted(files.keys() - exclude):
        raw, rate = sf.read(files[name])
        assert rate == 60000
        yield name, (32768 * raw).astype(np.int64), *marks[name]


def around(x, t):
    # The frame includes both ends of the search and one extra sample on the left.
    return x[t - 4501 : t + 1501]


def locate(frame, inner=False):
    d = np.abs(frame[1:] - frame[:-1])
    cut = 12 * max(1, np.median(d[:3000]))
    lo, hi = (4200, 4801) if inner else (3000, 6001)
    i = np.argmax(d[lo:hi]) + lo
    if d[i] >= cut and abs(i - 4500) <= 300:
        return i - 4500
    return None


def forecast(x, a, b):
    clock = Counter()
    passes = [
        c[0] for c in a if 4501 <= c[0] < len(x) - 1500 and locate(around(x, c[0])) is not None
    ]
    starts = [c[0] for c in b]
    for age in range(72000, 480000, 12000):
        hits, weights = [], []
        for i, start in enumerate(starts):
            issue = start + age
            if issue > len(x) - 66000 or any(start < u <= issue for u in starts):
                continue
            hit = any(issue < u <= issue + 12000 for u in starts)
            boost = i > 0 and abs(start - starts[i - 1] - age) <= 30000
            active = any(issue - 48000 <= v < issue for c in a for v in c)
            flag = any(issue - 48000 < v <= issue - 12000 for v in passes)
            # Integer weights scaled by a common factor.
            base = (1 + int(boost)) * (2 + int(active))
            weights.append((base, base * (2 + int(flag))))
            hits.append(hit)
            clock.update(n=1, positive=int(hit), warned=int(flag and hit), flags=int(flag))
        k = sum(hits)
        if 0 < k < len(hits):
            for name, col in zip(("base", "cue"), zip(*weights)):
                denom = sum(prod(subset) for subset in combinations(col, k))
                numer = prod(w for w, h in zip(col, hits) if h)
                clock[name] += log(denom / numer)
    return clock


def tapered(x, t):
    edges = np.hanning(121)
    wave = x[t - 300 : t + 301] * np.r_[edges[:60], np.ones(481), edges[-60:]]
    return np.rint(wave).astype(np.int64)


def trial(x, site, source, inner):
    frame = around(x, site).copy()
    if locate(frame, inner) is not None:
        return 0, 1
    frame[4201:4802] += source
    found = locate(np.clip(frame, -32768, 32767), inner)
    target = np.argmax(abs(np.diff(source))) - 299
    return int(found is not None and abs(found - target) <= 60), 0


def below_limit(x, u, sites, source):
    limit = 0.999 * 32768
    if np.max(abs(x[u - 300 : u + 301])) >= limit:
        return False
    for v in sites:
        if (
            np.max(abs(x[v - 1501 : v + 1501])) >= limit
            or np.max(abs(x[v - 300 : v + 301] + source)) >= limit
        ):
            return False
    return True


def paired(x, a, b, bank):
    counts = Counter()
    b_clicks = np.array([v for c in b for v in c])
    for row in b:
        t = row[0]
        if not 66000 <= t <= len(x) - 66000:
            continue
        pairs = [sum(12000 <= s * (c[0] - t) < 60000 for c in a) for s in (-1, 1)]
        counts.update(centers=1, before=pairs[0], after=pairs[1])
        hits = [0, 0]
        for lag in range(13500, 60000, 3000):
            sites = (t - lag, t + lag)
            stratum = "".join("Y" if np.min(abs(b_clicks - p)) <= 1500 else "N" for p in sites)
            for u, source in bank.items():
                if abs(u - t) <= 66000:
                    continue
                counts["pairs"] += 1
                counts[stratum] += 1
                unclipped = below_limit(x, u, sites, source)
                counts["unclipped"] += int(unclipped)
                for j, site in enumerate(sites):
                    side = ("pre", "post")[j]
                    ok, _ = trial(x, site, source, False)
                    hits[j] += ok
                    if unclipped:
                        counts["unclipped" + side] += ok
                    counts[stratum + side] += ok
                    inside, blocked = trial(x, site, source, True)
                    counts["inner" + side] += inside
                    counts["already" + side] += blocked
        assert sum(hits) > 0
        counts.update(pre=hits[0], post=hits[1], expected=sum(pairs) * hits[0] / sum(hits))
    return counts


def triples(x, b, donors):
    result = Counter(eligible_triples=len(donors))
    for triple in donors:
        start, _, last = triple
        span = last - start
        offsets = [t - start for t in triple]
        waves = [tapered(x, t) for t in triple]
        targets = [np.argmax(abs(np.diff(w))) - 299 for w in waves]
        for row in b:
            t = row[0]
            lo, hi = t - 66000, t + 66000 + span
            if lo < 0 or hi > len(x) or any(lo <= v <= hi for v in triple):
                continue
            for lag in range(13500, 60000, 3000):
                result["triplets"] += 1
                for side, anchor in (("pre", t - lag), ("post", t + lag)):
                    orig = x[anchor - 4501 : anchor + span + 1501]
                    mix = orig.copy()
                    for offset, w in zip(offsets, waves):
                        mix[offset + 4201 : offset + 4802] += w
                    np.clip(mix, -32768, 32767, out=mix)
                    ok = []
                    for offset, peak in zip(offsets, targets):
                        part = slice(offset, offset + 6002)
                        found = locate(mix[part])
                        ok.append(
                            found is not None
                            and abs(found - peak) <= 60
                            and locate(orig[part]) is None
                        )
                    result["first" + side] += int(ok[0])
                    result["two" + side] += int(sum(ok) >= 2)
    return result


def audit(folder):
    days = defaultdict(Counter)
    for name, x, a, b in sheets(folder):
        clicks = np.array([v for row in a + b for v in row])

        def isolated(t):
            return 4500 <= t <= len(x) - 4500 and np.count_nonzero(abs(clicks - t) <= 1500) == 1

        pulses = {c[0]: tapered(x, c[0]) for c in a if isolated(c[0])}
        trains = [c[:3] for c in a if len(c) >= 3 and all(map(isolated, c[:3]))]
        summary = forecast(x, a, b)
        summary.update(paired(x, a, b, pulses))
        summary.update(triples(x, b, trains))
        days[name[:5]].update(summary)
        print(name, dict(summary))
    for date, r in days.items():
        print(date, dict(sorted(r.items())))
        print(
            "nats/return",
            *(round(r[m] / r["positive"], 9) for m in ("base", "cue")),
            "gain",
            round((r["base"] - r["cue"]) / r["positive"], 9),
        )


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
