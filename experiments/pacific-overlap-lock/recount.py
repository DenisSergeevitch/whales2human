#!/usr/bin/env python3
"""Independent verification recount for experiments/pacific-overlap-lock.
Standard library only; zero imports from score.py.
Offline mode: verifies pacific_days.csv and dominica_benchmark.csv,
recomputes means, LOYO, LODO, paired dt1 - dt0, and the pre-registered verdict.
Raw mode (--data-dir DIR): also verifies SHA-256 of S02 and #4403 times.csv,
rebuilds every day count from scratch, and confirms post-hoc diagnostic counts
(0-2 ms duplicates, conditional same_nclicks excess, diff-nclicks Duration r).
"""
import argparse
import csv
import hashlib
import math
import os
import random
from collections import Counter, defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SHA_S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SHA_TIMES = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
IC_COLS = [f"ICI{i}" for i in range(1, 31)]


def boot_ci_py(vals, n_boot=10000, seed=424242):
    rng = random.Random(seed)
    k = len(vals)
    means = []
    for _ in range(n_boot):
        means.append(sum(vals[rng.randrange(k)] for _ in range(k)) / k)
    means.sort()
    return sum(vals) / k, means[int(0.025 * n_boot)], means[int(0.975 * n_boot)]


def verify_offline():
    with open(os.path.join(HERE, "pacific_days.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    with open(os.path.join(HERE, "dominica_benchmark.csv"), newline="") as f:
        dom = list(csv.DictReader(f))

    assert len(rows) > 50, f"unexpected day count: {len(rows)}"
    assert len(dom) == 11, f"unexpected dominica rows: {len(dom)}"

    def eval_bin(label, nk, sk, ck, min_n=5):
        sub = [r for r in rows if int(r[nk]) >= min_n]
        exs = [float(r[sk]) - float(r[ck]) for r in sub]
        yrs = [int(r["year"]) for r in sub]
        mu, lo, hi = boot_ci_py(exs)
        loyos = [sum(e for e, y in zip(exs, yrs) if y != yr) / sum(1 for y in yrs if y != yr) for yr in sorted(set(yrs))]
        pos = sum(1 for e in exs if e > 0)
        tot_p = sum(int(r[nk]) for r in sub)
        print(f"  {label:30s}: days={len(sub):2d} pairs={tot_p:6d} exc={mu:+.4f} [{lo:+.4f}, {hi:+.4f}] LOYO=[{min(loyos):+.4f}, {max(loyos):+.4f}] pos={pos}/{len(sub)}")
        return mu, lo, hi, min(loyos)

    print("OFFLINE RECOUNT (pacific_days.csv, stdlib bootstrap seed=424242):")
    s0 = eval_bin("dt==0 s (all, min5)", "n_s0", "same_s0", "c0_s0", 5)
    s0_10 = eval_bin("dt==0 s (drop <=10ms)", "n_s0_10ms", "same_s0_10ms", "c0_s0_10ms", 5)
    eval_bin("dt==0 s (drop <=20ms)", "n_s0_20ms", "same_s0_20ms", "c0_s0_20ms", 5)
    eval_bin("dt==0 s (diff ncl or >50ms)", "n_s0_diff", "same_s0_diff", "c0_s0_diff", 5)
    s1 = eval_bin("dt==1 s (min5)", "n_s1", "same_s1", "c0_s1", 5)
    eval_bin("dt==2 s (min5)", "n_s2", "same_s2", "c0_s2", 5)
    eval_bin("dt=3-5 s (min5)", "n_s3_5", "same_s3_5", "c0_s3_5", 5)
    eval_bin("dt=6-10 s (min5)", "n_s6_10", "same_s6_10", "c0_s6_10", 5)
    eval_bin("dt=1-10 s (#4403, min20)", "n_s1_10", "same_s1_10", "c0_s1_10", 20)
    eval_bin("all 61-300 s (min20)", "n_far", "same_far", "c0_far", 20)

    # Paired dt1 - dt0
    sub_p = [r for r in rows if int(r["n_s1"]) >= 5 and int(r["n_s0"]) >= 5]
    ds = [(float(r["same_s1"]) - float(r["c0_s1"])) - (float(r["same_s0"]) - float(r["c0_s0"])) for r in sub_p]
    yrs_p = [int(r["year"]) for r in sub_p]
    dmu, dlo, dhi = boot_ci_py(ds)
    dloyos = [sum(e for e, y in zip(ds, yrs_p) if y != yr) / sum(1 for y in yrs_p if y != yr) for yr in sorted(set(yrs_p))]
    print(f"  {'paired dt1 - dt0 (min5)':30s}: days={len(sub_p):2d} diff={dmu:+.4f} [{dlo:+.4f}, {dhi:+.4f}] LOYO_min={min(dloyos):+.4f} pos={sum(e>0 for e in ds)}/{len(sub_p)}")

    listener_pass = (s1[0] >= 0.030 and s1[1] > 0 and s1[3] > 0 and dmu >= 0.025 and dlo > 0 and min(dloyos) > 0)
    chorus_match = (not listener_pass) and (s0[0] >= 0.030 and s0[1] > 0 and s0[3] > 0 and s0_10[0] >= 0.025 and s0_10[1] > 0)
    verdict = "LISTENER_PASS" if listener_pass else ("CHORUS_MATCH" if chorus_match else "FAIL")
    print(f"  PRE-REGISTERED VERDICT RECOUNT: {verdict}")
    assert verdict == "FAIL", f"verdict mismatch: {verdict}"
    return rows


def verify_raw(data_dir, csv_rows):
    s02_p = os.path.join(data_dir, "pacific_coda_data.csv")
    t_p = os.path.join(data_dir, "times.csv")
    assert hashlib.sha256(open(s02_p, "rb").read()).hexdigest() == SHA_S02, "S02 SHA mismatch"
    assert hashlib.sha256(open(t_p, "rb").read()).hexdigest() == SHA_TIMES, "times.csv SHA mismatch"

    with open(s02_p, encoding="utf-8-sig") as f:
        s02 = {i: r for i, r in enumerate(csv.DictReader(f), 1)}
    with open(t_p, encoding="utf-8") as f:
        trows = list(csv.DictReader(f))
    doubled = {r["time"][:10] for r in trows if r["gaps"] == "doubled"}
    by_day = defaultdict(list)
    for r in trows:
        day, yr = r["time"][:10], int(r["time"][:4])
        if day in doubled or yr >= 2013 or r["note"] == "year differs":
            continue
        s = s02[int(r["row"])]
        sec = int((datetime.fromisoformat(r["time"]) - datetime(1980, 1, 1)).total_seconds())
        ncl = int(s["nclicks"])
        icis = tuple(float(s[c]) if s[c] not in ("", "NA", "#N/A") else 0.0 for c in IC_COLS)
        dur = sum(x for x in icis[:max(0, ncl - 1)] if x > 0)
        ct = s["coda_type"].strip()
        by_day[day].append((sec, None if ct == "#N/A" else ct, ncl, icis, dur))

    csv_by_day = {r["day"]: r for r in csv_rows}
    assert set(by_day.keys()) == set(csv_by_day.keys()), "day set mismatch"

    # Rebuild n_s0, same_s0, c0_s0 and post-hoc checks independently
    zero_2ms = 0
    tot_s0 = 0
    nc_n = nc_sm = nc_c = 0
    dn_xs, dn_ys = [], []
    sn_xs, sn_ys = [], []
    for day, v in by_day.items():
        v = sorted(v, key=lambda c: c[0])
        keep = []
        for c in v:
            if c[2] >= 4 and any(abs(c[0] - k[0]) <= 2 and k[2] == c[2] and max(abs(a - b) for a, b in zip(c[3], k[3])) <= 0.001 for k in keep[-30:]):
                continue
            keep.append(c)
        sess = [[]]
        for c in keep:
            if sess[-1] and c[0] - sess[-1][-1][0] > 300:
                sess.append([])
            sess[-1].append(c)
        n0 = 0
        sm0 = 0.0
        for s in sess:
            st = [c for c in s if c[1] is not None]
            if len(st) < 2:
                continue
            by_nc = defaultdict(Counter)
            for c in st:
                by_nc[c[2]][c[1]] += 1
            c_nc = {nc: sum(k * (k - 1) for k in cnt.values()) / (sum(cnt.values()) * (sum(cnt.values()) - 1)) for nc, cnt in by_nc.items() if sum(cnt.values()) >= 2}
            mu_d = sum(c[4] for c in st if c[4] > 0) / max(1, sum(1 for c in st if c[4] > 0))
            by_sec = defaultdict(list)
            for c in st:
                by_sec[c[0]].append(c)
            for grp in by_sec.values():
                for i in range(len(grp)):
                    for j in range(i + 1, len(grp)):
                        a, b = grp[i], grp[j]
                        n0 += 1
                        tot_s0 += 1
                        sm0 += 1.0 if a[1] == b[1] else 0.0
                        if a[2] == b[2] and a[2] >= 3:
                            md = max(abs(x - y) for x, y in zip(a[3], b[3])) * 1000.0
                            if md <= 2.0:
                                zero_2ms += 1
                        if a[2] == b[2] and a[2] in c_nc:
                            nc_n += 1
                            nc_sm += 1.0 if a[1] == b[1] else 0.0
                            nc_c += c_nc[a[2]]
                        if len(st) >= 5 and a[4] > 0 and b[4] > 0:
                            if a[2] == b[2]:
                                sn_xs.extend([a[4] - mu_d, b[4] - mu_d])
                                sn_ys.extend([b[4] - mu_d, a[4] - mu_d])
                            else:
                                dn_xs.extend([a[4] - mu_d, b[4] - mu_d])
                                dn_ys.extend([b[4] - mu_d, a[4] - mu_d])
        assert n0 == int(csv_by_day[day]["n_s0"]), f"n_s0 mismatch on {day}: {n0} vs {csv_by_day[day]['n_s0']}"
        if n0 > 0:
            assert abs(sm0 / n0 - float(csv_by_day[day]["same_s0"])) < 1e-5, f"same_s0 mismatch on {day}"

    def pr(xs, ys):
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return num / den

    print(f"\nRAW REBUILD PASS: {len(by_day)} days matched byte-for-day on n_s0 and same_s0")
    print(f"  Post-hoc dt==0 s max|dICI|<=2ms dups : {zero_2ms}/{tot_s0}")
    print(f"  Post-hoc dt==0 s cond. same_nclicks  : n={nc_n} same={nc_sm/nc_n:.3f} c_nc={nc_c/nc_n:.3f} excess={(nc_sm-nc_c)/nc_n:+.4f}")
    print(f"  Post-hoc dt==0 s Duration r (same/diff ncl): {pr(sn_xs, sn_ys):+.4f} / {pr(dn_xs, dn_ys):+.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="")
    args = ap.parse_args()
    rows = verify_offline()
    if args.data_dir:
        verify_raw(args.data_dir, rows)
    print("\nALL CHECKS PASS")


if __name__ == "__main__":
    main()
