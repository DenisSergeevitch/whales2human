"""Separate recount of the verdict-deciding rows of s62r_seven_merge.py, from the plan text and
#1058's page (written after the score; its first run disagreed on duplicates until gaps were rounded
to 1 us as #1058 does, a detail the plan does not state; see s62r-seven-merge-output.md).

Does not import the scorer, w04_remote.py or remote_shortage.py. Re-reads the XLS sheets and WAVs,
re-implements duplicate removal, the W04 opening rule, peer matching, the IPI estimator and the
break test, and recomputes: the 9 sharp sevens, the 4 eligible mild sevens, the primary verdict and
the two W04 rescorings. It does not cover the synthetic controls, the mirror check or the
all-rows description (none of them decides the primary verdict: the gate only matters for
single-source rows).

Usage: python3 -I experiments/s62r_seven_merge_check.py XLS_DIR WAV_DIR
"""
import hashlib
import itertools
import math
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy import signal

HERE = Path(__file__).resolve().parent


def digests():
    d = {}
    for line in (HERE / "paired-opening.sha256").read_text().splitlines():
        h, n = line.split()
        if n.startswith("Remote/"):
            d[n[len("Remote/"):]] = h
    return d


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sheets(xls_dir, dg):
    out = []
    for name in sorted(n for n in dg if n.endswith(".xls")):
        p = Path(xls_dir) / name
        assert sha(p) == dg[name], name
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for r in range(sh.nrows):
            t = [float(v) for v in sh.row_values(r) if v != ""]
            out.append((name[:-4], r, t))
    return out


def kept_rows(raw):
    seen, rows = {}, []
    for f, r, t in raw:
        g = np.round(np.diff(t), 6)  # #1058 rounds gaps to 1 us before the 2 ms duplicate test
        if len(t) < 2 or np.any(g <= 0):
            continue
        dup = False
        for og in seen.get(len(t), []):
            if np.max(np.abs(g - og)) < 0.002:
                dup = True
                break
        if dup:
            continue
        seen.setdefault(len(t), []).append(g)
        rows.append(dict(id=f"{f}:{r}", file=f, key=re.sub(r"[a-z]$", "", f), t=t, g=g, n=len(t)))
    return rows


def kind(r):
    g = r["g"]
    if r["n"] < 4 or g[0] < 0.220 or g[1] < 0.220 or not (0.015 <= g[2] < 0.160):
        return None
    return "sharp" if g[2] < (g[0] + g[1]) / 6 else "mild"


def peers(c, milds):
    sc = []
    for o, m in enumerate(milds):
        a = [max(x, y) / min(x, y) for x, y in zip(c["g"][:2], m["g"][:2])]
        if max(a) <= 1.15:
            sc.append((math.log(c["g"][0] / m["g"][0]) ** 2 + math.log(c["g"][1] / m["g"][1]) ** 2, o, m))
    sc.sort(key=lambda x: (x[0], x[1]))
    return [m for _, _, m in sc[:3]]


class Audio:
    def __init__(self, path):
        x, self.fs = sf.read(str(path), always_2d=True)
        sos = signal.butter(4, [2000, 24000], btype="bandpass", fs=self.fs, output="sos")
        self.y = signal.sosfiltfilt(sos, x.mean(axis=1))

    def click(self, t):
        fs, y = self.fs, self.y
        c = round(t * fs)
        a, b = round(0.002 * fs), round(0.004 * fs)
        e0, e1 = round(0.0005 * fs), round(0.008 * fs)
        if c - a - e0 < 0 or c + b + e1 >= len(y):
            return None
        seg = np.abs(y[c - a: c + b + 1])
        k = c - a + int(seg.argmax())
        lev = 20 * np.log10(max(abs(y[k]), 1e-12))
        env = np.abs(signal.hilbert(y[k - e0: k + e1 + 1]))
        env = env - np.median(env)
        L = math.floor(0.005 * fs) + 2
        ac = np.array([np.dot(env[: len(env) - j], env[j:]) for j in range(L)])
        if ac[0] <= 0:
            return (None, lev)
        return (ac / ac[0], lev)


def ipi_of(cl, fs):
    lo, hi = math.ceil(0.0018 * fs), math.floor(0.005 * fs)
    acs = [c[0] for c in cl if c[0] is not None]
    if not acs:
        return None, 0.0, 0
    own = [lo + int(np.argmax(a[lo: hi + 1])) for a in acs]
    m = np.mean(acs, axis=0)
    cand = [j for j in range(lo, hi + 1) if m[j] >= m[j - 1] and m[j] >= m[j + 1]]
    if not cand:
        return None, 0.0, len(acs)
    j = max(cand, key=lambda j: m[j])
    den = m[j - 1] - 2 * m[j] + m[j + 1]
    v = (j + (0.5 * (m[j - 1] - m[j + 1]) / den if den else 0.0)) * 1000 / fs
    agree = np.mean([abs(p * 1000 / fs - v) <= 0.05 for p in own])
    return v, float(agree), len(acs)


