"""Separately written recount for s62r_seven_ceiling.py (see s62r-seven-ceiling-plan.md).

Usage:
  python3 -I experiments/s62r_seven_ceiling_check.py XLS_DIR WAV_DIR [--ties-later] [--full]

--ties-later (added after the first run) breaks ties between equal envelope peaks as the
scorer does. --full (added post hoc after an independent review) also recomputes the
encounter groups, the bootstrap, the per-group rule, the verdict, three sensitivities,
the after-minus-decoy excess and the count of shared first matches.

Does not import the scorer, s62r_seven_merge, remote_shortage or w04_remote. Reads the
sheets and WAVs itself, checks them against paired-opening.sha256, rebuilds the kept
rows, the pulse-interval estimate, the search windows and the recall control, and
recomputes r5, r6, r7, the decoys, recall and D = r7 - r6. Prints counts only.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

MANIFEST = Path(__file__).resolve().with_name("paired-opening.sha256")


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def hashes():
    d = {}
    for line in MANIFEST.read_text().split("\n"):
        if line.strip():
            h, name = line.split()
            d[name] = h
    return d


def sheets(xls_dir, H):
    names = sorted(n[7:] for n in H if n.startswith("Remote/") and n.endswith(".xls"))
    rows = []
    for nm in names:
        p = Path(xls_dir) / nm
        assert digest(p) == H["Remote/" + nm], nm
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for i in range(sh.nrows):
            v = [float(x) for x in sh.row_values(i) if x != ""]
            rows.append((nm[:-4], i, v))
    return rows


def keep(rows):
    """Drop later rows of equal length whose every gap (rounded to 1 us) is within 2 ms."""
    seen, out = {}, []
    for f, i, t in rows:
        g = np.round(np.diff(t), 6)
        if (g <= 0).any():
            continue
        if any(np.max(np.abs(g - h), initial=0.0) < 0.002 for h in seen.get(len(t), [])):
            continue
        seen.setdefault(len(t), []).append(g)
        out.append((f, i, t))
    return out


class Audio:
    def __init__(self, path):
        x, self.fs = sf.read(str(path), always_2d=True)
        sos = butter(4, [2000, 24000], btype="bandpass", fs=self.fs, output="sos")
        self.y = sosfiltfilt(sos, x.mean(axis=1))
        self.lo = int(np.ceil(1.8e-3 * self.fs))
        self.hi = int(np.floor(5.0e-3 * self.fs))

    def pulse(self, t):
        """(direct pulse index, normalised envelope autocorrelation) or None."""
        fs, y = self.fs, self.y
        a, b = round(0.002 * fs), round(0.004 * fs)
        e0, e1 = round(0.0005 * fs), round(0.008 * fs)
        i = round(t * fs)
        if i - a - e0 < 0 or i + b + e1 >= len(y):
            return None
        k = i - a + int(np.argmax(np.abs(y[i - a:i + b + 1])))
        env = np.abs(hilbert(y[k - e0:k + e1 + 1]))
        env = env - np.median(env)
        full = np.correlate(env, env, mode="full")
        ac = full[len(env) - 1:len(env) - 1 + self.hi + 2]
        if ac[0] <= 0:
            return k, None
        return k, ac / ac[0]

    def ipi(self, ts):
        """(IPI ms or None, share of clicks agreeing within 0.05 ms, clicks used)."""
        acs, pk = [], []
        for t in ts:
            r = self.pulse(t)
            if r is None or r[1] is None:
                continue
            acs.append(r[1])
            pk.append(self.lo + int(np.argmax(r[1][self.lo:self.hi + 1])))
        if not acs:
            return None, 0.0, 0
        m = np.mean(acs, axis=0)
        js = [j for j in range(self.lo, self.hi + 1) if m[j] >= m[j - 1] and m[j] >= m[j + 1]]
        if not js:
            return None, 0.0, len(acs)
        j = max(js, key=lambda q: m[q])
        den = m[j - 1] - 2 * m[j] + m[j + 1]
        off = 0.5 * (m[j - 1] - m[j + 1]) / den if den else 0.0
        val = (j + off) / self.fs * 1000
        agr = np.mean([abs(p / self.fs * 1000 - val) <= 0.05 for p in pk])
        return val, float(agr), len(acs)

    def reliable(self, ts):
        v, agr, _ = self.ipi(ts)
        return (v if v is not None and len(ts) >= 4 and agr >= 0.6 else None)

    def hits(self, ts, ref_ipi, ref_level, excl, side):
        """Times of IPI-matched candidates in the after (side=+1) or before (side=-1) window."""
        fs, y = self.fs, self.y
        span = min(1.0, 2 * float(np.max(np.diff(ts))))
        if side > 0:
            t0, t1 = ts[-1] + 0.02, ts[-1] + span
        else:
            t0, t1 = ts[0] - 0.02 - span, ts[0] - 0.02
        s0, s1 = max(1, round(t0 * fs)), min(len(y) - 2, round(t1 * fs))
        if s1 <= s0:
            return []
        seg = np.abs(hilbert(y[s0 - 1:s1 + 2]))
        mid = seg[1:-1]
        idx = np.nonzero((mid >= seg[:-2]) & (mid > seg[2:]))[0] + 1
        w = round(0.001 * fs)
        cands = []
        for j in idx:
            s = s0 - 1 + j
            pv = float(np.max(np.abs(y[max(0, s - w):min(len(y), s + w + 1)])))
            if pv >= 0.5 * ref_level:
                cands.append((pv, s / fs))
        # Default: equal peaks keep the earlier time. --ties-later keeps the later one.
        cands.sort(key=lambda c: (-c[0], -c[1] if TIES_LATER else c[1]))
        chosen = []
        for pv, t in cands:
            if all(abs(t - u) >= 0.010 for u in chosen):
                chosen.append(t)
        out = []
        for t in chosen:
            if excl.size and np.abs(excl - t).min() < 0.005:
                continue
            v = self.ipi([t])[0]
            if v is not None and abs(v - ref_ipi) < (0.05 if self.narrow else 0.10):
                out.append(t)
        return out

    narrow = False

    def both(self, *a):
        """(matches at 0.10 ms, matches at 0.05 ms); post hoc after review."""
        self.narrow = False
        wide = self.hits(*a)
        self.narrow = True
        nar = self.hits(*a) if wide else []
        self.narrow = False
        return wide, nar


def groups_of(files):
    """Post hoc after review: chain recording keys of one year whose numbers are at most 5 apart."""
    keys = sorted({f.rstrip("abcdefghijklmnopqrstuvwxyz") for f in files},
                  key=lambda k: (k.split("-")[0], int(k.split("-")[1])))
    chains = []
    for k in keys:
        yr, no = k.split("-")
        if chains and chains[-1][0] == yr and int(no) - int(chains[-1][-1]) <= 5:
            chains[-1].append(no)
        else:
            chains.append([yr, no])
    label = {}
    for c in chains:
        name = f"{c[0]}-{c[1]}" + (f"..{c[-1]}" if len(c) > 2 else "")
        for no in c[1:]:
            label[f"{c[0]}-{no}"] = name
    return {f: label[f.rstrip("abcdefghijklmnopqrstuvwxyz")] for f in files}


def pooled(rows, key):
    out = {}
    for n in (5, 6, 7):
        e = [r for r in rows if r["n"] == n]
        out[n] = (sum(bool(r[key]) for r in e), len(e))
    return out


def dval(rows, key="after"):
    p = pooled(rows, key)
    if not p[6][1] or not p[7][1]:
        return None
    return p[7][0] / p[7][1] - p[6][0] / p[6][1]


def verdict_block(rows, gate):
    """Post hoc after review: recompute the plan's verdict, bootstrap and sensitivities."""
    import random
    D = dval(rows)
    a, b = pooled(rows, "after"), pooled(rows, "before")
    did = D - (b[7][0] / b[7][1] - b[6][0] / b[6][1])
    labels = sorted({r["group"] for r in rows})
    by = {g: [r for r in rows if r["group"] == g] for g in labels}
    rng = random.Random(20261222)
    boot = []
    for _ in range(10000):
        pick = []
        for _ in labels:
            pick += by[rng.choice(labels)]
        v = dval(pick)
        if v is not None:
            boot.append(v)
    boot.sort()
    lo, hi = boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot)) - 1]
    logo = [dval([r for r in rows if r["group"] != g]) for g in labels]
    elig = pos = 0
    for g in labels:
        p = pooled(by[g], "after")
        if p[6][1] >= 3 and p[7][1] >= 3:
            elig += 1
            pos += p[7][0] / p[7][1] > p[6][0] / p[6][1]
    print(f"groups {len(labels)}; D 95% [{lo:+.4f}, {hi:+.4f}] ({len(boot)} draws); "
          f"leave one out {min(logo):+.4f} to {max(logo):+.4f}; DiD {did:+.4f}; groups D>0 {pos}/{elig}")
    if not gate:
        v = "NO VERDICT (instrument)"
    elif D >= 0.15 and lo > 0 and did > 0 and elig and 3 * pos >= 2 * elig:
        v = "TRUNCATION SUPPORTED"
    elif hi < 0.15:
        v = "NOT SUPPORTED"
    else:
        v = "INCONCLUSIVE"
    print("VERDICT (recount):", v)
    big = max(labels, key=lambda g: len(by[g]))
    print(f"no overlapping rows D {dval([r for r in rows if not r['overlap']]):+.4f}; "
          f"without {big} D {dval([r for r in rows if r['group'] != big]):+.4f}; "
          f"tolerance 0.05 ms D {dval(rows, 'after05'):+.4f}")
    for n in (5, 6, 7):
        e = [r for r in rows if r["n"] == n]
        ex = (sum(bool(r["after"]) for r in e) - sum(bool(r["before"]) for r in e)) / len(e)
        rng = random.Random(20261222)
        bb = []
        for _ in range(10000):
            pick = []
            for _ in labels:
                pick += [r for r in by[rng.choice(labels)] if r["n"] == n]
            if pick:
                bb.append((sum(bool(r["after"]) for r in pick) - sum(bool(r["before"]) for r in pick)) / len(pick))
        bb.sort()
        print(f"after minus decoy n={n}: {ex:+.4f} [{bb[int(0.025 * len(bb))]:+.4f}, {bb[int(0.975 * len(bb)) - 1]:+.4f}]")
    # shared first matches: continued rows whose earliest match is within 1 ms of another row's
    for n in (6, 7):
        cont = [r for r in rows if r["n"] == n and r["after"]]
        firsts = [(r["f"], r["after"][0]) for r in rows if r["after"]]
        shared = sum(1 for r in cont
                     if sum(1 for f, t in firsts if f == r["f"] and abs(t - r["after"][0]) < 0.001) > 1)
        print(f"continued n={n}: {len(cont)}; earliest match shared with another row {shared}")


