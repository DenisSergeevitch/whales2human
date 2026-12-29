#!/usr/bin/env python3
"""
Standalone Python stdlib-only independent verification script for
s19a-closing-decel-onset-lead. Re-implements data parsing, filtering,
partial correlations (via closed-form and Gram-Schmidt orthogonalization),
exact sign-flip permutations, within-date shuffle null, and bootstrap CIs
from scratch, then compares every metric against results.json.
"""

import argparse
import csv
import hashlib
import json
import math
import os
import random

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 20261229
N_SHUFFLES = 200
N_BOOT = 2000
TOL = 1e-10


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            buf = fh.read(1 << 16)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def parse_iso_date(s):
    d, m, y = s.strip().split("-")
    if m == "מרץ":
        m = "03"
    elif m == "מאי":
        m = "05"
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def med_sorted(arr):
    a = sorted(arr)
    k = len(a)
    return a[k // 2] if k % 2 == 1 else 0.5 * (a[k // 2 - 1] + a[k // 2])


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def mean_center(v):
    m = sum(v) / len(v)
    return [x - m for x in v]


def corr(x, y):
    xc = mean_center(x)
    yc = mean_center(y)
    nx = dot(xc, xc)
    ny = dot(yc, yc)
    if nx <= 1e-18 or ny <= 1e-18:
        return None
    return dot(xc, yc) / math.sqrt(nx * ny)


def gs_residual(target, covariates):
    """Independent Gram-Schmidt projection onto centered covariates."""
    r = mean_center(target)
    basis = []
    for cov in covariates:
        v = mean_center(cov)
        for b in basis:
            proj = dot(v, b)
            v = [vi - proj * bi for vi, bi in zip(v, b)]
        norm = math.sqrt(dot(v, v))
        if norm <= 1e-12:
            return None
        b = [vi / norm for vi in v]
        basis.append(b)
    for b in basis:
        proj = dot(r, b)
        r = [ri - proj * bi for ri, bi in zip(r, b)]
    return r


def partial_corr_1(x, y, z):
    """Closed-form 1-covariate partial correlation."""
    rxy = corr(x, y)
    rxz = corr(x, z)
    ryz = corr(y, z)
    if rxy is None or rxz is None or ryz is None:
        return None
    denom = math.sqrt(max(0.0, (1.0 - rxz * rxz) * (1.0 - ryz * ryz)))
    if denom <= 1e-15:
        return None
    return (rxy - rxz * ryz) / denom


def partial_corr_multi(x, y, zs):
    rx = gs_residual(x, zs)
    ry = gs_residual(y, zs)
    if rx is None or ry is None:
        return None, None, None
    return corr(rx, ry), rx, ry


def exact_sf_p(vals):
    u = len(vals)
    target = abs(sum(vals)) / u
    hits = 0
    for bits in range(1 << u):
        acc = 0.0
        for idx, v in enumerate(vals):
            acc += v if ((bits >> idx) & 1) else -v
        if abs(acc) / u >= target - 1e-15:
            hits += 1
    return hits / (1 << u)


def boot_ci95(vals):
    u = len(vals)
    rng = random.Random(SEED)
    out = sorted(sum(vals[rng.randrange(u)] for _ in range(u)) / u for _ in range(N_BOOT))
    return [out[int(0.025 * (N_BOOT - 1))], out[int(0.975 * (N_BOOT - 1))]]


def summarize(r_map, n_map):
    ds = sorted(r_map)
    vs = [r_map[d] for d in ds]
    u = len(vs)
    if u == 0:
        return {"U": 0, "turns": 0, "mean_r": None}
    m = sum(vs) / u
    lodo = [sum(vs[j] for j in range(u) if j != i) / (u - 1) for i in range(u)] if u > 1 else [m]
    return {
        "U": u,
        "turns": sum(n_map[d] for d in ds),
        "mean_r": m,
        "ci95": boot_ci95(vs),
        "sign_flip_p": exact_sf_p(vs),
        "neg": sum(1 for v in vs if v < 0.0),
        "pos": sum(1 for v in vs if v > 0.0),
        "lodo_min": min(lodo),
        "lodo_max": max(lodo),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="s19a.csv")
    ap.add_argument("--coda-pairs", default="tools/coda-pairs.csv")
    ap.add_argument("--results", default="experiments/s19a-closing-decel-onset-lead/results.json")
    ap.add_argument("--out", default="experiments/s19a-closing-decel-onset-lead/recount.txt")
    args = ap.parse_args()

    sha = file_sha256(args.data)
    assert sha == EXPECTED_SHA256, f"SHA mismatch: {sha}"

    rows = []
    raw_n = 0
    off_n = 0
    inv_n = 0
    with open(args.data, "r", encoding="utf-8-sig") as fh:
        for row_num, rec in enumerate(csv.DictReader(fh), start=1):
            raw_n += 1
            tag = (rec.get("Tag") or "").strip()
            try:
                t0 = float(rec["TsTo"])
                if not math.isfinite(t0):
                    raise ValueError
            except Exception:
                inv_n += 1
                continue
            if tag == "sw106a" and t0 >= 30625.0:
                off_n += 1
                continue
            try:
                nc = int(float(rec["nClicks"]))
                if nc < 2:
                    raise ValueError
                rname = (rec.get("REC") or "").strip()
                bout = (rec.get("Bout") or "").strip()
                whale = (rec.get("Whale") or "").strip()
                ctype = (rec.get("guy_coda_type") or "").strip()
                diso = parse_iso_date(rec["Date"])
                if not (tag and rname and bout and whale and ctype):
                    raise ValueError
                icis = [float(rec[f"ICI{j}"]) for j in range(1, nc)]
                if any((not math.isfinite(v)) or v <= 0.0 for v in icis):
                    raise ValueError
            except Exception:
                inv_n += 1
                continue
            f_str = (rec.get("Focal") or "").strip()
            dur = sum(icis)
            rows.append((row_num, diso, tag, rname, bout, whale, ctype, f_str != "" and float(f_str) == 1.0, t0, dur, t0 + dur, nc, icis))

    # One tag per date
    dt_counts = {}
    for r in rows:
        dt_counts.setdefault(r[1], {})
        dt_counts[r[1]][r[2]] = dt_counts[r[1]].get(r[2], 0) + 1
    sel_tag = {d: sorted(tc.items(), key=lambda x: (-x[1], x[0]))[0][0] for d, tc in dt_counts.items()}
    sel_set = set(sel_tag.values())
    kept = [r for r in rows if sel_tag[r[1]] == r[2]]

    rem_pairs = 0
    tot_pairs = 0
    if os.path.exists(args.coda_pairs):
        with open(args.coda_pairs, "r", encoding="utf-8-sig") as fh:
            for pr in csv.DictReader(fh):
                if (pr.get("table") or "").strip() == "S19A":
                    tot_pairs += 1
                    if (pr.get("tag") or "").strip() in sel_set and (pr.get("other_tag") or "").strip() in sel_set:
                        rem_pairs += 1

    # Group by (date, tag, rec, bout)
    buckets = {}
    for r in kept:
        buckets.setdefault((r[1], r[2], r[3], r[4]), []).append(r)

    def build_turns(allow_ov):
        out = []
        for k in sorted(buckets):
            seq = sorted(buckets[k], key=lambda r: (r[8], r[0]))
            for i in range(len(seq) - 1):
                A, B = seq[i], seq[i + 1]
                if A[5] == B[5] or A[11] < 4:
                    continue
                gap = B[8] - A[10]
                ogap = B[8] - A[8]
                if allow_ov:
                    if not (0.0 < ogap <= 5.0 and gap <= 5.0):
                        continue
                else:
                    if not (0.0 < gap <= 5.0):
                        continue
                icis = A[12]
                rho = math.log(icis[-1] / med_sorted(icis[:-1]))
                tp = None
                if i >= 1:
                    dtp = A[8] - seq[i - 1][8]
                    if 0.0 < dtp <= 10.0:
                        tp = math.log(dtp)
                out.append({
                    "date": A[1], "tag": A[2], "rec": A[3], "bout": A[4],
                    "rowA": A[0], "tA": A[8], "rho": rho, "Y": math.log(ogap),
                    "D": math.log(A[9]), "gap": gap, "ctype": A[6],
                    "focalB": B[7], "tp": tp,
                })
        return out

    prim = build_turns(False)
    ov_in = build_turns(True)
    ov_only = [t for t in ov_in if t["gap"] <= 0.0]

    by_d = {}
    for t in prim:
        by_d.setdefault(t["date"], []).append(t)

    p0_r, p0_n = {}, {}
    p1_r, p1_n, p1_res = {}, {}, {}
    g1_r, g1_n = {}, {}
    g2_r, g2_n = {}, {}
    g3_r, g3_n = {}, {}
    g4_r, g4_n = {}, {}
    rd_r, rd_n = {}, {}

    for d in sorted(by_d):
        ts = by_d[d]
        if len(ts) >= 5:
            xs = [t["rho"] for t in ts]
            ys = [t["Y"] for t in ts]
            ds = [t["D"] for t in ts]
            p0_r[d], p0_n[d] = corr(xs, ys), len(ts)
            rd_r[d], rd_n[d] = corr(xs, ds), len(ts)
            r1 = partial_corr_1(xs, ys, ds)
            rx = gs_residual(xs, [ds])
            ry = gs_residual(ys, [ds])
            assert abs(r1 - corr(rx, ry)) < 1e-12
            p1_r[d], p1_n[d], p1_res[d] = r1, len(ts), (rx, ry)

        # G1
        by_c = {}
        for t in ts:
            by_c.setdefault(t["ctype"], []).append(t)
        gx, gy, gd = [], [], []
        for grp in by_c.values():
            if len(grp) < 2:
                continue
            mx = sum(t["rho"] for t in grp) / len(grp)
            my = sum(t["Y"] for t in grp) / len(grp)
            md = sum(t["D"] for t in grp) / len(grp)
            for t in grp:
                gx.append(t["rho"] - mx)
                gy.append(t["Y"] - my)
                gd.append(t["D"] - md)
        if len(gx) >= 5:
            r = partial_corr_1(gx, gy, gd)
            if r is not None:
                g1_r[d], g1_n[d] = r, len(gx)

        # G2
        tp_ts = [t for t in ts if t["tp"] is not None]
        if len(tp_ts) >= 5:
            r, _, _ = partial_corr_multi(
                [t["rho"] for t in tp_ts],
                [t["Y"] for t in tp_ts],
                [[t["D"] for t in tp_ts], [t["tp"] for t in tp_ts]],
            )
            if r is not None:
                g2_r[d], g2_n[d] = r, len(tp_ts)

        # G3
        no61 = [t for t in ts if not t["rec"].startswith("sw061b00")]
        if len(no61) >= 5:
            r = partial_corr_1([t["rho"] for t in no61], [t["Y"] for t in no61], [t["D"] for t in no61])
            if r is not None:
                g3_r[d], g3_n[d] = r, len(no61)

        # G4
        fb = [t for t in ts if t["focalB"]]
        if len(fb) >= 5:
            r = partial_corr_1([t["rho"] for t in fb], [t["Y"] for t in fb], [t["D"] for t in fb])
            if r is not None:
                g4_r[d], g4_n[d] = r, len(fb)

    # G5
    rb = {}
    for t in prim:
        rb.setdefault((t["date"], t["tag"], t["rec"], t["bout"]), []).append(t)
    g5_d = {}
    for k in sorted(rb):
        s = sorted(rb[k], key=lambda t: (t["tA"], t["rowA"]))
        for i in range(len(s) - 1):
            g5_d.setdefault(k[0], []).append((s[i]["rho"], s[i + 1]["rho"], s[i]["Y"], s[i]["D"]))
    g5p_r, g5p_n, g5f_r, g5f_n = {}, {}, {}, {}
    for d in sorted(g5_d):
        ps = g5_d[d]
        if len(ps) >= 5:
            rp = partial_corr_1([p[0] for p in ps], [p[2] for p in ps], [p[3] for p in ps])
            rf = partial_corr_1([p[1] for p in ps], [p[2] for p in ps], [p[3] for p in ps])
            if rp is not None and rf is not None:
                g5p_r[d], g5p_n[d] = rp, len(ps)
                g5f_r[d], g5f_n[d] = rf, len(ps)

    # G6 & diag_overlap_only
    def run_p1_subset(tlist):
        bd = {}
        for t in tlist:
            bd.setdefault(t["date"], []).append(t)
        rm, nm = {}, {}
        for d in sorted(bd):
            ts = bd[d]
            if len(ts) >= 5:
                r = partial_corr_1([t["rho"] for t in ts], [t["Y"] for t in ts], [t["D"] for t in ts])
                if r is not None:
                    rm[d], nm[d] = r, len(ts)
        return rm, nm

    g6_r, g6_n = run_p1_subset(ov_in)
    g6o_r, g6o_n = run_p1_subset(ov_only)

    # Shuffle null
    p1_ds = sorted(p1_res)
    obs_p1 = sum(p1_r[d] for d in p1_ds) / len(p1_ds)
    rng = random.Random(SEED)
    nulls = []
    for _ in range(N_SHUFFLES):
        rs = []
        for d in p1_ds:
            rx, ry = p1_res[d]
            buf = rx[:]
            rng.shuffle(buf)
            rs.append(corr(buf, ry))
        nulls.append(sum(rs) / len(rs))
    null_mean = sum(nulls) / len(nulls)
    ge_neg = sum(1 for m in nulls if m <= obs_p1 + 1e-15)
    p_shuf = (1 + ge_neg) / (N_SHUFFLES + 1)

    recomputed = {
        "P0": summarize(p0_r, p0_n),
        "P1": summarize(p1_r, p1_n),
        "G1": summarize(g1_r, g1_n),
        "G2": summarize(g2_r, g2_n),
        "G3": summarize(g3_r, g3_n),
        "G4": summarize(g4_r, g4_n),
        "G5_past": summarize(g5p_r, g5p_n),
        "G5_future": summarize(g5f_r, g5f_n),
        "G6_overlap_incl": summarize(g6_r, g6_n),
        "diag_overlap_only": summarize(g6o_r, g6o_n),
        "diag_rho_vs_D": summarize(rd_r, rd_n),
    }

    with open(args.results, "r", encoding="utf-8") as fh:
        ref = json.load(fh)

    diffs = []
    checks = 0
    # Check counts
    count_pairs = [
        ("raw_rows", raw_n),
        ("excluded_sw106a_tagoff", off_n),
        ("excluded_invalid_fields", inv_n),
        ("valid_rows_all_tags", len(rows)),
        ("kept_rows_one_view", len(kept)),
        ("coda_pairs_s19a_total", tot_pairs),
        ("coda_pairs_s19a_remaining", rem_pairs),
        ("primary_turns_total", len(prim)),
        ("overlap_incl_turns_total", len(ov_in)),
        ("overlap_only_turns_total", len(ov_only)),
    ]
    for k, v in count_pairs:
        checks += 1
        if ref["counts"][k] != v:
            diffs.append((f"counts.{k}", ref["counts"][k], v, abs(ref["counts"][k] - v)))

    # Check all arms
    for arm_name, rec_arm in recomputed.items():
        ref_arm = ref["arms"][arm_name]
        for fld in ("U", "turns", "neg", "pos"):
            if fld in rec_arm:
                checks += 1
                if ref_arm[fld] != rec_arm[fld]:
                    diffs.append((f"{arm_name}.{fld}", ref_arm[fld], rec_arm[fld], abs(ref_arm[fld] - rec_arm[fld])))
        for fld in ("mean_r", "sign_flip_p", "lodo_min", "lodo_max"):
            if fld in rec_arm and rec_arm[fld] is not None:
                checks += 1
                dval = abs(ref_arm[fld] - rec_arm[fld])
                diffs.append((f"{arm_name}.{fld}", ref_arm[fld], rec_arm[fld], dval))
        if "ci95" in rec_arm and rec_arm["ci95"][0] is not None:
            for idx in (0, 1):
                checks += 1
                dval = abs(ref_arm["ci95"][idx] - rec_arm["ci95"][idx])
                diffs.append((f"{arm_name}.ci95[{idx}]", ref_arm["ci95"][idx], rec_arm["ci95"][idx], dval))

    # Check shuffle
    for k, v in [("null_mean_r", null_mean), ("p_shift_neg", p_shuf), ("ge_neg", ge_neg)]:
        checks += 1
        dval = abs(ref["p1_shuffle"][k] - v)
        diffs.append((f"p1_shuffle.{k}", ref["p1_shuffle"][k], v, dval))

    max_diff = max((d[3] for d in diffs), default=0.0)
    passed = (max_diff < TOL)
    status = "CHECK_PASS" if passed else "CHECK_FAIL"

    lines = [
        f"Independent stdlib-only recount status: {status}",
        f"Input SHA-256 verified: {sha}",
        f"Counts exact: raw={raw_n}, sw106a_tagoff={off_n}, kept_one_view={len(kept)}, primary_turns={len(prim)}, overlap_incl={len(ov_in)}",
        f"Cross-tag duplicates remaining (tools/coda-pairs.csv): {rem_pairs} / {tot_pairs}",
        f"Total scalar checks: {checks}",
        f"max_abs_diff: {max_diff:.3e} (tolerance: {TOL:.1e})",
        f"Verdict in results.json: {ref['decision']['verdict']}",
    ]
    out_txt = "\n".join(lines) + "\n"
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(out_txt)
    print(out_txt)
    if not passed:
        for item in diffs:
            if item[3] >= TOL:
                print("MISMATCH:", item)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
