"""Independent replay from RIFF blocks and rational annotation clocks."""

import csv
import hashlib
import itertools
import json
import struct
import sys
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve()
MANIFEST = HERE.parents[1] / "stereo-caller-label.sha256"
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[2] / ".git/wave13"


def inventory():
    if hashlib.sha256(MANIFEST.read_bytes()).hexdigest() != (
        "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
    ):
        raise ValueError("Manifest changed")
    pins = {}
    for line in MANIFEST.read_text().splitlines():
        digest, path = line.split()
        source = DATA / path
        with source.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(path)
        pins[source.stem] = source
    return pins


def sound(path):
    buf = path.read_bytes()
    if buf[:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("Expected WAVE")
    start = 12
    sections = {}
    while start < len(buf):
        key, size = struct.unpack_from("<4sI", buf, start)
        start += 8
        sections[key] = buf[start : start + size]
        start += size + size % 2
    if struct.unpack_from("<HHIIHH", sections[b"fmt "]) != (1, 2, 120000, 480000, 4, 16):
        raise ValueError("Format mismatch")
    return sections[b"data"]


def rational(value):
    try:
        return Fraction(value)
    except ValueError:
        return Fraction(0)


def annotations(path):
    marks = defaultdict(list)
    chunks = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        raw = csv.reader(f)
        names = next(raw)
        for idx, fields in enumerate(raw, 2):
            r = dict(zip(names, fields))
            if idx <= 219 and r["Tag"] != "sw061b":
                raise ValueError("Join failed")
            if r["Tag"] != "sw061b":
                continue
            n, rec = int(r["nClicks"]), r["REC"]
            times = [Fraction(0)]
            while len(times) < min(n, 41):
                gap = rational(r["ICI" + str(len(times))])
                if gap <= 0:
                    break
                times.append(times[-1] + gap)
            onset = Fraction(r["TsTo"])
            marks[rec].extend(onset + t for t in times)
            if idx < 220:
                buckets = chunks.setdefault(rec, defaultdict(list))
                buckets[int(r["Whale"])].append((idx, r, times))
    ordered = [x for ch in chunks.values() for whale in sorted(ch) for x in ch[whale]]
    return ordered, marks


def delay(sample, p, minimum):
    # Compare signed squared coefficients exactly. Interpolate only the winning triplet.
    for ch in range(2):
        if all(abs(sample(j)[ch]) < minimum[ch] for j in range(p - 5, p + 6)):
            return "weak"
    scores = {}
    for h in range(-5, 6):
        ll = rr = lr = 0
        for i in range(p - 36, p + 37):
            x, y = sample(i)[0], sample(i + h)[1]
            ll += x * x
            rr += y * y
            lr += x * y
        if not ll * rr:
            return "zero"
        scores[h] = Fraction(lr * abs(lr), ll * rr)
    high = max(scores.values())
    if high < Fraction(49, 100):
        return "low"
    winners = [k for k in scores if scores[k] == high]
    if len(winners) != 1 or abs(winners[0]) == 5:
        return "ambiguous"
    best = winners[0]
    with localcontext() as context:
        context.prec = 44

        def value(h):
            s = scores[h]
            root = (Decimal(abs(s.numerator)) / s.denominator).sqrt()
            return -root if s < 0 else root

        high_left = value(best) - value(best - 1)
        high_right = value(best) - value(best + 1)
        offset = (high_left - high_right) / (2 * (high_left + high_right))
        return round((best + offset) * 25000 / 3)


def locate(access, lo, hi):
    return max((abs(x) + abs(y), -j) for j in range(lo, hi + 1) for x, y in [access(j)])


def measure(window, step, brief):
    at = window.__getitem__
    limits = [6 * max(1, sorted(abs(at(j)[c]) for j in range(-2100, -1799))[150]) for c in range(2)]
    first = delay(at, 0, limits)
    if type(first) is not int:
        return [first]

    def copy(i, offset, shift):
        l, r = at(i - 1440)
        left = 0
        t = i - offset
        if -54 <= t <= 54:
            left = at(t)[0]
        right = at(t - shift)[1] if -54 <= t - shift <= 54 else 0
        return (4 * l + left, 4 * r + right)

    def get(around, width, channel_shift=None):
        read = at if channel_shift is None else lambda i: copy(i, around, channel_shift)
        amp, neg = locate(read, around - width, around + width)
        return -neg, delay(read, -neg, limits), amp

    def code(middle, last):
        i, x, v = middle
        j, y, w = last
        label = "missing"
        if type(x) is type(y) is int:
            same_b, same_c = abs(x - first) <= 2000, abs(y - first) <= 2000
            label = "other"
            if same_b and same_c:
                label = "near"
            if same_c and (x < first - 4000 or x > first + 4000):
                label = "-" if x < first else "+"
            if same_b and (y < first - 4000 or y > first + 4000):
                label = "r-" if y < first else "r+"
        return [i, x, j, y, v >= w, label]

    end = get(2 * step, 24)
    pairs = {"recorded": code(get(step, 12), end)}
    if brief:
        pairs["early"] = code(get(step - 48, 12), end)
        pairs["late"] = code(get(step + 48, 12), end)
        simulated = get(2 * step, 24, 0)
        pairs["fixed"] = code(get(step, 12, 0), simulated)
        pairs["shifted"] = code(get(step, 12, 1), simulated)
    return ["valid", first, pairs]


def rebuild(files):
    rows, marks = annotations(files["dswp-2014-2016-retagged-maor-2025"])
    tests, tiles = {}, defaultdict(list)
    for count, (idx, row, times) in enumerate(rows):
        clip = 1204 + count + int(count >= 186)
        rec = row["REC"]
        audio = sound(files[str(clip)])
        if abs(len(audio) // 4 - 120000 - Fraction(row["Duration"]) * 120000) > 2:
            raise ValueError("Wrong duration")
        n = int(row["nClicks"])
        for k in range(n):
            target = [idx, k + 1, clip, rec, None]
            tests[idx, k] = target
            if n > 40 or n != len(times):
                target.append("incomplete")
                continue
            if idx in {52, 129}:
                target.append("excluded")
                continue
            if Fraction(row["Focal"]):
                target.append("label")
                continue
            ipi = rational(row["IPI" + str(k + 1)])
            if 100 <= ipi * 100 <= 169:
                target[-1] = "short"
            elif 273 <= ipi * 100 <= 350:
                target[-1] = "ordinary"
            else:
                target.append("outside")
                continue
            when = times[k] + Fraction(row["TsTo"])
            if sum(50 * abs(when - m) <= 1 for m in marks[rec]) != 1:
                target.append("crowded")
                continue
            pos = round((times[k] + Fraction(1, 2)) * 120000)
            if pos < 2400 or len(audio) < 4 * (pos + 2401):
                target.append("edge")
                continue
            region = audio[4 * (pos - 2160) : 4 * (pos + 2161)]
            if any(max(abs(l), abs(r)) > 32734 for l, r in struct.iter_unpack("<hh", region)):
                target.append("clipped")
                continue
            pcm = list(struct.iter_unpack("<hh", audio[4 * (pos - 2401) : 4 * (pos + 2401)]))
            slope = [(l - a, r - b) for (a, b), (l, r) in itertools.pairwise(pcm)]
            _, neg = locate(slope.__getitem__, 2160, 2640)
            sig = tuple(pcm[-neg - 119 : -neg + 122])
            tiles[sig].append((target, round(ipi * 120), slope, -neg))
    for matches in tiles.values():
        for entry, frames, diff, mid in matches:
            if len(matches) > 1:
                entry.append("duplicate")
                continue
            window = dict(enumerate(diff, -mid))
            entry.extend(measure(window, frames, entry[4] == "short"))
    return [tests[key] for key in sorted(tests)]


def evaluate(records, tag):
    bins = defaultdict(list)
    for row in records:
        if row[5] == "valid" and row[4] == tag:
            bins[row[0]].append(row)
    ids = [i for i in bins if len(bins[i]) > 1]
    rec = {i: bins[i][0][3] for i in ids}
    reports = {}
    for i in ids:
        reports[i] = {}
        for arm in bins[i][0][-1]:
            samples = [m[-1][arm] for m in bins[i]]
            stats = Counter(m[5] for m in samples)
            needed = len(samples) // 2 + 1
            stats["anchors"] = len(samples)
            stats["codas"] = 1
            stats["readable"] = int(sum(m[5] != "missing" for m in samples) >= 2)
            for char, key in [("+", "positive"), ("-", "negative")]:
                if stats[char] >= needed:
                    stats[key] = stats["witness"] = 1
                if sum(m[5] == char and m[4] for m in samples) >= needed:
                    stats["strong"] = 1
                if stats["r" + char] >= needed:
                    stats["reverse"] = 1
            reports[i][arm] = stats

    def add(selection):
        names = ["recorded"] if tag == "ordinary" else ["early", "late", "fixed", "shifted", "recorded"]
        result = {arm: Counter() for arm in names}
        for i in selection:
            for name, tally in reports[i].items():
                result[name] += tally
        return result

    sectors = set(rec.values())
    return {
        "total": add(ids),
        "singletons": len(bins) - len(ids),
        "by_rec": {r: add(i for i in ids if rec[i] == r) for r in sectors},
        "drop_line": {k: add(i for i in ids if i != k) for k in ids},
        "drop_rec": {r: add(i for i in ids if rec[i] != r) for r in sectors},
    }


def verdict(table):
    arms = table["total"]
    normal = arms["recorded"]
    n = normal["codas"]
    if (
        n < 6
        or len(table["by_rec"]) < 2
        or normal["readable"] < (n + 1) // 2
        or arms["fixed"]["witness"] > n // 10
        or arms["shifted"]["positive"] < (4 * n + 4) // 5
    ):
        return "inconclusive"
    good = normal["strong"] >= 1 and normal["witness"] >= 2
    for view in [arms] + list(table["drop_rec"].values()):
        x = view["recorded"]
        good &= all(
            x["witness"] > count
            for count in (x["reverse"], view["early"]["witness"], view["late"]["witness"])
        )
    return "recurs" if good else "failed"


if __name__ == "__main__":
    cases = rebuild(inventory())
    obj = {
        "short": evaluate(cases, "short"),
        "ordinary": evaluate(cases, "ordinary"),
        "cases": cases,
        "flow": Counter(x[5] for x in cases),
    }
    obj["decision"] = verdict(obj["short"])
    print(json.dumps(obj, separators=(",", ":"), sort_keys=True))
