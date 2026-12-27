"""Does a fast-start coda go with going down the same way in every Dominica family?   See plan.md beside this file.

python3 -I score.py --s19a S19A.csv --s06 S06_DIR --sha experiments/inputs.sha256 --out results/score.txt [--calls calls.csv]
Reads depth through tools/s06.py (default repair). Pitch, roll and heading are not read.
"""
import argparse
import collections
import csv
import glob
import hashlib
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import s06  # noqa: E402

FAMILY = {"A": ["sw061b", "sw106a", "sw106b", "sw115b"], "F": ["sw078c", "sw090a"],
          "J": ["sw100a", "sw100b", "sw114b", "sw133a", "sw134a"], "S": ["sw091a", "sw091b", "sw097a", "sw119a", "sw119b"],
          "U": ["sw078a", "sw085a", "sw090b"], "N": ["sw078b"], "ZZZ": ["sw103a"]}
TESTS = ["F", "J", "S", "U"]
DEPTH_EDGES, TIME_EDGES = (10, 60, 250), (0, 60, 180)
NBOOT, SEED = 2000, 1


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_calls(path):
    calls = collections.defaultdict(list)
    with open(path) as f:
        for x in csv.DictReader(f):
            if x["Focal"] != "1.0":
                continue
            ici = np.array([float(x[f"ICI{i}"] or 0) for i in range(1, 13)])
            calls[x["Tag"]].append(dict(tag=x["Tag"], s=float(x["TsTo"]), n=int(float(x["nClicks"])), ici=ici, unit=x["Unit"],
                                        name=x["Name"], type=x["guy_coda_type"]))
    return calls


def doubles(calls):
    """T-1947's rule (experiments/way-down/score.py): same day, same click count, first 12 gaps within 3 ms, >=3 matches near the commonest offset"""
    out = set()
    tags = sorted(calls)
    for a in tags:
        for b in tags:
            if a < b and a[:-1] == b[:-1]:
                m = [(i, j, y["s"] - x["s"]) for i, x in enumerate(calls[a]) for j, y in enumerate(calls[b])
                     if x["n"] == y["n"] and np.abs(x["ici"] - y["ici"]).max() < .003]
                if m:
                    o = np.array([d for *_, d in m])
                    best = max(o, key=lambda d: (np.abs(o - d) < 3).sum())
                    if (np.abs(o - best) < 3).sum() >= 3:
                        for i, j, d in m:
                            if abs(d - best) < 3:
                                out |= {(a, i), (b, j)}
    return out


def build(args, say):
    ref = {}
    with open(args.sha) as f:
        for line in f:
            h, p = line.split()
            ref[p] = h
    s19 = os.path.basename(args.s19a)
    say(f"S19A {s19}: sha256 {'matches' if sha(args.s19a) == ref.get('S19A/' + s19) else 'DIFFERS'} experiments/inputs.sha256")
    calls = load_calls(args.s19a)
    dbl = doubles(calls)
    lost = collections.Counter()
    rows = []
    files = {"sw" + re.search(r"sw\d\d_(\d+[a-z])prh", f)[1]: f for f in glob.glob(os.path.join(args.s06, "sw*prh*.mat"))}
    bad = []
    for tag in sorted(calls):
        if tag not in files:
            lost["no depth record"] += len(calls[tag])
            continue
        f = files[tag]
        key = "S06/" + os.path.basename(f)
        if sha(f) != ref.get(key):
            bad.append(key)
        m = s06.loadmat(f)
        fs = float(np.asarray(m["fs"]).squeeze())
        z = np.asarray(m["p"], float).ravel()
        end = s06.END.get(re.search(r"sw\d\d_\d{3}[a-z]", os.path.basename(f))[0], np.inf)
        deep = z > 10
        start = np.zeros(len(z), int)  # first sample of the current run deeper than 10 m
        run = np.flatnonzero(np.diff(np.r_[0, deep.astype(int)]) == 1)
        idx = np.searchsorted(run, np.arange(len(z)), side="right") - 1
        start = np.where(idx >= 0, run[np.clip(idx, 0, None)], 0)
        for i, c in enumerate(calls[tag]):
            if (tag, i) in dbl:
                lost["credited to two wearers"] += 1
                continue
            if c["s"] > end:
                lost["after tag-off"] += 1
                continue
            j, w = int(round(c["s"] * fs)), int(round(10 * fs))
            if j - w < 0 or j + w >= len(z) or not np.isfinite(z[[j - w, j, j + w]]).all():
                lost["no depth 10 s before or after"] += 1
                continue
            if not deep[j]:
                lost["shallower than 10 m"] += 1
                continue
            v = (z[j + w] - z[j - w]) / 20
            fast = c["n"] >= 5 and c["ici"][:4].sum() < .5
            rows.append(dict(c, z=float(z[j]), v=float(v), fast=bool(fast), exc=(tag, int(start[j])), since=(j - start[j]) / fs))
    say("S06 files: " + ("all used files match experiments/inputs.sha256" if not bad else "DIFFER: " + ", ".join(bad)))
    total = sum(len(v) for v in calls.values())
    say(f"wearer calls (Focal 1.0) {total}; kept below 10 m {len(rows)}; left out: " + "; ".join(f"{k} {n}" for k, n in sorted(lost.items())))
    return rows


