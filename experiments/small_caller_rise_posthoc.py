"""Post hoc, after independent review: what does the "small caller" label pick up?

Written and run after the frozen NOT SUPPORTED result and after an independent
pre-publication review. It is not a test, and the verdict under the frozen
plan is unchanged. It imports the scorer (small_caller_rise.py) unchanged for
the anchors, the cue and the scoring. It re-reads the same S19A table (the
scorer's loader verifies the checksum first) for the annotators' caller label
(`REC` x `Whale`), `nClicks`, `ICI1`-`ICI3`, `TagOnTime` and `Name`. It prints
counts, scores and locators only; no source rows are written.

Q1. Who sets the small label? A caller is (`REC`, `Whale`) on one tag: a role
    number local to one recording, assigned by the annotators, not a verified
    identity. A caller's median IPI is the median of its heard codas' IPIs on
    that tag, using valid IPIs only (0.8-4.5 ms, the scorer's rule). The
    review's version, which also kept invalid values such as 65535, is printed
    as "all IPIs" where it differs. Pulse consistency is the sample SD of a
    coda's valid IPIs (each 0.8-4.5 ms). #748's band rates on sw061b give the
    expected number of wrong table values among the small codas.
Q2. S=1 anchors set by a small coda from a caller whose median IPI is also
    small ("caller-median small"), by such a coda that is also consistent
    (SD <= 0.1 ms), and a strict tier: a small coda from a caller with at
    least 3 valid codas on the tag, at least 80% of them small. Each anchor of
    the caller-median-small cue is listed with its caller's valid codas. All
    are scored as cues with the frozen pipeline and rule.
Q3. Power if the rise is planted only on the caller-median-small anchors, or
    only on the strict tier. The frozen label S is kept, with 199 rotations as
    in small_caller_rise_power.py; G_pre is recomputed (the plant does not
    touch it).
Q4. Tweak (wearer of 078c, a juvenile male in S-T18) heard on Fork's tag 078a:
    codas matched across the two tags by click count and ICI1-3 (within 2 ms).
Q5. Wearers of the scored dates, and the callers behind the small codas on
    the date with the most small codas outside 2015-03-02.
Q6. Heard codas that may be the wearer's own: IPI within 0.10 ms of the
    signature (the abstain band of T-403), and the anchors they set.
Q7. The census rule (strict "<", no 0.8 ms floor) against the scorer's rule.
Q8. The within-date residual contrast of small_caller_rise_review.py (R2)
    split into its two terms: mean residual for S=1 and for S=0 on each
    scored date (+ = deeper than forecast).

Revised after a further review: the within-coda SD now drops invalid IPIs
(it had kept placeholders such as 65535), #748's band edges are its own
(1.692 and 2.717 ms, not 1.69 and 2.72), "caller-confirmed" is renamed
"caller-median small", and the strict tier, the #748 expectation and Q8 are
new.

    python3 -I experiments/small_caller_rise_posthoc.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import small_caller_rise as sc  # noqa: E402

THR = 0.6          # frozen small threshold below the wearer's signature (ms)
SD_MAX = 0.1       # consistent pulses: within-coda IPI SD at most this (ms)
NEAR = 10.0        # same-caller adult-IPI coda within this many seconds (onsets)
BAND = 0.10        # possible wearer coda: |IPI - signature| <= BAND (ms)
# #748's error-model bands for sw061b table IPIs t, as its README prints them:
# "half" t <= 1.692 ms, "partial" 1.692 < t <= 2.717 ms, with P(wrong) per band
EDGE748 = (1.692, 2.717)
P748 = (0.375, 0.429)
STRICT_N, STRICT_SHARE = 3, 0.8  # strict tier: >= 3 valid codas, >= 80% small
ICI_TOL = 0.002    # cross-tag match on ICI1-3 (s)
DRAWS = 199


def num(x):
    return float(x) if x not in ("", "NaN", "nan") else math.nan


def read_rows(path):
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] not in sc.DATE:
                continue
            v = [num(r[f"IPI{k}"]) for k in range(1, 41)]
            v = [x for x in v if np.isfinite(x) and x > 0]
            ok = [x for x in v if sc.IPI_LO <= x <= sc.IPI_HI]  # drops placeholders such as 65535
            f = r["Focal"]
            on = float(r["TsTo"])
            out[r["Tag"]].append({
                "on": on, "end": on + float(r["Duration"]),
                "f": int(float(f)) if f not in ("", "NaN", "nan") else -1,
                "ipi": float(np.median(v)) if v else math.nan,  # the scorer's coda IPI
                "sd": float(np.std(ok, ddof=1)) if len(ok) > 1 else math.nan,
                "caller": (r["REC"], r["Whale"]), "n": int(float(r["nClicks"])),
                "ici": tuple(num(r[f"ICI{k}"]) for k in (1, 2, 3)),
                "tagon": r["TagOnTime"], "name": r["Name"]})
    for v in out.values():
        v.sort(key=lambda c: c["on"])
    return out


def valid(ipi):
    return bool(np.isfinite(ipi) and sc.IPI_LO <= ipi <= sc.IPI_HI)


def is_small(ipi, sig):
    return valid(ipi) and ipi <= sig - THR


def caller_medians(heard, valid_only):
    by = defaultdict(list)
    for c in heard:
        if valid(c["ipi"]) or (not valid_only and np.isfinite(c["ipi"])):
            by[c["caller"]].append(c["ipi"])
    return {k: float(np.median(v)) for k, v in by.items()}


def verdict(G, npos, nd, MB, beta, pval, Gp):
    if nd < 3:
        return "INCONCLUSIVE (fewer than three scored dates)"
    if G > 0 and G >= 0.01 * MB and npos >= math.ceil(2 * nd / 3) and beta < 0 and pval <= 0.05 and Gp < G / 2:
        return "SUPPORTED (exploratory)"
    if G <= 0 or pval > 0.20:
        return "NOT SUPPORTED"
    return "INCONCLUSIVE"


def rotation_p(pts, G, dates, seed):
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(DRAWS):
        for p, v in zip(pts, sc.rotate(pts, rng)):
            p["Sr"] = int(v)
        r = sc.score(pts, "Sr", dates=dates)
        null.append(float(np.mean([r[x]["mb"] - r[x]["mc"] for x in dates])))
    return (1 + sum(x >= G for x in null)) / (1 + DRAWS)


def g_pre(pts, cue, dates):
    r = sc.score([p for p in pts if "pre" in p], cue, pre=True, dates=dates)
    v = [r[d]["mb"] - r[d]["mc"] for d in dates if d in r]
    return float(np.mean(v)) if v else math.nan


def score_cue(pts, cue, label):
    res = sc.score(pts, cue)
    scd = sc.scored(res)
    G, npos, nd, MB = sc.summ(res)
    per = ", ".join(f"{d} {v['s1']}" for d, v in res.items() if v["s1"])
    print(f"{label}: S=1 anchors {sum(p[cue] for p in pts)} ({per}); scored dates {nd}"
          + ("" if nd == 0 else f"; G {G:+.4f} ({npos}/{nd})"))
    for d, v in scd.items():
        print(f"   {d}: n={v['n']} S1={v['s1']} gain={v['mb'] - v['mc']:+.4f}")
    if nd < 3:
        print(f"   verdict under the plan rule: {verdict(G, npos, nd, MB, 0, 1, 0)}")
    else:
        q = [p | {"S": p[cue]} for p in pts]
        pv = rotation_p(q, G, list(scd), sc.SEED + 1)
        print(f"   rotation p {pv:.3f}; verdict under the plan rule: "
              f"{verdict(G, npos, nd, MB, sc.coef_all(q), pv, g_pre(q, 'S', list(scd)))}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    codas = sc.load(a.retag)  # verifies the S19A checksum
    rows = read_rows(a.retag)
    pts, sig, recs = [], {}, {}
    for tag in sorted(sc.DATE):
        c = codas.get(tag, [])
        if sum(x["f"] == 1 for x in c) < 10 or sum(x["f"] == 0 for x in c) < 1:
            continue
        rec = sc.load_prh(a.tags, tag)
        if rec is None:
            continue
        recs[tag] = rec
        p, sig[tag] = sc.build(tag, c, rec)
        pts += p
    G0, npos0, nd0, _ = sc.summ(sc.score(pts))
    print(f"guard: tags {len(recs)} anchors {len(pts)} S1 {sum(p['S'] for p in pts)} G {G0:+.4f} ({npos0}/{nd0})")

    heard, cmed = {}, {}
    for tag in recs:
        heard[tag] = [c for c in rows[tag] if c["f"] == 0]
        cmed[tag] = caller_medians(heard[tag], True)
        cm_all = caller_medians(heard[tag], False)
        for c in heard[tag]:
            c["small"] = is_small(c["ipi"], sig[tag])
            c["cm"] = cmed[tag].get(c["caller"], math.nan)
            c["cm_all"] = cm_all.get(c["caller"], math.nan)

    print("\n## Q1 small codas by caller (caller = REC x Whale on the tag)")
    tot = Counter()
    for tag in recs:
        s, thr = sig[tag], sig[tag] - THR
        sm = [c for c in heard[tag] if c["small"]]
        if not sm:
            continue
        adult = sum(c["cm"] > thr for c in sm)
        adult_all = sum(c["cm_all"] > thr for c in sm)
        near = near_any = 0
        for c in sm:
            same = [x for x in heard[tag] if x["caller"] == c["caller"] and np.isfinite(x["ipi"]) and x["ipi"] > thr]
            d = [abs(x["on"] - c["on"]) for x in same if x["ipi"] <= sc.IPI_HI]
            near += bool(d) and min(d) <= NEAR
            d = [abs(x["on"] - c["on"]) for x in same]
            near_any += bool(d) and min(d) <= NEAR
        le = sum(c["ipi"] <= EDGE748[1] for c in sm)
        tot.update(small=len(sm), adult=adult, adult_all=adult_all, near=near, near_any=near_any, le=le)
        print(f"{tag} sig {s:.3f} threshold {thr:.3f}: small {len(sm)}, from callers with median IPI above the "
              f"threshold {adult}" + (f" (all IPIs {adult_all})" if adult_all != adult else "")
              + f", from callers whose median is also small {len(sm) - adult}"
              + f", with a same-caller valid IPI above the threshold within {NEAR:.0f} s {near}"
              + (f" (counting IPIs above {sc.IPI_HI} ms {near_any})" if near_any != near else "")
              + f", at or below {EDGE748[1]} ms {le}")
    print(f"all tags: small {tot['small']}, from callers with median IPI above the threshold {tot['adult']} "
          f"(all IPIs {tot['adult_all']}), same-caller valid IPI above the threshold within {NEAR:.0f} s {tot['near']} "
          f"(counting IPIs above {sc.IPI_HI} ms {tot['near_any']}), at or below {EDGE748[1]} ms {tot['le']}")
    tag = "sw061b"
    s, thr = sig[tag], sig[tag] - THR
    sm = [c for c in heard[tag] if c["small"]]
    ac = [c["cm"] for c in sm if c["cm"] > thr]
    b1 = sum(c["ipi"] <= EDGE748[0] for c in sm)
    b2 = sum(EDGE748[0] < c["ipi"] <= EDGE748[1] for c in sm)
    exp = P748[0] * b1 + P748[1] * b2
    print(f"{tag}: small codas {len(sm)}, IPI {min(c['ipi'] for c in sm):.3f}-{max(c['ipi'] for c in sm):.3f} ms; "
          f"<= {EDGE748[0]} ms {b1}, {EDGE748[0]}-{EDGE748[1]} ms {b2}; expected wrong under #748's band rates "
          f"({P748[0]}, {P748[1]}) {exp:.1f} of {len(sm)} ({100 * exp / len(sm):.0f}%)")
    print(f"{tag}: {len(ac)} of {len(sm)} come from callers whose median IPI is {min(ac):.3f}-{max(ac):.3f} ms "
          f"(signature {s:.3f}); callers involved {len({c['caller'] for c in sm})}")
    md = lambda v: float(np.nanmedian(v))  # noqa: E731
    own = [c for c in rows[tag] if c["f"] == 1]
    print(f"{tag}: median within-coda SD of valid IPIs (ms): small {md([c['sd'] for c in sm]):.3f}, other heard "
          f"{md([c['sd'] for c in heard[tag] if not c['small']]):.3f}, wearer {md([c['sd'] for c in own]):.3f}; "
          f"small codas with SD <= {SD_MAX} ms {sum(c['sd'] <= SD_MAX for c in sm)} of {len(sm)}")
    k = Counter(c["caller"] for c in sm).most_common(1)[0][0]
    seq = [c for c in heard[tag] if c["caller"] == k]
    i0 = next(i for i, c in enumerate(seq) if c["small"])
    ex = seq[max(0, i0 - 1):i0 + 5]
    print(f"{tag}: example, caller REC {k[0]} Whale {k[1]} (most small codas, {sum(c['small'] for c in seq)} of "
          f"{len(seq)}; caller median {cmed[tag][k]:.3f} ms), consecutive codas from {ex[0]['on']:.1f} s over "
          f"{ex[-1]['on'] - ex[0]['on']:.0f} s: " + ", ".join(f"{c['ipi']:.2f}{'*' if c['small'] else ''}" for c in ex)
          + " (* small)")

    print("\n## Q2 S=1 anchors whose small coda comes from a caller with a small median IPI")
    cstat = {}  # (tag, caller) -> valid heard-coda IPIs of that caller on the tag
    for tag in recs:
        for c in heard[tag]:
            if valid(c["ipi"]):
                cstat.setdefault((tag, c["caller"]), []).append(c["ipi"])

    def strict(tag, caller):
        v = cstat.get((tag, caller), [])
        return len(v) >= STRICT_N and sum(is_small(x, sig[tag]) for x in v) >= STRICT_SHARE * len(v)

    def window(p):
        return [c for c in heard[p["tag"]] if c["small"] and p["t"] - sc.CUE_WIN < c["end"] <= p["t"]]

    for key, name in (("cm", "valid IPIs"), ("cm_all", "all IPIs")):
        by = defaultdict(Counter)
        for p in pts:
            p["Sc"] = p["Sb"] = p["Sc_" + key] = 0
            if not p["S"]:
                continue
            w = window(p)
            thr = sig[p["tag"]] - THR
            p["Sc"] = int(any(c[key] <= thr for c in w))
            p["Sb"] = int(any(c[key] <= thr and c["sd"] <= SD_MAX for c in w))
            p["Sc_" + key] = p["Sc"]
            by[p["tag"]].update(S1=1, conf=p["Sc"], both=p["Sb"])
        print(f"caller median from {name}: " + "; ".join(
            f"{t} {by[t]['S1']}/{by[t]['conf']}/{by[t]['both']}" for t in sorted(by))
            + " (S1/caller-median small/also SD)")
        print(f"total: S1 {sum(p['S'] for p in pts)}, caller-median small {sum(p['Sc'] for p in pts)}, "
              f"also SD <= {SD_MAX} {sum(p['Sb'] for p in pts)}")
        score_cue(pts, "Sc", f"cue = small coda from a caller-median-small caller ({name})")
        score_cue(pts, "Sb", f"cue = caller-median small and SD <= {SD_MAX} ms ({name})")
    for p in pts:
        p["Ss"] = int(bool(p["S"]) and any(strict(p["tag"], c["caller"]) for c in window(p)))
    print(f"caller-median-small anchors (valid IPIs) and their callers: valid codas, small ones, IPI ranges (ms); "
          f"strict = at least {STRICT_N} valid codas, at least {STRICT_SHARE:.0%} small")
    for p in pts:
        if not p["Sc_cm"]:
            continue
        thr = sig[p["tag"]] - THR
        parts = []
        for k in sorted({c["caller"] for c in window(p) if c["cm"] <= thr}):
            v = sorted(cstat[(p["tag"], k)])
            lo = [x for x in v if x <= thr]
            hi = [x for x in v if x > thr]
            parts.append(f"REC {k[0]} Whale {k[1]}: {len(v)} valid, {len(lo)} small "
                         f"({lo[0]:.2f}-{lo[-1]:.2f})" + (f", {len(hi)} above ({hi[0]:.2f}-{hi[-1]:.2f})" if hi else ""))
        print(f"  {p['tag']} {p['t']:.1f} s ({p['date']}): " + "; ".join(parts)
              + f" | all IPIs: {'yes' if p['Sc_cm_all'] else 'no'} | strict: {'yes' if p['Ss'] else 'no'}")
    score_cue(pts, "Ss", f"cue = strict tier (caller with >= {STRICT_N} valid codas, >= {STRICT_SHARE:.0%} small)")

    print("\n## Q3 planted rise on the caller-median-small or strict-tier anchors only (frozen label S kept)")
    res = sc.score(pts)
    dates = list(sc.scored(res))
    Gp = g_pre(pts, "S", dates)
    print(f"G_pre {Gp:+.4f} (unchanged by the plant); rotation {DRAWS} draws, seed {sc.SEED + 1}")
    y0 = [p["y"] for p in pts]
    for key, name in (("Sc_cm", "caller-median small, valid IPIs"), ("Sc_cm_all", "caller-median small, all IPIs"),
                      ("Ss", "strict tier")):
        for delta in (2.0, 5.0, 10.0):
            for p, y in zip(pts, y0):
                p["y"] = y - delta * p[key]
            res = sc.score(pts)
            G, npos, nd, MB = sc.summ(res)
            beta = sc.coef_all(pts)
            pv = rotation_p(pts, G, list(sc.scored(res)), sc.SEED + 1)
            v = verdict(G, npos, nd, MB, beta, pv, Gp)
            print(f"{name}: planted rise {delta:.0f} m on {sum(p[key] for p in pts)} anchors: G {G:+.4f} "
                  f"({100 * G / MB:+.2f}%) positive {npos}/{nd} beta {beta:+.2f} rotation p {pv:.3f} -> "
                  f"{'passes' if v.startswith('SUPPORTED') else 'does not pass'} ({v})")
            print("   per date: " + ", ".join(f"{d} {r['mb'] - r['mc']:+.4f}" for d, r in sc.scored(res).items()))
    for p, y in zip(pts, y0):
        p["y"] = y

    print("\n## Q4 Tweak's codas on Fork's tag (078c wearer heard on 078a)")
    A, C = rows["sw078a"], rows["sw078c"]
    clock = lambda s: sum(float(x) * m for x, m in zip(s.split(":"), (3600, 60, 1)))  # noqa: E731
    ta, tc = clock(A[0]["tagon"]), clock(C[0]["tagon"])
    print(f"wearers: 078a {A[0]['name']} (signature {sig['sw078a']:.3f}), 078c {C[0]['name']} "
          f"(signature {sig['sw078c']:.3f}); TagOnTime differs by {tc - ta:.0f} s")
    pairs = []
    for c in C:
        for x in A:
            if x["n"] == c["n"] and all(np.isfinite(x["ici"] + c["ici"])) and \
                    max(abs(u - v) for u, v in zip(x["ici"], c["ici"])) < ICI_TOL:
                pairs.append(((ta + x["on"]) - (tc + c["on"]), c, x))
    off = Counter(round(o) for o, _, _ in pairs).most_common(1)[0][0]
    keep = [(c, x) for o, c, x in pairs if abs(o - off) <= 2]
    print(f"click-count and ICI1-3 matches {len(pairs)}; modal clock offset {off} s; {len(keep)} pairs within 2 s of it")
    thrA = sig["sw078a"] - THR
    for c, x in keep:
        print(f"  078c {c['on']:.1f} s Focal {c['f']} IPI {c['ipi']:.3f} | 078a {x['on']:.1f} s Focal {x['f']} "
              f"IPI {x['ipi']:.3f} -> {'small' if is_small(x['ipi'], sig['sw078a']) else 'not small'} on 078a "
              f"(threshold {thrA:.3f})")
    tw = [x["ipi"] for c, x in keep if c["f"] == 1 and x["f"] == 0]
    if tw:
        lo, hi = min(tw), max(tw)
        under = [t for t in recs if sig[t] - THR >= lo]
        print(f"Tweak's codas heard on 078a: IPI {lo:.3f}-{hi:.3f} ms. Tags whose threshold reaches {lo:.3f} ms: "
              + (", ".join(f"{t} ({sig[t] - THR:.3f})" for t in under) if under else "none")
              + f"; 090a threshold {sig['sw090a'] - THR:.3f}")

    print("\n## Q5 scored dates and wearers")
    sc_d = sc.scored(sc.score(pts))
    for d in sc_d:
        parts = []
        for tag in sorted(t for t in recs if sc.DATE[t] == d):
            q = [p for p in pts if p["tag"] == tag]
            parts.append(f"{tag} {rows[tag][0]['name']} anchors {len(q)} S1 {sum(p['S'] for p in q)} "
                         f"small codas {sum(c['small'] for c in heard[tag])}")
        print(f"{d}: " + "; ".join(parts))
    rest = {t: sum(c["small"] for c in heard[t]) for t in recs if t != "sw061b"}
    tag = max(rest, key=rest.get)
    sm = [c for c in heard[tag] if c["small"]]
    (k, n), = Counter(c["caller"] for c in sm).most_common(1)
    s1 = [p for p in pts if p["tag"] == tag and p["S"]]
    s1k = sum(any(c["caller"] == k and c["small"] and p["t"] - sc.CUE_WIN < c["end"] <= p["t"] for c in heard[tag])
              for p in s1)
    print(f"{tag} ({sc.DATE[tag]}): {n} of {len(sm)} small codas come from one caller, REC {k[0]} Whale {k[1]} "
          f"(caller median {cmed[tag][k]:.3f} ms, signature {sig[tag]:.3f}); it is in the cue window of "
          f"{s1k} of {len(s1)} S=1 anchors")

    print(f"\n## Q6 heard codas within {BAND} ms of the wearer's signature (possible wearer codas)")
    n_all = 0
    ends = {"band": defaultdict(set), "band and within 5 s of a wearer coda": defaultdict(set)}
    for tag in recs:
        own_on = np.array([c["on"] for c in rows[tag] if c["f"] == 1])
        for c in heard[tag]:
            n_all += 1
            if np.isfinite(c["ipi"]) and abs(c["ipi"] - sig[tag]) <= BAND:
                ends["band"][tag].add(c["end"])
                if float(np.min(np.abs(own_on - c["on"]))) <= 5.0:
                    ends["band and within 5 s of a wearer coda"][tag].add(c["end"])
    print(f"heard codas on the {len(recs)} tags {n_all}")
    for name, e in ends.items():
        nc = sum(1 for t in recs for c in heard[t] if c["end"] in e[t])
        hit = [p for p in pts if p["t"] in e[p["tag"]]]
        q = [p for p in pts if p["t"] not in e[p["tag"]]]
        g, pn, n, _ = sc.summ(sc.score(q))
        print(f"{name}: heard codas {nc}; anchors set by one {len(hit)} (S=0 {sum(1 - p['S'] for p in hit)}, "
              f"S=1 {sum(p['S'] for p in hit)}); without those anchors {len(q)} anchors, S1 {sum(p['S'] for p in q)}, "
              f"gain {g:+.4f} ({pn}/{n})")
    own_on = sorted(c["on"] for c in rows["sw078a"] if c["f"] == 1)
    for c in heard["sw078a"]:
        if 3255 <= c["on"] <= 3270 and abs(c["ipi"] - sig["sw078a"]) <= BAND:
            prev = max((t for t in own_on if t < c["on"]), default=math.nan)
            nxt = min((t for t in own_on if t > c["on"]), default=math.nan)
            print(f"example: 078a {c['on']:.1f} s Focal 0 IPI {c['ipi']:.3f} (signature {sig['sw078a']:.3f}), "
                  f"wearer codas at {prev:.1f} and {nxt:.1f} s")

    print("\n## Q7 census rule (IPI - signature < -0.6, no floor) against the scorer's rule (0.8-4.5 ms, <=)")
    diff, edge, low = [], [], 0
    for tag in recs:
        cen = sum(np.isfinite(c["ipi"]) and c["ipi"] - sig[tag] < -THR for c in heard[tag])
        scr = sum(c["small"] for c in heard[tag])
        low += sum(np.isfinite(c["ipi"]) and c["ipi"] < sc.IPI_LO for c in heard[tag])
        edge += [f"{tag} {c['ipi']:.4f}" for c in heard[tag] if abs(c["ipi"] - (sig[tag] - THR)) < 1e-6]
        if cen != scr:
            diff.append(f"{tag} {cen} vs {scr}")
    print("tags where the counts differ: " + (", ".join(diff) if diff else "none")
          + f"; heard IPIs below {sc.IPI_LO} ms on these tags {low}; codas exactly on the threshold: "
          + (", ".join(edge) if edge else "none") + " (the scorer counts it through '<='; the census's strict '<'"
          + " counts it only through floating-point rounding of its subtraction)")

    print("\n## Q8 within-date residual by arm (R2 of small_caller_rise_review.py split; + = deeper than forecast)")
    X, y, s, d = sc.arrays(pts)
    for date in sc.scored(sc.score(pts)):
        te = d == date
        r = y[te] - sc.pred(sc.ols(X[~te], y[~te]), X[te])
        r1, r0 = r[s[te] == 1].mean(), r[s[te] == 0].mean()
        print(f"{date}: mean residual S=1 {r1:+.2f} m ({int(s[te].sum())}), S=0 {r0:+.2f} m "
              f"({int((s[te] == 0).sum())}), S=1 minus S=0 {r1 - r0:+.2f} m")


if __name__ == "__main__":
    main()
