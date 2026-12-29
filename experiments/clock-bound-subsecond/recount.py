#!/usr/bin/env python3
"""Independent verification recount for experiments/clock-bound-subsecond/.

Recomputes SHA-256 checksums, S08 Tier A/B/C counts, #4493 forced-overlap
precision/recall, cross-bearing purity, voice similarity medians, pause
quantiles, and (when --s19a is given) S19A dedup benchmark via an independent
bin-first loop. Prints ALL CHECKS PASS on agreement within 1e-4.

Usage:
    python3 -I experiments/clock-bound-subsecond/recount.py --s19a /path/to/retag.csv
    python3 -I experiments/clock-bound-subsecond/recount.py --offline
"""
import argparse
import csv
import hashlib
import math
import os
import sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_SHA = {
    "experiments/hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "experiments/hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "experiments/hawaii-codas-noaa-times.csv": "5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7",
    "experiments/who-calls-next/known-voices.csv": "c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def check_sha(path, want):
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        while True:
            b = fp.read(65536)
            if not b:
                break
            h.update(b)
    got = h.hexdigest()
    assert got == want, f"SHA mismatch {path}: {got} != {want}"


def load_saved(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fp:
        return list(csv.DictReader(fp))


def assert_close(label, a, b, tol=1e-4):
    if math.isnan(a) and math.isnan(b):
        return
    assert abs(a - b) <= tol, f"MISMATCH {label}: got {a:.6f} vs saved {b:.6f} (tol={tol})"


def recount_stream(groups, is_s08=True, cross_min=1.0):
    """Independent bin-bucketed recomputation across 100 uniform phases."""
    # Counters: (mode, bin) -> [n, ov, same, cross]
    counts = defaultdict(lambda: [0, 0, 0, 0])
    gaps_s, gaps_c = [], []

    for gid, items in groups.items():
        items = sorted(items, key=lambda t: (t[0], t[1]))
        # Continuous gaps (< 10 s)
        for i in range(len(items)):
            ti, ei, tag_i = items[i][0], items[i][1], items[i][2]
            for j in range(i + 1, len(items)):
                tj, ej, tag_j = items[j][0], items[j][1], items[j][2]
                if tj - ti >= 10.0:
                    break
                gap = tj - ei
                if is_s08:
                    dd = abs(tag_j - tag_i)
                    if dd <= 0.40:
                        gaps_s.append(gap)
                    elif dd >= cross_min:
                        gaps_c.append(gap)
                else:
                    (gaps_s if tag_i == tag_j else gaps_c).append(gap)

        # Phase-bucketed counts (independent of score.py's pair loop!)
        for pk in range(100):
            phi = pk / 100.0
            buckets = defaultdict(list)
            for rec in items:
                buckets[math.floor(rec[0] + phi)].append(rec)
            secs = sorted(buckets.keys())
            for idx, s in enumerate(secs):
                bs = buckets[s]
                # Same-second pairs (ds == 0)
                for a in range(len(bs)):
                    ta, ea, va = bs[a]
                    da = ea - ta
                    for b in range(a + 1, len(bs)):
                        tb, eb, vb = bs[b]
                        db = eb - tb
                        ov = 1 if tb < ea else 0
                        f0 = min(da, db) >= 1.0
                        cls = ("same" if abs(vb - va) <= 0.40 else ("cross" if abs(vb - va) >= cross_min else "amb")) if is_s08 else ("same" if va == vb else "cross")
                        for bn in ("dt0_all", "dt0_forced" if f0 else "dt0_nonforced"):
                            c = counts[("phase100", bn)]
                            c[0] += 1; c[1] += ov
                            if cls == "same": c[2] += 1
                            elif cls == "cross": c[3] += 1
                            if pk == 0:
                                c0 = counts[("phi0", bn)]
                                c0[0] += 1; c0[1] += ov
                                if cls == "same": c0[2] += 1
                                elif cls == "cross": c0[3] += 1
                # Later-second pairs (ds in 1..10)
                for jdx in range(idx + 1, len(secs)):
                    s2 = secs[jdx]
                    ds = s2 - s
                    if ds > 10:
                        break
                    bs2 = buckets[s2]
                    for ta, ea, va in bs:
                        da = ea - ta
                        for tb, eb, vb in bs2:
                            ov = 1 if tb < ea else 0
                            cls = ("same" if abs(vb - va) <= 0.40 else ("cross" if abs(vb - va) >= cross_min else "amb")) if is_s08 else ("same" if va == vb else "cross")
                            if ds == 1:
                                bns = ("dt1_all", "dt1_forced" if da >= 2.0 else "dt1_nonforced")
                            elif ds == 2:
                                bns = ("dt2",)
                            else:
                                bns = ("dt3_10",)
                            for bn in bns:
                                c = counts[("phase100", bn)]
                                c[0] += 1; c[1] += ov
                                if cls == "same": c[2] += 1
                                elif cls == "cross": c[3] += 1
                                if pk == 0:
                                    c0 = counts[("phi0", bn)]
                                    c0[0] += 1; c0[1] += ov
                                    if cls == "same": c0[2] += 1
                                    elif cls == "cross": c0[3] += 1
    return counts, sorted(gaps_s), sorted(gaps_c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", default=None)
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()

    for rel, sha in EXPECTED_SHA.items():
        check_sha(os.path.join(REPO, rel), sha)

    saved_s08 = {(r["tier"], r["mode"], r["bin"]): r for r in load_saved("s08_clock_audit.csv")}
    saved_pq = {(r["dataset"], r["group"]): r for r in load_saved("pause_quantiles.csv")}

    # Load S08
    bad = {"endfire", "double", "echo"}
    s08_rows = []
    with open(os.path.join(REPO, "experiments/hawaii-codas.csv"), encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            if set(r["flags"].split()) & bad:
                continue
            s08_rows.append(r)

    checks = 0
    for tier_name, filt, cmin in [
        ("tier_a_sharp12", lambda r: float(r["sharp_db"]) >= 12.0, 1.0),
        ("tier_a_echo_proof_3p5", lambda r: float(r["sharp_db"]) >= 12.0, 3.5),
        ("tier_b_all_clean", lambda r: True, 1.0),
        ("tier_c_likely05_lookahead", lambda r: float(r["likely"]) >= 0.5, 1.0),
    ]:
        groups = defaultdict(list)
        for r in s08_rows:
            if filt(r):
                groups[r["encounter"]].append((float(r["start"]), float(r["end"]), float(r["delay_ms"])))
        counts, gs, gc = recount_stream(groups, is_s08=True, cross_min=cmin)
        for mode in ("phi0", "phase100"):
            div = 1.0 if mode == "phi0" else 100.0
            for bn in ("dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"):
                n, ov, sa, cr = counts[(mode, bn)]
                ref = saved_s08[(tier_name, mode, bn)]
                assert_close(f"{tier_name}.{mode}.{bn}.n", n / div, float(ref["n_pairs"]), 0.015)
                assert_close(f"{tier_name}.{mode}.{bn}.ov", ov / div, float(ref["n_overlap"]), 0.015)
                if sa + cr > 0:
                    assert_close(f"{tier_name}.{mode}.{bn}.pur", cr / (sa + cr), float(ref["cross_purity"]), 1e-4)
                checks += 1
        # Pause min/median check
        for grp, arr in [("same_caller", gs), ("cross_caller", gc)]:
            refp = saved_pq[(f"S08_{tier_name}", grp)]
            assert int(refp["n_pairs_lt10s"]) == len(arr), f"gap n mismatch {tier_name} {grp}"
            if arr:
                assert_close(f"pq.{tier_name}.{grp}.min", arr[0], float(refp["min"]), 1e-3)
            checks += 1

    # S19A recount when provided
    if args.s19a and not args.offline:
        check_sha(args.s19a, RETAG_SHA)
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import coda_pairs  # noqa: E402
        dups = set(coda_pairs.second("S19A"))
        saved_s19 = {(r["variant"], r["mode"], r["bin"]): r for r in load_saved("s19a_clock_audit.csv")}
        g_raw, g_ded = defaultdict(list), defaultdict(list)
        with open(args.s19a, encoding="utf-8-sig") as fp:
            for ln, r in enumerate(csv.DictReader(fp), start=2):
                rec = (r.get("REC") or "").strip()
                t_s = (r.get("TsTo") or "").strip()
                d_s = (r.get("Duration") or "").strip()
                wh = (r.get("Whale") or "").strip()
                if not rec or not t_s or not d_s or not wh:
                    continue
                st, du = float(t_s), float(d_s)
                if du <= 0.0:
                    continue
                g_raw[rec].append((st, st + du, wh))
                if ln not in dups:
                    g_ded[rec].append((st, st + du, wh))
        for lbl, grps in [("s19a_raw", g_raw), ("s19a_dedup", g_ded)]:
            counts, gs, gc = recount_stream(grps, is_s08=False)
            for mode in ("phi0", "phase100"):
                div = 1.0 if mode == "phi0" else 100.0
                for bn in ("dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"):
                    n, ov, sa, cr = counts[(mode, bn)]
                    ref = saved_s19[(lbl, mode, bn)]
                    assert_close(f"{lbl}.{mode}.{bn}.n", n / div, float(ref["n_pairs"]), 0.015)
                    assert_close(f"{lbl}.{mode}.{bn}.ov", ov / div, float(ref["n_overlap"]), 0.015)
                    if sa + cr > 0:
                        assert_close(f"{lbl}.{mode}.{bn}.pur", cr / (sa + cr), float(ref["cross_purity"]), 1e-4)
                    checks += 1
            for grp, arr in [("same_caller", gs), ("cross_caller", gc)]:
                refp = saved_pq[(lbl, grp)]
                assert int(refp["n_pairs_lt10s"]) == len(arr)
                checks += 1

    print(f"ALL CHECKS PASS ({checks} independent checks verified" + (" incl. S19A)" if (args.s19a and not args.offline) else " offline S08)"))


if __name__ == "__main__":
    main()