def stratum(r):
    return int(np.searchsorted(DEPTH_EDGES, r["z"], side="right") - 1) * 3 + int(np.searchsorted(TIME_EDGES, r["since"], side="right") - 1)


def tables(rows, cue, vmin):
    """per excursion: 9 strata x (cue, not) x (down, not) counts"""
    t = collections.defaultdict(lambda: np.zeros((9, 2, 2)))
    for r in rows:
        t[r["exc"]][stratum(r), 0 if cue(r) else 1, 0 if r["v"] > vmin else 1] += 1
    return t


def mh(T):
    """Haldane-corrected Mantel-Haenszel odds ratio over strata with both cue levels; also counts inside those strata"""
    inf = (T[:, 0].sum(1) > 0) & (T[:, 1].sum(1) > 0)
    if not inf.any():
        return np.nan, 0, 0
    X = T[inf] + .5
    a, b, c, d = X[:, 0, 0], X[:, 0, 1], X[:, 1, 0], X[:, 1, 1]
    n = X.sum((1, 2))
    return float((a * d / n).sum() / (b * c / n).sum()), int(T[inf, 0].sum()), int(T[inf, 1].sum())


def score(rows, cue, vmin, rng):
    t = tables(rows, cue, vmin)
    keys = list(t)
    arr = np.array([t[k] for k in keys]) if keys else np.zeros((0, 9, 2, 2))
    T = arr.sum(0) if keys else np.zeros((9, 2, 2))
    orr, ncue, nother = mh(T)
    inf = (T[:, 0].sum(1) > 0) & (T[:, 1].sum(1) > 0)
    nexc = int(sum(1 for k in keys if t[k][inf].sum() > 0))
    boot = []
    for _ in range(NBOOT):
        pick = rng.integers(0, len(keys), len(keys)) if keys else []
        boot.append(mh(arr[pick].sum(0))[0] if len(keys) else np.nan)
    boot = np.array(boot, float)
    lo, hi = (np.nanquantile(boot, [.025, .975]) if np.isfinite(boot).any() else (np.nan, np.nan))
    raw = [(sum(1 for r in rows if cue(r) == q and r["v"] > vmin), sum(1 for r in rows if cue(r) == q)) for q in (True, False)]
    return dict(OR=orr, lo=float(lo), hi=float(hi), ncue=ncue, nother=nother, nexc=nexc, raw=raw)


def verdict(res, label):
    """the frozen rule of plan.md, steps 5-7"""
    LA = np.log(res["A"]["OR"])
    sign = 1 if LA > 0 else -1
    out, npass, nfail, nscored, wrong = [], 0, 0, 0, 0
    for u in TESTS:
        r = res[u]
        gate = r["ncue"] >= 10 and r["nother"] >= 10 and r["nexc"] >= 5
        if not gate:
            out.append(f"   {u}: abstains (gate: {r['ncue']} cue, {r['nother']} other calls in informative strata, {r['nexc']} excursions)")
            continue
        nscored += 1
        L = np.log(r["OR"])
        ok = sign * L > 0 and sign * L >= abs(LA) / 2 and (r["lo"] > 1 if sign > 0 else r["hi"] < 1)
        wrong += sign * L < 0
        npass += ok
        nfail += not ok
        out.append(f"   {u}: {'PASS' if ok else 'fail'}  log OR {L:+.3f} vs needed {sign * abs(LA) / 2:+.3f}; bootstrap 95% {r['lo']:.2f} to {r['hi']:.2f}")
    if npass >= 3 and wrong == 0:
        v = "HELD ACROSS FAMILIES (exploratory)"
    elif nfail >= 2:
        v = "FAILED"
    else:
        v = "INCONCLUSIVE"
    return [f"{label}: log OR of A {LA:+.3f}; scored {nscored} of 4, passed {npass}, failed {nfail}, wrong side {wrong} -> {v}"] + out


