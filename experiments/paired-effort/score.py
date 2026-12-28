"""Paired T-1493 effort after a companion Focal coda. See plan.md.

Usage: python3 -I experiments/paired-effort/score.py S19A.csv S06_DIR
Needs NumPy and SciPy.
"""
import csv
import hashlib
import math
import pathlib
import sys

import numpy as np
import scipy.io

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HASHES = {
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
ON = {
    "sw119a": (697, 33363), "sw119b": (0, 31572), "sw078a": (0, 35538), "sw078c": (0, 36143),
    "sw090a": (0, 36851), "sw090b": (0, 32423), "sw091a": (0, 31504), "sw091b": (5373, 29500),
}
RELEASE = {"sw078a": 35600, "sw090b": 32485, "sw119a": 33470, "sw119b": 31620}
FILE = {
    "sw119a": "sw14_119aprh10.mat", "sw119b": "sw14_119bprh10.mat",
    "sw078a": "sw15_078aprh10.mat", "sw078c": "sw15_078cprh10.mat",
    "sw090a": "sw15_090aprh10.mat", "sw090b": "sw15_090bprh10.mat",
    "sw091a": "sw15_091aprh10.mat", "sw091b": "sw15_091bprh10.mat",
}
PAIRS = [
    ("2014-04-29", "sw119a", "sw119b", -1870.161),
    ("2015-03-19", "sw078a", "sw078c", -2466.838),
    ("2015-03-31", "sw090a", "sw090b", -1449.715),
    ("2015-04-01", "sw091a", "sw091b", -2000.202),
]
SEED = 20261223


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def finite(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def focal_char(text):
    s = (text or "").strip()
    return s[:1] if s else ""


def cut_of(tag):
    on, off = ON[tag]
    if tag in RELEASE:
        off = min(off, RELEASE[tag] - 30)
    if tag == "sw078c":
        off = min(off, 16346)
    return on, off


def ici_of(row):
    n = finite(row.get("nClicks"))
    if n is None or n < 3:
        return None
    n = int(n)
    gaps = []
    for i in range(1, n):
        g = finite(row.get(f"ICI{i}"))
        if g is None:
            return None
        gaps.append(g)
    return n, gaps


class Tag:
    def __init__(self, path, rows, tag):
        if sha256(path) != HASHES[pathlib.Path(path).name]:
            sys.exit(f"unexpected S06 version {path}")
        m = scipy.io.loadmat(path, variable_names=["p", "Aw", "fs"])
        fs, p, aw = float(m["fs"].squeeze()), m["p"].ravel(), m["Aw"]
        if fs != 10:
            sys.exit(f"fs is not 10 for {tag}")
        if tag == "sw078c":
            stop = int(16346 * fs)
            p, aw = p[:stop], aw[:stop]
        self.tag = tag
        self.n = n = int(len(p) / fs) - 1
        fine = np.minimum(np.round(np.arange(n * 5 + 1) * fs / 5).astype(int), len(p) - 1)
        self.effort = np.linalg.norm(np.diff(aw[fine], axis=0), axis=1).reshape(n, 5).mean(1)
        self.depth = p[fine[::5]]
        listed = []
        for r in rows:
            a, d = finite(r["TsTo"]), finite(r["Duration"])
            if a is None or d is None:
                continue
            listed.append({
                "start": a, "end": a + d, "focal": focal_char(r.get("Focal")),
                "ici": ici_of(r), "row": r,
            })
        listed.sort(key=lambda c: c["start"])
        listed = [c for c in listed if 0 <= c["start"] < n]
        self.calls = listed
        self.on = np.array([c["start"] for c in listed], float)
        self.off = np.array([c["end"] for c in listed], float)
        last = np.full(n, np.nan)
        for end in np.sort(self.off) if len(self.off) else []:
            last[min(n, int(np.ceil(end))):] = end
        self.since = np.arange(n) - last
        self.busy = np.zeros(n, bool)
        for a, e in zip(self.on, self.off):
            self.busy[int(np.ceil(a)):int(np.ceil(e))] = True
        bad = np.r_[0, np.cumsum((self.depth[:n] < 2) | ~np.isfinite(self.effort))]
        t = np.arange(17, n - 36)
        self.under = np.zeros(n, bool)
        self.under[t] = bad[t + 34] == bad[t - 17]
        mine = np.zeros(n + 60)
        blank = np.zeros(n + 60)
        for c in listed:
            if c["focal"] == "1":
                mine[int(c["start"])] += 1
            elif c["focal"] == "":
                blank[int(c["start"])] += 1
        cm = np.r_[0, np.cumsum(mine)]
        cb = np.r_[0, np.cumsum(blank)]
        idx = np.arange(n)
        self.mine = cm[idx + 35] - cm[np.maximum(idx - 10, 0)]
        self.blank = cb[idx + 35] - cb[np.maximum(idx - 10, 0)]
        self.sum = np.r_[0, np.cumsum(np.nan_to_num(self.effort))]
        self.cut = cut_of(tag)
        usable = self.under & (self.since >= 10) & ~self.busy & (self.mine == 0)
        on, off = self.cut
        tt = np.arange(n)
        usable &= (tt >= on) & (tt < off)
        self.q = np.flatnonzero(usable)

    def change(self, a, b):
        a, b = int(a), int(b)
        if a < 17 or b + 33 > self.n:
            return None
        after = (self.sum[b + 33] - self.sum[b + 1]) / 32
        before = (self.sum[a - 1] - self.sum[a - 17]) / 16
        if not (after > 0 and before > 0 and math.isfinite(after) and math.isfinite(before)):
            return None
        return math.log(after) - math.log(before)

    def around(self, a):
        a = int(a)
        q = self.q[np.searchsorted(self.q, a - 300):np.searchsorted(self.q, a + 301)]
        if a < 0 or a >= self.n or not np.isfinite(self.since[a]) or self.since[a] <= 0:
            return q[:0]
        ok = (
            (np.abs(q - a) > 40)
            & (np.abs(self.depth[q] - self.depth[a]) <= 100)
            & (np.abs(np.log(self.since[q] / self.since[a])) <= np.log(2))
        )
        return q[ok]

    def covers_on(self, t0, t1):
        on, off = self.cut
        return t0 >= on and t1 < off and t0 >= 0 and t1 < self.n


def rank_of(v, others):
    s = np.sort(np.asarray(others, float))
    return (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right")) / 2 / len(s) - 0.5


def map_time(t, src, x, y, offset):
    return t - offset if src == y else t + offset


def ici_same(a, b):
    if a is None or b is None or a[0] != b[0]:
        return False
    return all(abs(x - y) <= 0.002 for x, y in zip(a[1], b[1]))


def disputed_ids(tags, x, y, offset):
    bad = {x: set(), y: set()}
    fx = [(i, c) for i, c in enumerate(tags[x].calls) if c["focal"] == "1"]
    fy = [(i, c) for i, c in enumerate(tags[y].calls) if c["focal"] == "1"]
    for i, c in fx:
        mapped = map_time(c["start"], x, x, y, offset)
        for j, d in fy:
            lag = d["start"] - mapped
            if 0 <= lag <= 1.0 and ici_same(c["ici"], d["ici"]):
                bad[x].add(i)
                bad[y].add(j)
    for j, d in fy:
        mapped = map_time(d["start"], y, x, y, offset)
        for i, c in fx:
            lag = c["start"] - mapped
            if 0 <= lag <= 1.0 and ici_same(c["ici"], d["ici"]):
                bad[x].add(i)
                bad[y].add(j)
    return bad


def is_copy(call, cue, mapped):
    return abs(call["start"] - mapped) <= 1.0 and ici_same(call["ici"], cue["ici"])


def other_listed(tag, start, ignore=()):
    ignore = set(ignore)
    for i, c in enumerate(tag.calls):
        if i in ignore:
            continue
        if c["start"] <= start and c["end"] > start - 10:
            return True
    return False


def own_or_blank(tag, start, end):
    for c in tag.calls:
        if c["focal"] in ("1", "") and start - 10 < c["start"] < end + 34:
            return True
    return False


def load(table, folder):
    if sha256(table) != S19A_SHA:
        sys.exit("unexpected S19A version")
    rows = list(csv.DictReader(open(table, newline="")))
    by = {}
    for tag, fname in FILE.items():
        by[tag] = Tag(pathlib.Path(folder) / fname, [r for r in rows if r["Tag"] == tag], tag)
    return by


def score_start(L, C, aL, eL, aC, eC, rawL):
    if not (L.covers_on(rawL - 17, rawL + 34) and C.covers_on(aC - 17, aC + 34)):
        return None
    if aL < 30 or eL > L.n - 40 or aC < 30 or eC > C.n - 40:
        return None
    if not (np.isfinite(L.since[aL]) and L.since[aL] >= 10 and np.isfinite(C.since[aC]) and C.since[aC] >= 10):
        return None
    if not (L.under[aL] and L.under[eL] and C.under[aC] and C.under[eC]):
        return None
    chL, chC = L.change(aL, eL), C.change(aC, eC)
    if chL is None or chC is None:
        return None
    qL, qC = L.around(aL), C.around(aC)
    if len(qL) < 15 or len(qC) < 15:
        return None
    oL = [L.change(int(q), int(q)) for q in qL]
    oC = [C.change(int(q), int(q)) for q in qC]
    if any(v is None for v in oL + oC):
        return None
    dL = float(L.depth[min(aL + 10, L.n - 1)] - L.depth[aL])
    dC = float(C.depth[min(aC + 10, C.n - 1)] - C.depth[aC])
    return {
        "chL": chL, "chC": chC, "oL": oL, "oC": oC,
        "rL": rank_of(chL, oL), "rC": rank_of(chC, oC),
        "qL": [rank_of(v, oL) for v in oL],
        "dL": dL, "dC": dC,
    }


def pre_change(tag, t):
    # 16 s ending 17 s before t, minus the preceding 16 s.
    if t < 49 or t >= tag.n:
        return None
    after = (tag.sum[t - 17] - tag.sum[t - 33]) / 16
    before = (tag.sum[t - 33] - tag.sum[t - 49]) / 16
    if not (after > 0 and before > 0):
        return None
    return math.log(after) - math.log(before)


def pre_rank(L, aL):
    ch = pre_change(L, aL)
    if ch is None:
        return None
    others = [pre_change(L, int(t)) for t in L.around(aL)]
    others = [v for v in others if v is not None]
    if len(others) < 15:
        return None
    return rank_of(ch, others)


def collect(tags, shift=None):
    starts, excl = [], {k: 0 for k in (
        "cues", "disputed", "companion_silence", "listener_silence", "listener_call",
        "cover", "under", "effort", "quiet", "held",
    )}
    own = []
    for date, x, y, offset in PAIRS:
        bad = disputed_ids(tags, x, y, offset)
        for Cname, Lname in ((x, y), (y, x)):
            C, L = tags[Cname], tags[Lname]
            last_kept = -1e9
            cues = []
            for i, cue in enumerate(C.calls):
                if cue["focal"] != "1":
                    continue
                start = cue["start"]
                end = cue["end"]
                if shift is not None:
                    on, off = C.cut
                    length = off - on
                    if length <= 600:
                        continue
                    start = on + ((start - on + shift[Cname]) % length)
                    end = start + (cue["end"] - cue["start"])
                cues.append((start, end, i, cue))
            cues.sort()
            for start, end, i, cue in cues:
                excl["cues"] += 1
                if shift is None and i in bad[Cname]:
                    excl["disputed"] += 1
                    continue
                mapped = map_time(start, Cname, x, y, offset)
                mapped_end = map_time(end, Cname, x, y, offset)
                aC, eC = int(start), int(math.ceil(end))
                aL, eL = int(mapped), int(math.ceil(mapped_end))
                if other_listed(C, start, ignore=() if shift is not None else (i,)):
                    excl["companion_silence"] += 1
                    continue
                copies = [j for j, row in enumerate(L.calls) if is_copy(row, cue, mapped)]
                if other_listed(L, mapped, ignore=copies):
                    excl["listener_silence"] += 1
                    continue
                if own_or_blank(L, mapped, mapped_end):
                    excl["listener_call"] += 1
                    continue
                if not (C.covers_on(start - 17, end + 34) and L.covers_on(mapped - 17, mapped_end + 34)):
                    excl["cover"] += 1
                    continue
                if aC < 0 or eC >= C.n or aL < 0 or eL >= L.n:
                    excl["cover"] += 1
                    continue
                got = score_start(L, C, aL, eL, aC, eC, mapped)
                if got is None:
                    if not (aC >= 30 and eC <= C.n - 40 and aL >= 30 and eL <= L.n - 40
                            and L.under[aL] and L.under[eL] and C.under[aC] and C.under[eC]
                            and np.isfinite(L.since[aL]) and L.since[aL] >= 10
                            and np.isfinite(C.since[aC]) and C.since[aC] >= 10):
                        excl["under"] += 1
                    elif L.change(aL, eL) is None or C.change(aC, eC) is None:
                        excl["effort"] += 1
                    else:
                        excl["quiet"] += 1
                    continue
                if start - last_kept < 60:
                    excl["held"] += 1
                    continue
                last_kept = start
                got.update(date=date, listener=Lname, companion=Cname, aL=aL, eL=eL, aC=aC, start=start)
                got["pre"] = pre_rank(L, aL)
                starts.append(got)
            # own coda on this listener, once per listener
        for Lname, Cname in ((x, y), (y, x)):
            L, C = tags[Lname], tags[Cname]
            last_kept = -1e9
            for i, cue in enumerate(L.calls):
                if cue["focal"] != "1" or i in bad[Lname]:
                    continue
                start, end = cue["start"], cue["end"]
                mapped = map_time(start, Lname, x, y, offset)
                mapped_end = map_time(end, Lname, x, y, offset)
                aL, eL = int(start), int(math.ceil(end))
                aC, eC = int(mapped), int(math.ceil(mapped_end))
                if other_listed(L, start, ignore=(i,)):
                    continue
                if not (L.covers_on(start - 17, end + 34) and C.covers_on(mapped - 17, mapped_end + 34)):
                    continue
                if aL < 0 or eL >= L.n or aC < 0 or eC >= C.n:
                    continue
                got = score_start(L, C, aL, eL, aC, eC, start)
                if got is None or start - last_kept < 60:
                    continue
                last_kept = start
                got.update(date=date, listener=Lname, companion=Cname)
                own.append(got)
    return starts, own, excl


def future_collect(tags):
    out = []
    for date, x, y, offset in PAIRS:
        bad = disputed_ids(tags, x, y, offset)
        for Cname, Lname in ((x, y), (y, x)):
            C, L = tags[Cname], tags[Lname]
            foc = [(i, c) for i, c in enumerate(C.calls) if c["focal"] == "1" and i not in bad[Cname]]
            last_kept = -1e9
            for t in range(30, L.n - 40):
                mapped_cues = []
                for i, c in foc:
                    mt = map_time(c["start"], Cname, x, y, offset)
                    if t < mt <= t + 20:
                        mapped_cues.append((mt, i, c))
                if not mapped_cues:
                    continue
                mapped_cues.sort()
                mt, i, cue = mapped_cues[0]
                if other_listed(L, t):
                    continue
                if own_or_blank(L, t, t):
                    continue
                start_c = map_time(t, Lname, x, y, offset)
                aL, aC = int(t), int(start_c)
                if not (L.covers_on(t - 17, t + 34) and C.covers_on(start_c - 17, start_c + 34)):
                    continue
                if aC < 0 or aC >= C.n:
                    continue
                if other_listed(C, start_c):
                    continue
                got = score_start(L, C, aL, aL, aC, aC, t)
                if got is None or t - last_kept < 60:
                    continue
                last_kept = t
                got.update(date=date, listener=Lname)
                out.append(got)
    return out


def mean(xs):
    return float(np.mean(xs)) if len(xs) else float("nan")


def quiet_p(rows, rng, k=10000):
    if not rows:
        return float("nan"), float("nan")
    real = mean([r["rL"] for r in rows])
    null = np.zeros(k)
    for r in rows:
        null += rng.choice(r["qL"], k)
    null /= len(rows)
    p = (1 + np.sum(np.abs(null) >= abs(real))) / (k + 1)
    return real, float(p)


def support_ok(rows):
    dates = {r["date"] for r in rows}
    quiet = [r for r in rows if r["rC"] <= 0]
    return len(rows) >= 12 and len(dates) >= 3 and len(quiet) >= 8


def verdict_of(rows, p_quiet, p_shift):
    if not support_ok(rows):
        return "inconclusive"
    rL = mean([r["rL"] for r in rows])
    restricted = [r for r in rows if r["rC"] <= 0]
    rQ = mean([r["rL"] for r in restricted])
    by = {}
    for r in rows:
        by.setdefault(r["date"], []).append(r)
    largest = max(by, key=lambda d: len(by[d]))
    drop = [r for r in restricted if r["date"] != largest]
    dates_pos = sum(mean([x["rL"] for x in restricted if x["date"] == d]) > 0 for d in {r["date"] for r in restricted})
    if (rQ >= 0.05 and p_quiet <= 0.05 and p_shift <= 0.05 and drop and mean([r["rL"] for r in drop]) > 0
            and dates_pos >= 3):
        return "listener"
    if rL >= 0.05 and (rQ < 0.05 or p_quiet > 0.05):
        return "shared"
    if rL < 0.05:
        return "failed"
    return "undecided"


def report(starts, own, excl, future, rng):
    print("exclusions", " ".join(f"{k} {v}" for k, v in excl.items()))
    print(f"scored starts {len(starts)}  dates {len({s['date'] for s in starts})}")
    for s in starts:
        print(
            f"start {s['date']} L {s['listener']} C {s['companion']} "
            f"tC {s['start']:.3f} rL {s['rL']:+.3f} rC {s['rC']:+.3f} "
            f"dL {s['dL']:+.2f} dC {s['dC']:+.2f}"
        )
    rL = mean([s["rL"] for s in starts])
    rC = mean([s["rC"] for s in starts])
    restricted = [s for s in starts if s["rC"] <= 0]
    rQ = mean([s["rL"] for s in restricted])
    _, pL = quiet_p(starts, rng)
    _, pQ = quiet_p(restricted, rng)
    print(f"R_L {rL:+.3f} p {pL:.4f}  R_C {rC:+.3f}  restricted {len(restricted)}  R_quiet {rQ:+.3f} p {pQ:.4f}")
    for date in sorted({s["date"] for s in starts}):
        sub = [s for s in starts if s["date"] == date]
        rest = [s for s in sub if s["rC"] <= 0]
        print(f"date {date} n {len(sub)} R_L {mean([s['rL'] for s in sub]):+.3f} "
              f"restricted {len(rest)} R_quiet {mean([s['rL'] for s in rest]):+.3f}")
    pre = [s["pre"] for s in starts if s["pre"] is not None]
    print(f"before-window n {len(pre)} R {mean(pre):+.3f}")
    print(f"own-coda starts {len(own)} R_L {mean([s['rL'] for s in own]):+.3f} R_C {mean([s['rC'] for s in own]):+.3f}")
    fut_r = [s for s in future if s["rC"] <= 0]
    print(f"future-cue starts {len(future)} R_L {mean([s['rL'] for s in future]):+.3f} "
          f"restricted {len(fut_r)} R_quiet {mean([s['rL'] for s in fut_r]):+.3f}")
    print(f"depth L mean {mean([s['dL'] for s in starts]):+.2f}  C mean {mean([s['dC'] for s in starts]):+.2f}")
    return rQ, pQ


def main():
    tags = load(*sys.argv[1:3])
    rng = np.random.default_rng(SEED)
    starts, own, excl = collect(tags)
    future = future_collect(tags)
    rQ, pQ = report(starts, own, excl, future, rng)
    shift_scores = []
    cuts = {tag: tags[tag].cut for tag in tags}
    for i in range(999):
        shift = {}
        for tag, (on, off) in cuts.items():
            length = off - on
            shift[tag] = float(rng.uniform(300, max(length - 300, 301)))
        s2, _, _ = collect(tags, shift=shift)
        rest = [s for s in s2 if s["rC"] <= 0]
        if (not support_ok(s2)) or not rest:
            shift_scores.append(0.0)
        else:
            shift_scores.append(mean([s["rL"] for s in rest]))
        if (i + 1) % 100 == 0:
            print(f"shifts {i+1}/999", flush=True)
    p_shift = (1 + sum(v >= rQ for v in shift_scores)) / 1000 if starts and np.isfinite(rQ) else float("nan")
    print(f"p_shift {p_shift:.4f}")
    print("verdict", verdict_of(starts, pQ, p_shift))


if __name__ == "__main__":
    main()