def main(xls_dir, wav_dir):
    H = hashes()
    raw = sheets(xls_dir, H)
    kept = keep(raw)
    print(f"kept {len(kept)} of {len(raw)}")
    allc = {}
    for f, i, t in raw:
        allc.setdefault(f, []).extend(t)
    allc = {f: np.array(v) for f, v in allc.items()}
    res = {n: dict(ok=0, after=0, before=0, rec=0, tried=0) for n in (5, 6, 7)}
    rows, spans = [], {}
    for f, i, t in kept:
        spans.setdefault(f, []).append(t)
    cur, A = None, None
    for f, i, t in kept:
        if len(t) not in res:
            continue
        if f != cur:
            p = Path(wav_dir) / f"{f}.WAV"
            assert digest(p) == H[f"Remote/{f}.WAV"], f
            A, cur = Audio(p), f
        v = A.reliable(t)
        if v is None:
            continue
        pl = [A.pulse(x) for x in t]
        if any(q is None for q in pl):
            continue
        span = min(1.0, 2 * float(np.max(np.diff(t))))
        if t[0] - 0.02 - span < 0 or t[-1] + span > (len(A.y) - 2) / A.fs:
            continue
        lev = float(np.median([abs(A.y[q[0]]) for q in pl]))
        r = res[len(t)]
        r["ok"] += 1
        aw, an = A.both(t, v, lev, allc[f], +1)
        bw = A.hits(t, v, lev, allc[f], -1)
        r["after"] += bool(aw)
        r["before"] += bool(bw)
        rows.append(dict(f=f, n=len(t), after=sorted(aw), before=bw, after05=an,
                         overlap=any(o is not t and o[0] < t[-1] and t[0] < o[-1] for o in spans[f])))
        t2 = t[:-1]
        v2 = A.reliable(t2)
        others = allc[f][np.abs(allc[f] - t[-1]) > 1e-9]
        if v2 is None or (others.size and np.abs(others - t[-1]).min() < 0.005):
            continue
        if t[-1] > t2[-1] + min(1.0, 2 * float(np.max(np.diff(t2)))):
            continue
        lev2 = float(np.median([abs(A.y[q[0]]) for q in pl[:-1]]))
        r["tried"] += 1
        r["rec"] += any(abs(h - t[-1]) < 0.005 for h in A.hits(t2, v2, lev2, others, +1))
    for n, r in res.items():
        print(f"n={n}: eligible {r['ok']}, after {r['after']}, decoy {r['before']}, "
              f"recall {r['rec']}/{r['tried']}")
    rr = {n: res[n]["after"] / res[n]["ok"] for n in res}
    dd = {n: res[n]["before"] / res[n]["ok"] for n in res}
    print(f"D = {rr[7] - rr[6]:+.4f}; DiD = {(rr[7] - dd[7]) - (rr[6] - dd[6]):+.4f}")
    gate = all(res[n]["rec"] / res[n]["tried"] >= 0.5 for n in (6, 7))
    D = rr[7] - rr[6]
    print("gate", "PASS" if gate else "FAIL", "| D >= 0.15:", D >= 0.15)
    if FULL:
        g = groups_of({r["f"] for r in rows} | {f for f, _, _ in kept})
        for r in rows:
            r["group"] = g[r["f"]]
        verdict_block(rows, gate)


TIES_LATER = False
FULL = False  # --full (post hoc after review): bootstrap, groups, verdict, sensitivities

if __name__ == "__main__":
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    TIES_LATER = "--ties-later" in flags
    FULL = "--full" in flags
    if len(args) != 2:
        raise SystemExit(__doc__)
    main(*args)