def report(rows, cue, vmin, title, say, units=("A", "F", "J", "S", "U", "N", "ZZZ")):
    rng = np.random.default_rng(SEED)
    say(f"\n## {title}")
    say("family  calls  cue down/cue  other down/other  MH OR (Haldane)  bootstrap 95%  in informative strata: cue, other, excursions")
    res = {}
    for u in units:
        v = [r for r in rows if r["tag"] in FAMILY[u]]
        res[u] = score(v, cue, vmin, rng)
        r = res[u]
        say(f"  {u:4} {len(v):5}   {r['raw'][0][0]:4}/{r['raw'][0][1]:<4}     {r['raw'][1][0]:4}/{r['raw'][1][1]:<4}        {r['OR']:8.2f}     {r['lo']:7.2f} to {r['hi']:7.2f}   {r['ncue']}, {r['nother']}, {r['nexc']}")
    for line in verdict(res, title):
        say(line)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--s06", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--calls")
    args = ap.parse_args()
    lines = []
    say = lines.append
    rows = build(args, say)
    fam = collections.defaultdict(lambda: "-", {t: u for u, ts in FAMILY.items() for t in ts})
    odd = sorted({(r["tag"], r["unit"]) for r in rows if fam[r["tag"]] != r["unit"]})
    say("tags whose Unit column differs from the plan's family list: " + (", ".join(map(str, odd)) if odd else "none"))
    say("tags kept: " + ", ".join(f"{t} {sum(r['tag'] == t for r in rows)}" for t in sorted({r['tag'] for r in rows})))
    fast = lambda r: r["fast"]
    report(rows, fast, .5, "PRIMARY: fast start (label-free), going down > 0.5 m/s", say)
    a_fast = collections.Counter(r["type"] for r in rows if r["tag"] in FAMILY["A"] and r["fast"])
    label = a_fast.most_common(1)[0][0]
    say(f"\nunit A fast calls by label: {dict(a_fast.most_common())}; label map uses '{label}'")
    report(rows, lambda r: r["type"] == label, .5, f"SECONDARY label map: type == {label}", say)
    report(rows, fast, .3, "SENSITIVITY: going down > 0.3 m/s", say)
    report([r for r in rows if r["z"] >= 60], fast, .5, "SENSITIVITY: without the 10-60 m band", say)
    say("\n## whale by whale (primary cue): fast down/fast, slower down/slower, MH OR")
    rng = np.random.default_rng(SEED)
    for who in sorted({(fam[r["tag"]], r["name"]) for r in rows}):
        v = [r for r in rows if (fam[r["tag"]], r["name"]) == who]
        T = tables(v, fast, .5)
        o = mh(np.array(list(T.values())).sum(0))[0]
        f1 = sum(r["fast"] and r["v"] > .5 for r in v), sum(r["fast"] for r in v)
        f0 = sum((not r["fast"]) and r["v"] > .5 for r in v), sum(not r["fast"] for r in v)
        say(f"  {who[0]:4} {who[1]:10} tags {','.join(sorted({r['tag'] for r in v})):22} fast {f1[0]:3}/{f1[1]:<3}  slower {f0[0]:3}/{f0[1]:<3}  OR {o:7.2f}")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    if args.calls:
        with open(args.calls, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["tag", "TsTo", "unit", "name", "type", "nClicks", "fast", "depth_m", "v_ms", "excursion_start_sample", "since_s"])
            for r in rows:
                w.writerow([r["tag"], r["s"], r["unit"], r["name"], r["type"], r["n"], int(r["fast"]), f"{r['z']:.2f}", f"{r['v']:.3f}", r["exc"][1], f"{r['since']:.1f}"])
    print("\n".join(lines))


if __name__ == "__main__":
    main()
