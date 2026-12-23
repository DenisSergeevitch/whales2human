"""Screen the #348 roster for recoverable stereo examples. No downloads."""
import argparse
import csv
import hashlib
import json
import sys
import wave
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from math import log10
from pathlib import Path
from statistics import median, pstdev

HERE = Path(__file__).parent
FS, S = 120000, 10**9
DEV = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
LOCAL = {1205, 1219, 1226, 1266, 1278, 1302, 1413}
PIN = {
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "sha": "16dd0636f179672581261743da1467e4d50fbd73b7ac1e902bf4d6f0f42b94c7",
    "index": "174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0",
}


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check {path.name}")


def table(path, name):
    check(path, PIN[name])
    with path.open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)


def ticks(value):
    return round(Decimal(value)*S)


def frames(t):
    return round(Decimal(t)*FS/S)


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    focal: bool
    number: str
    role: str
    start: int
    n: int
    gaps: tuple
    pulses: tuple

    @property
    def relative(self):
        return tuple(accumulate(self.gaps, initial=0))

    def intact(self):
        return self.n >= 5 and len(self.gaps) == self.n-1 and min(self.gaps) > 0


def read(path, name):
    for i, r in enumerate(table(path, name), 2):
        tag = r["REC"][2:6]
        if tag in DEV:
            n = int(r["nClicks"])
            g = tuple(ticks(r[f"ICI{k}"] or 0) for k in range(1, n) if f"ICI{k}" in r)
            ip = tuple(float(r.get(f"IPI{k}") or 0) for k in range(1, n+1))
            yield Call(i, tag, r.get("Focal") == "1.0", r.get("codaNUM2018", "-"),
                       r["Whale"], ticks(r["TsTo"]), n, g, ip)


def opening(g):
    j = int(g[1] > g[0])
    fast = g[j+1:j+7] if g[j] >= S//10 else g[:6]
    return min(g[:8]) >= 15000000 and max(g[:2]) <= 230000000 and 3e7 <= median(fast) <= 6e7


def validity(c, k):
    if not all(0 < x < 20 for x in c.pulses):
        return "missing"
    reg = c.pulses[:k]
    center = median(reg)
    if any(abs(x/center-1) > .15 for x in reg):
        return "outlier"
    if pstdev(reg) > (.1 if c.focal else .05):
        return "spread"
    return "valid"