def judge(cl, fs):
    if any(c is None for c in cl):
        return "unresolved"
    n = len(cl)
    one = [ipi_of([c], fs)[0] for c in cl]
    lev = [c[1] for c in cl]
    out = []
    for k in (3, 4):
        def stat(S, vals):
            Sc = [i for i in range(n) if i not in S]
            a, b = [vals[i] for i in S], [vals[i] for i in Sc]
            if None in a or None in b:
                return None
            return abs(sum(a) / len(a) - sum(b) / len(b))
        parts = list(itertools.combinations(range(n), k))
        blk = tuple(range(k))
        si = {S: stat(S, one) for S in parts}
        sl = {S: stat(S, lev) for S in parts}
        A, B = ipi_of(cl[:k], fs), ipi_of(cl[k:], fs)
        okA = A[0] is not None and A[2] == k and A[1] >= 0.6
        okB = B[0] is not None and B[2] == n - k and B[1] >= 0.6
        d = abs(A[0] - B[0]) if A[0] is not None and B[0] is not None else None
        top_i = si[blk] is not None and all(v is None or v < si[blk] for S, v in si.items() if S != blk)
        top_l = all(v < sl[blk] for S, v in sl.items() if S != blk)
        brk = (okA and okB and d >= 0.10 and top_i) or (sl[blk] >= 6.0 and top_l)
        out.append((brk, okA and okB and d < 0.10))
    if any(b for b, _ in out):
        return "two-source"
    if all(s for _, s in out):
        return "single-source"
    return "unresolved"


def score(cases, n_of):
    O = sum(n_of(c) >= 7 for c, _ in cases)
    E = sum(sum(n_of(p) >= 7 for p in ps) / len(ps) for _, ps in cases)
    return O, E


def main(xls_dir, wav_dir):
    dg = digests()
    rows = kept_rows(sheets(xls_dir, dg))
    by_key = {}
    for r in rows:
        k = kind(r)
        if k:
            by_key.setdefault(r["key"], {"sharp": [], "mild": []})[k].append(r)
    cases = []
    for key in sorted(by_key):
        for c in by_key[key]["sharp"]:
            ps = peers(c, by_key[key]["mild"])
            if ps:
                cases.append((c, ps))
    sharp7 = [c for g in by_key.values() for c in g["sharp"] if c["n"] == 7]
    mild7 = [m for g in by_key.values() for m in g["mild"] if m["n"] == 7]
    print(f"kept {len(rows)}; sharp sevens {len(sharp7)}; mild sevens {len(mild7)}; matched cases {len(cases)}")
    res = {}
    cache = {}
    for r in sorted(sharp7 + mild7, key=lambda r: r["file"]):
        if r["file"] not in cache:
            cache.clear()
            p = Path(wav_dir) / f"{r['file']}.WAV"
            assert sha(p) == dg[f"{r['file']}.WAV"], p
            cache[r["file"]] = Audio(p)
        au = cache[r["file"]]
        res[r["id"]] = judge([au.click(t) for t in r["t"]], au.fs)
    tally = {}
    for r in sorted(sharp7, key=lambda r: r["id"]):
        tally[res[r["id"]]] = tally.get(res[r["id"]], 0) + 1
        print(f"  sharp {r['id']}: {res[r['id']]}")
    for r in sorted(mild7, key=lambda r: r["id"]):
        print(f"  mild {r['id']}: {res[r['id']]}")
    two, one = tally.get("two-source", 0), tally.get("single-source", 0)
    v = "MERGED" if two >= 5 else "MOSTLY SINGLE" if one >= 5 else "UNRESOLVED"
    print(f"primary: two-source {two}, single {one}, unresolved {len(sharp7) - two - one} -> {v}")
    for label, fail_unres in (("unresolved as annotated", False), ("unresolved fail", True)):
        def n_of(r):
            s = res.get(r["id"])
            if r["n"] == 7 and (s == "two-source" or (fail_unres and s == "unresolved")):
                return 6
            return r["n"]
        O, E = score(cases, n_of)
        print(f"rescore ({label}): {O}/{len(cases)} vs {E:.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
