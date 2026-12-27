"""Independent recount of the paired-effort starts. See plan.md.

Usage: python3 -I experiments/paired-effort/check.py S19A.csv S06_DIR
No shared code with score.py. NumPy is used only for the frozen seed draws.
"""
import csv
import hashlib
import math
import os
import sys

import numpy
import scipy.io

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FILES = {
    "sw119a": ("sw14_119aprh10.mat", "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48", 697, 33363),
    "sw119b": ("sw14_119bprh10.mat", "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e", 0, 31572),
    "sw078a": ("sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c", 0, 35538),
    "sw078c": ("sw15_078cprh10.mat", "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704", 0, 36143),
    "sw090a": ("sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371", 0, 36851),
    "sw090b": ("sw15_090bprh10.mat", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8", 0, 32423),
    "sw091a": ("sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e", 0, 31504),
    "sw091b": ("sw15_091bprh10.mat", "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853", 5373, 29500),
}
STOP = {"sw078a": 35570, "sw090b": 32455, "sw119a": 33440, "sw119b": 31590, "sw078c": 16346}
PAIRS = [
    ("2014-04-29", "sw119a", "sw119b", -1870.161),
    ("2015-03-19", "sw078a", "sw078c", -2466.838),
    ("2015-03-31", "sw090a", "sw090b", -1449.715),
    ("2015-04-01", "sw091a", "sw091b", -2000.202),
]


def digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def mark(text):
    s = (text or "").strip()
    return s[0] if s else ""


def gaps(row):
    n = num(row.get("nClicks"))
    if n is None or n < 3:
        return None
    n = int(n)
    out = []
    for i in range(1, n):
        g = num(row.get("ICI%d" % i))
        if g is None:
            return None
        out.append(g)
    return n, out


def same_gaps(a, b):
    return a is not None and b is not None and a[0] == b[0] and all(abs(x - y) <= 0.002 for x, y in zip(a[1], b[1]))


def to_other(t, src, x, y, off):
    return t - off if src == y else t + off


class Whale:
    def __init__(self, folder, tag):
        name, want, on, off = FILES[tag]
        path = os.path.join(folder, name)
        if digest(path) != want:
            sys.exit("unexpected S06 version " + name)
        raw = scipy.io.loadmat(path, variable_names=["p", "Aw", "fs"])
        fs = float(raw["fs"].reshape(-1)[0])
        p = [float(v) for v in raw["p"].reshape(-1)]
        acc = raw["Aw"].tolist()
        if fs != 10:
            sys.exit("fs")
        if tag == "sw078c":
            p, acc = p[: int(16346 * fs)], acc[: int(16346 * fs)]
        self.n = int(len(p) / fs) - 1
        fine = [min(int(round(i * fs / 5.0)), len(p) - 1) for i in range(self.n * 5 + 1)]
        step = [math.dist(acc[fine[i]], acc[fine[i + 1]]) for i in range(self.n * 5)]
        self.effort = [sum(step[s * 5:(s + 1) * 5]) / 5.0 for s in range(self.n)]
        self.depth = [p[fine[5 * s]] for s in range(self.n)]
        if tag in STOP:
            off = min(off, STOP[tag])
        self.on, self.off = on, off
        self.calls = []

    def finish(self):
        n = self.n
        last = [None] * n
        latest = None
        ends = sorted(c["end"] for c in self.calls)
        k = 0
        for t in range(n):
            while k < len(ends) and math.ceil(ends[k]) <= t:
                latest = ends[k]
                k += 1
            last[t] = latest
        self.since = [None if last[t] is None else t - last[t] for t in range(n)]
        busy = [False] * n
        for c in self.calls:
            for t in range(max(0, math.ceil(c["start"])), min(n, math.ceil(c["end"]))):
                busy[t] = True
        bad = [0]
        for t in range(n):
            bad.append(bad[-1] + (1 if self.depth[t] < 2 or not math.isfinite(self.effort[t]) else 0))
        under = [False] * n
        for t in range(17, n - 36):
            under[t] = bad[t + 34] == bad[t - 17]
        self.under, self.busy = under, busy
        own = []
        for t in range(n):
            lo, hi = max(t - 10, 0), t + 35
            own.append(sum(1 for c in self.calls if c["foc"] == "1" and lo <= int(c["start"]) < hi))
        self.quiet = []
        for t in range(n):
            if not (self.on <= t < self.off):
                continue
            if under[t] and self.since[t] is not None and self.since[t] >= 10 and not busy[t] and own[t] == 0:
                self.quiet.append(t)

    def change(self, a, e):
        if a < 17 or e + 33 > self.n:
            return None
        after = sum(self.effort[e + 1:e + 33]) / 32.0
        before = sum(self.effort[a - 17:a - 1]) / 16.0
        if after > 0 and before > 0:
            return math.log(after) - math.log(before)
        return None

    def around(self, a):
        out = []
        if a < 0 or a >= self.n or self.since[a] is None or self.since[a] <= 0:
            return out
        for t in self.quiet:
            if abs(t - a) <= 300 and abs(t - a) > 40:
                if abs(self.depth[t] - self.depth[a]) <= 100 and abs(math.log(self.since[t] / self.since[a])) <= math.log(2):
                    out.append(t)
        return out

    def covered(self, t0, t1):
        return t0 >= self.on and t1 < self.off and t0 >= 0 and t1 < self.n


def rank(v, others):
    less = sum(1 for x in others if x < v)
    leq = sum(1 for x in others if x <= v)
    return (less + leq) / 2.0 / len(others) - 0.5


def listed_break(whale, start, skip):
    for i, c in enumerate(whale.calls):
        if i in skip:
            continue
        if c["start"] <= start and c["end"] > start - 10:
            return True
    return False


def listener_called(whale, start, end):
    for c in whale.calls:
        if c["foc"] in ("1", "") and start - 10 < c["start"] < end + 34:
            return True
    return False


def load(table, folder):
    if digest(table) != S19A:
        sys.exit("unexpected S19A version")
    whales = {tag: Whale(folder, tag) for tag in FILES}
    for row in csv.DictReader(open(table, newline="")):
        tag = row["Tag"]
        if tag not in whales:
            continue
        a, d = num(row["TsTo"]), num(row["Duration"])
        if a is None or d is None:
            continue
        if not (0 <= a < whales[tag].n):
            continue
        whales[tag].calls.append({
            "start": a, "end": a + d, "foc": mark(row.get("Focal")), "ici": gaps(row),
        })
    for w in whales.values():
        w.calls.sort(key=lambda c: c["start"])
        w.finish()
    return whales


def disputed(whales, x, y, off):
    bad = {x: set(), y: set()}
    fx = [(i, c) for i, c in enumerate(whales[x].calls) if c["foc"] == "1"]
    fy = [(i, c) for i, c in enumerate(whales[y].calls) if c["foc"] == "1"]
    for i, c in fx:
        mapped = to_other(c["start"], x, x, y, off)
        for j, d in fy:
            if 0 <= d["start"] - mapped <= 1.0 and same_gaps(c["ici"], d["ici"]):
                bad[x].add(i)
                bad[y].add(j)
    for j, d in fy:
        mapped = to_other(d["start"], y, x, y, off)
        for i, c in fx:
            if 0 <= c["start"] - mapped <= 1.0 and same_gaps(c["ici"], d["ici"]):
                bad[x].add(i)
                bad[y].add(j)
    return bad


def copies(listener, cue, mapped):
    return {i for i, c in enumerate(listener.calls) if abs(c["start"] - mapped) <= 1.0 and same_gaps(c["ici"], cue["ici"])}


def score_pair(L, C, aL, eL, aC, eC, rawL, rawC_start, rawC_end, rawL_end):
    if not (L.covered(rawL - 17, rawL + 34) and C.covered(rawC_start - 17, rawC_end + 34)):
        return None
    if aL < 30 or eL > L.n - 40 or aC < 30 or eC > C.n - 40:
        return None
    if L.since[aL] is None or C.since[aC] is None or L.since[aL] < 10 or C.since[aC] < 10:
        return None
    if not (L.under[aL] and L.under[eL] and C.under[aC] and C.under[eC]):
        return None
    chL, chC = L.change(aL, eL), C.change(aC, eC)
    if chL is None or chC is None:
        return None
    qL, qC = L.around(aL), C.around(aC)
    if len(qL) < 15 or len(qC) < 15:
        return None
    oL = [L.change(t, t) for t in qL]
    oC = [C.change(t, t) for t in qC]
    if any(v is None for v in oL + oC):
        return None
    return rank(chL, oL), rank(chC, oC), [rank(v, oL) for v in oL]


def collect(whales):
    starts = []
    for date, x, y, off in PAIRS:
        bad = disputed(whales, x, y, off)
        for Cname, Lname in ((x, y), (y, x)):
            C, L = whales[Cname], whales[Lname]
            last = -1e9
            cues = [(c["start"], i, c) for i, c in enumerate(C.calls) if c["foc"] == "1"]
            cues.sort()
            for start, i, cue in cues:
                if i in bad[Cname]:
                    continue
                end = cue["end"]
                mapped = to_other(start, Cname, x, y, off)
                mapped_end = to_other(end, Cname, x, y, off)
                aC, eC = int(start), int(math.ceil(end))
                aL, eL = int(mapped), int(math.ceil(mapped_end))
                if listed_break(C, start, {i}):
                    continue
                if listed_break(L, mapped, copies(L, cue, mapped)):
                    continue
                if listener_called(L, mapped, mapped_end):
                    continue
                if aC < 0 or eC >= C.n or aL < 0 or eL >= L.n:
                    continue
                got = score_pair(L, C, aL, eL, aC, eC, mapped, start, end, mapped_end)
                if got is None or start - last < 60:
                    continue
                last = start
                starts.append((date, Lname, Cname, start, got[0], got[1], got[2]))
    return starts


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    starts = collect(load(*sys.argv[1:3]))
    restricted = [s for s in starts if s[5] <= 0]
    print("recount scored", len(starts), "restricted", len(restricted))
    for s in starts:
        print("recount", s[0], s[1], s[2], "%.3f" % s[3], "%+.3f" % s[4], "%+.3f" % s[5])
    print("recount R_L %+.3f  R_C %+.3f  R_quiet %+.3f" % (
        mean([s[4] for s in starts]),
        mean([s[5] for s in starts]),
        mean([s[4] for s in restricted]),
    ))
    rng = numpy.random.default_rng(20261223)
    if starts:
        real = mean([s[4] for s in starts])
        null = numpy.zeros(10000)
        for s in starts:
            null += rng.choice(s[6], 10000)
        null /= len(starts)
        print("recount p_L", (1 + numpy.sum(numpy.abs(null) >= abs(real))) / 10001)
    if restricted:
        real = mean([s[4] for s in restricted])
        null = numpy.zeros(10000)
        for s in restricted:
            null += rng.choice(s[6], 10000)
        null /= len(restricted)
        print("recount p_quiet", (1 + numpy.sum(numpy.abs(null) >= abs(real))) / 10001)


if __name__ == "__main__":
    main()