def events(calls):
    flow, seen, roster = Counter(), defaultdict(list), {}
    for c in sorted(calls, key=lambda x: (not x.focal, x.line)):
        if c.n < 9 or c.n > 41:
            flow["short" if c.n < 9 else "truncated"] += 1
            continue
        g = tuple(round(v, -2) for v in c.gaps)
        if not (opening(c.gaps) and opening(g)):
            flow["opening"] += 1
            continue
        k = next((i for i in range(8, c.n) if g[i-1] >= S//10), None)
        if k is None:
            flow["never"] += 1
            continue
        views = seen[c.tag[:3], c.n]
        if any(c.tag != tag and all(abs(x-y) < 2000000 for x, y in zip(g, gaps))
               for tag, gaps in views):
            flow["duplicate"] += 1
            print("duplicate", c.line, c.tag)
            continue
        views.append((c.tag, g))
        why = validity(c, k)
        roster[c.line] = (c, k, why)
        flow["kept"] += 1
    totals = Counter((c.tag[:3], int(c.focal), why) for c, k, why in roster.values())
    print("flow", len(calls), *sorted(flow.items()))
    for key, n in sorted(totals.items()):
        print("day", *key, n)
    for f in (True, False):
        group = [v for v in roster.values() if v[0].focal == f]
        print("status", int(f), len(group), sum(w == "valid" for c, k, w in group))
    return dict(sorted(roster.items()))


def inventory(path):
    f = HERE / "lead-runs/clips.sha256"
    check(f, PIN["sha"])
    hashes = {int(Path(p).stem): h for h, p in (l.split() for l in f.read_text().splitlines())}
    meta = json.loads(path.read_text())
    if isinstance(meta, dict):
        if meta["sha"] != "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be":
            raise ValueError("Check S07 revision")
        meta = meta["siblings"]
    sizes = {}
    names = {f"{i}.wav": i for i in hashes}
    for r in meta:
        i = names.get(r["rfilename"])
        if not i:
            continue
        n = r["size"]
        if (i in sizes or r["lfs"]["sha256"] != hashes[i] or n != r["lfs"]["size"]
                or not isinstance(n, int) or n <= 44 or n % 4):
            raise ValueError(f"Check {i} metadata")
        sizes[i] = n
    if sizes.keys() != hashes.keys():
        raise ValueError("Incomplete inventory")
    return sizes, hashes


def placements(sizes, s01):
    positions = {}
    for row in table(HERE / "recipient/wham.csv", "index"):
        i = int(row["clip"])
        a, b = map(ticks, (row["start_s"], row["end_s"]))
        anchor = row["timing_anchor"]
        if 4*frames(b-a)+44 != sizes[i]:
            raise ValueError(f"Check length {i}")
        if anchor:
            c = s01[int(anchor)]
            if c.tag != row["tag"] or abs(c.start-a-S//2) > 1000000:
                raise ValueError(f"Check anchor {i}")
        positions[i] = (row["tag"], a, b, row["spectral_ids"].split(), anchor or "-")
    return positions


def options(calls, sizes, index, roster):
    by_length = defaultdict(list)
    for i, size in sizes.items():
        by_length[(size-44)//4].append(i)
    whole, partial = defaultdict(dict), defaultdict(list)
    for c in calls:
        if not c.intact():
            continue
        span = sum(c.gaps)
        for offset in range(-2, 3):
            for i in by_length[frames(S+span)+offset]:
                whole[c.line][i] = (2, S//2, offset)
        for i, (tag, a, b, ids, anchor) in index.items():
            if tag != c.tag or c.start+span < a or c.start >= b:
                continue
            if a+5000000 <= c.start and c.start+span+5000000 <= b:
                old = whole[c.line].get(i)
                if old and abs(c.start-a-S//2) > 1000000:
                    print("disagree", c.line, i)
                    del whole[c.line][i]
                else:
                    whole[c.line][i] = (int(c.number not in ids), c.start-a, old[2] if old else "-")
            elif c.line in roster:
                partial[c.line].append(i)
    return whole, partial


def choose(roster, sizes, whole, partial):
    files = set(LOCAL)
    order = []
    for line, (c, k, why) in roster.items():
        print("event", line, c.tag, int(c.focal), c.number, c.n, k, why, int(c.intact()),
              ",".join(map(str, sorted(partial[line]))) or "-")
        for i, (kind, start, error) in sorted(whole[line].items()):
            print("link", line, i, kind, start, error)
            order.append((int(why != "valid")*2 + int(why == "valid" and not c.focal),
                          kind, line, i))
    remaining = 12000000 - sum(sizes[i] for i in files)
    for _, _, line, i in sorted(order):
        if files.isdisjoint(whole[line]) and sizes[i] <= remaining:
            remaining -= sizes[i]
            files.add(i)
            print("fetch", i, sizes[i], line)
    print("files", *sorted(files), "spare", remaining)
    return files


def pcm(path, n, digest):
    check(path, digest)
    with wave.open(str(path), "rb") as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth(), f.getnframes()*4+44) != (FS, 2, 2, n):
            raise ValueError(f"Check header: {path.name}")
        values = array("h", f.readframes(f.getnframes()))
    if sys.byteorder != "little":
        values.byteswap()
    return values[::2], values[1::2]


def differences(channels):
    pair = []
    for channel in channels:
        signal = [0] + [abs(b-a) for a, b in pairwise(channel)]
        pair.append((signal, 8*median(signal[1:])))
    return pair


def peaks(signal, times):
    radius = FS//1000
    selected = []
    for t in times:
        pos = frames(t)
        if pos-radius < 1 or pos+radius >= len(signal):
            return None
        selected.append(max(range(pos-radius, pos+radius+1), key=signal.__getitem__))
    return selected


def detect(signal, cutoff, times):
    selected = peaks(signal, times)
    if selected is None:
        return False, "outside"
    residuals = [p-frames(t) for p, t in zip(selected, times)]
    above = [signal[p] >= cutoff > 0 for p in selected]
    span = max(residuals)-min(residuals)
    return all(above) and span <= FS//1000, f"{sum(above)}/{span}"


def reverse(times):
    return [times[0]+times[-1]-t for t in reversed(times)]


def timing(data, c, start):
    times = [start+t for t in c.relative]
    tests = [[t+ms*1000000 for t in times] for ms in (0, -50, -25, 25, 50)]
    tests.append(reverse(times))
    passed, summary = [], []
    for test in tests:
        checks = [detect(signal, cutoff, test) for signal, cutoff in data]
        passed.append(all(ok for ok, _ in checks))
        summary.append(",".join(msg for _, msg in checks))
    return passed[0] and not any(passed[1:]), "".join(str(int(x)) for x in passed), summary


def recover(d, files, sizes, hashes, index, s01, calls, whole, roster):
    other, _ = options(s01.values(), sizes, index, {})
    jobs = defaultdict(list)
    for label, rows, links in (("S01", s01.values(), other), ("S19A", calls, whole)):
        for c in rows:
            for i, (_, start, _) in links[c.line].items():
                if i in files:
                    jobs[i].append((label, c, start))
    control, held, links = False, {}, defaultdict(set)
    for i in sorted(files):
        data = differences(pcm(d / f"{i}.wav", sizes[i], hashes[i]))
        for label, c, start in jobs[i]:
            passed, flags, summary = timing(data, c, start)
            print("test", i, label, c.line, c.n, start, flags, *summary)
            if (i, label, c.line) == (1219, "S01", 28):
                control = passed
            if passed:
                # The two tables can describe the very same marks.
                links[i].add((c.tag, c.start, c.gaps))
                if label == "S19A" and c.line in roster:
                    held[c.line, i] = start
    recovered = {}
    for line, i in sorted(held):
        c, k, why = roster[line]
        unique = len(links[i]) == 1 and sum(j == line for j, _ in held) == 1
        print("candidate", line, i, c.n, c.n-k, int(unique), len(links[i]))
        if unique and c.focal and why == "valid":
            recovered[line] = (i, held[line, i])
    print("control", int(control), "unique", len(recovered), "accepted", len(recovered) if control else 0)
    return recovered, control


def shift_check(i, data, c, start):
    hits = []
    for ms in range(-450, 451):
        if abs(ms) < 5:
            continue
        ts = [start+t+ms*1000000 for t in c.relative]
        if all(detect(x, cut, ts)[0] for x, cut in data):
            hits.append(ms)
    print("shift", i, c.line, len(hits), *hits)


def signature(i, channels, data, row, start, rivals):
    values, clean = [], True
    for j, t in enumerate(row.relative, 1):
        center = frames(start+t)
        lo, hi = center-FS//1000, center+FS//1000+1
        windows = [x[lo:hi] for x, _ in data]
        lag = windows[1].index(max(windows[1])) - windows[0].index(max(windows[0]))
        power = [sum(v*v for v in x) for x in windows]
        balance = 10*log10(power[1]/power[0]) if min(power) else None
        weak = not all(max(w) >= cut > 0 for w, (_, cut) in zip(windows, data))
        rail = any(v in (-32768, 32767) for x in channels for v in x[lo-1:hi])
        delta = min((abs(row.start+t-r) for r in rivals), default=None)
        print("mark", i, row.line, j, f"{balance:.8f}" if balance is not None else "-",
              lag, int(weak), int(rail), delta if delta is not None else "-")
        clean &= not (rail or weak or balance is None)
        if balance is not None:
            values.append((balance, lag))
        else:
            values.append(None)
    return values, clean


def score(i, label, core, group):
    def center(xs):
        return tuple(map(median, zip(*(x for x in xs if x is not None))))
    ref = center(core)
    dev = [(abs(x[0]-ref[0]), abs(x[1]-ref[1])) for x in group if x and ref]
    if not dev:
        print("score", i, label, 0)
        return None
    value = median(a/3+b for a, b in dev)
    print("score", i, label, len(dev), *(f"{x:.8f}" for x in (*center(dev), value)))
    return value


def projected(calls, c, a, length):
    b = a+round(Decimal(length)*S/FS)
    return [r for r in calls if r.tag == c.tag and r.role != c.role and r.n >= 4
            and len(r.gaps) == r.n-1 and min(r.gaps) > 0 and a+5000000 <= r.start
            and r.start+sum(r.gaps)+5000000 <= b]


def contrast(i, channels, data, c, k, start, calls):
    a = c.start-start
    rivals = projected(calls, c, a, len(channels[0]))
    marks = [r.start+t for r in rivals for t in r.relative]
    own = [c.start+t for t in c.relative]
    values, clean = signature(i, channels, data, c, start, marks)
    m = c.n-k
    core = values[:k-m]
    regular = score(i, "placebo", core, values[k-m:k])
    tail = score(i, "tail", core, values[k:])
    for r in rivals:
        ok, flags, summary = timing(data, r, r.start-a)
        print("contrast", i, r.line, flags, *summary)
        other, good = signature(i, channels, data, r, r.start-a, own)
        rival = score(i, r.line, core, other)
        distance = min(abs(t-r.start-x) for t in own for x in r.relative)
        eligible = clean and ok and good and distance > 2000000
        print("pair", i, r.line, distance, int(eligible), int(eligible and distance > 40000000),
              int(rival > regular) if eligible else "-", int(tail >= rival) if eligible else "-")


def diagnostic(d, files, sizes, hashes, s01, calls, roster, provisional):
    # Conditional on the seven provisional links. Never override the control failure.
    by_file = {i: (line, start) for line, (i, start) in provisional.items()}
    for i in sorted(files):
        channels = pcm(d / f"{i}.wav", sizes[i], hashes[i])
        cut = 13*FS//10
        if len(channels[0]) < cut:
            raise ValueError(f"Short prefix {i}")
        prefix = differences([x[:cut] for x in channels])
        hits, skipped = [], []
        for line, (c, _, _) in roster.items():
            if not c.intact():
                continue
            ts = [S//2+t for t in c.relative[:9]]
            if frames(ts[-1])+FS//1000 >= cut:
                skipped.append(line)
            elif all(detect(x, floor, ts)[0] for x, floor in prefix):
                hits.append(line)
        print("prefix", i, len(hits), *hits, "outside", *skipped)
        if i == 1219:
            shift_check(i, differences(channels), s01[28], S//2)
        if i in by_file:
            line, start = by_file[i]
            c, k, _ = roster[line]
            data = differences(channels)
            shift_check(i, data, c, start)
            contrast(i, channels, data, c, k, start, calls)


def compare_peaks(i, data, c, start, group):
    times = [start+t for t in c.relative]
    decoy = [t+25000000 for t in times] if group == "shift" else reverse(times)
    delta = [frames(b)-frames(a) for a, b in zip(times, decoy)]
    flags = timing(data, c, start)[1]
    print("centers", i, group, c.line, flags, *delta)
    for channel, (x, _) in enumerate(data, 1):
        a, b = peaks(x, times), peaks(x, decoy)
        if a is None or b is None:
            raise ValueError(f"Outside clip {i}, line {c.line}")
        same = [p == q for p, q in zip(a, b)]
        print("reuse", i, c.line, channel, len(a), sum(same), sum(same[1:-1]),
              ",".join(map(str, a)), ",".join(map(str, b)))


def layouts(calls):
    # One recorder per date. Count timing feasibility, without audio or thresholds on level.
    tags = "106a 114b 119a 061b 078a 085a 090a".split()
    counts = {tag: Counter() for tag in tags}
    for c in calls:
        if c.tag not in counts:
            continue
        row = counts[c.tag]
        if c.n < 4:
            row["short"] += 1
        elif len(c.gaps) != c.n-1 or min(c.gaps) <= 0:
            row["missing"] += 1
        elif min(c.gaps) < 15000000:
            row["tight"] += 1
        else:
            t = [S//2+x for x in c.relative]
            d = [frames(b)-frames(a) for a, b in zip(t, reverse(t))]
            width = max(d)-min(d)
            group = "four" if c.n == 4 else "long"
            row[group] += 1
            row[group, "perfect"] += width <= FS//1000
            row[group, "possible"] += width <= 2*(FS//1000)
            print("layout", c.line, c.tag, c.n, width)

    def show(label, row):
        print("counts", label, row["short"], row["missing"], row["tight"],
              *(x for g in ("four", "long") for x in
                (row[g], row[g, "perfect"], row[g, "possible"])))

    total = sum(counts.values(), Counter())
    show("all", total)
    for tag, row in counts.items():
        show(tag, row)
        show("omit-"+tag, total-row)


def main(args):
    d = args.data
    path = d / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    if not path.exists():
        path = d / "S14" / path.name
    calls = list(read(path, "S19A"))
    s01 = {c.line: c for c in read(d / "S01/sperm-whale-dialogues.csv", "S01")}
    sizes, hashes = inventory(d / "S07-metadata-a2e5d6d.json")
    index = placements(sizes, s01)
    print("inputs", len(sizes), len(index), len(s01), len(calls))
    roster = events(calls)
    whole, partial = options(calls, sizes, index, roster)
    files = choose(roster, sizes, whole, partial)
    if args.audio or args.contrast or args.reversal:
        provisional, _ = recover(d / "S07", files, sizes, hashes, index, s01, calls, whole, roster)
        if args.contrast:
            diagnostic(d / "S07", files, sizes, hashes, s01, calls, roster, provisional)
        if args.reversal:
            for line, (i, start) in provisional.items():
                channels = pcm(d / f"S07/{i}.wav", sizes[i], hashes[i])
                data = differences(channels)
                c = roster[line][0]
                compare_peaks(i, data, c, start, "focal")
                a = c.start-start
                for r in projected(calls, c, a, len(channels[0])):
                    compare_peaks(i, data, r, r.start-a, "other")
            control = differences(pcm(d / "S07/1219.wav", sizes[1219], hashes[1219]))
            compare_peaks(1219, control, s01[28], S//2, "shift")
            layouts(calls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--contrast", action="store_true", help="Include conditional diagnostics")
    parser.add_argument("--reversal", action="store_true", help="Trace decoy peaks and timing bounds")
    main(parser.parse_args())
