#!/usr/bin/env python3
"""
Standalone stdlib-only independent verification script for coda-tempo-slope-following.
Re-implements SHA-256 verification, event parsing, slope calculation, LODO CV,
sensitivity checks, future mirror, and S05 frozen transfer directly from plan.md
without importing score.py, then compares every value against results.json.
"""

import csv
import hashlib
import json
import math
import os
import re
import sys

DATA_DIR = os.environ.get("W2H_DATA_DIR", "/tmp/w2h_data")
HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 1e-10


def check_sha(path, expected):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    assert h == expected, f"SHA mismatch for {path}: {h} != {expected}"
    return h


def slope_independent(icis):
    m = len(icis)
    if m < 3:
        return None
    xs = [i / (m - 1.0) for i in range(m)]
    ys = [math.log(v) for v in icis]
    mx = sum(xs) / m
    my = sum(ys) / m
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    var = sum((x - mx) ** 2 for x in xs)
    return cov / var


def solve_ols(X, y):
    """Normal equations (X^T X) b = X^T y via Cholesky/Gauss-Jordan for p <= 3."""
    p = len(X[0])
    n = len(y)
    G = [[0.0] * (p + 1) for _ in range(p)]
    for i in range(n):
        xi = X[i]
        yi = y[i]
        for r in range(p):
            G[r][p] += xi[r] * yi
            for c in range(p):
                G[r][c] += xi[r] * xi[c]
    for k in range(p):
        piv = max(range(k, p), key=lambda r: abs(G[r][k]))
        G[k], G[piv] = G[piv], G[k]
        pv = G[k][k]
        for c in range(k, p + 1):
            G[k][c] /= pv
        for r in range(p):
            if r != k:
                fac = G[r][k]
                for c in range(k, p + 1):
                    G[r][c] -= fac * G[k][c]
    return [G[r][p] for r in range(p)]


def parse_dataset(path, seg_col, spk_col, t_col, max_ici, is_s01):
    segs = {}
    with open(path, newline="", errors="replace") as f:
        r = csv.reader(f)
        hdr = next(r)
        i_seg = hdr.index(seg_col)
        i_spk = hdr.index(spk_col)
        i_t = hdr.index(t_col)
        i_icis = [hdr.index(f"ICI{k}") for k in range(1, max_ici + 1) if f"ICI{k}" in hdr]
        for row_idx, row in enumerate(r):
            seg = row[i_seg].strip()
            spk = row[i_spk].strip()
            ts = row[i_t].strip()
            if not seg or not spk or not ts:
                continue
            try:
                t0 = float(ts)
            except ValueError:
                continue
            if not math.isfinite(t0):
                continue
            icis = []
            for ic in i_icis:
                s = row[ic].strip()
                if s:
                    try:
                        v = float(s)
                        if math.isfinite(v) and v > 0.0:
                            icis.append(v)
                    except ValueError:
                        pass
            m = len(icis)
            t1 = t0 + sum(icis)
            if is_s01:
                mm = re.match(r"^(sw\d{3})", seg)
                grp = mm.group(1) if mm else seg.split("_")[0]
            else:
                grp = seg
            segs.setdefault(seg, []).append((t0, row_idx, t1, spk, m, slope_independent(icis), grp))

    events = []
    for seg in sorted(segs.keys()):
        arr = sorted(segs[seg], key=lambda z: (z[0], z[1]))
        prev_spk = {}
        n = len(arr)
        for i, cur in enumerate(arr):
            t0, ridx, t1, spk, m, sl, grp = cur
            p_rec = prev_spk.get(spk)
            prev_spk[spk] = cur
            if m < 3 or p_rec is None or p_rec[4] < 3:
                continue
            gap_pt = t0 - p_rec[2]
            if not (0.0 < gap_pt <= 30.0):
                continue
            best_o = None
            for j in range(i - 1, -1, -1):
                c = arr[j]
                if c[0] <= p_rec[0]:
                    break
                if c[3] == spk:
                    continue
                if c[2] < t0 and (t0 - c[2]) <= 10.0:
                    if best_o is None or c[2] > best_o[2] or (c[2] == best_o[2] and c[1] > best_o[1]):
                        best_o = c
            if best_o is None or best_o[4] < 3:
                continue
            fut_o = None
            for j in range(i + 1, n):
                c = arr[j]
                if c[0] > t1 + 10.0:
                    break
                if c[3] != spk and c[0] > t1 and c[4] >= 3:
                    fut_o = c
                    break
            events.append({
                "group": grp,
                "n_P": p_rec[4] + 1,
                "n_T": m + 1,
                "gap_OT": t0 - best_o[2],
                "S_P": p_rec[5],
                "S_O": best_o[5],
                "dS": sl - p_rec[5],
                "S_Ofut": fut_o[5] if fut_o is not None else None,
            })
    return events


def eval_lodo(events, o_field="S_O"):
    grps = sorted(set(e["group"] for e in events))
    tot_se0 = 0.0
    tot_se1 = 0.0
    per_g = {}
    for g in grps:
        te = [e for e in events if e["group"] == g]
        tr = [e for e in events if e["group"] != g]
        b0 = solve_ols([[1.0, e["S_P"]] for e in tr], [e["dS"] for e in tr])
        b1 = solve_ols([[1.0, e["S_P"], e[o_field]] for e in tr], [e["dS"] for e in tr])
        s0 = sum((e["dS"] - (b0[0] + b0[1] * e["S_P"])) ** 2 for e in te)
        s1 = sum((e["dS"] - (b1[0] + b1[1] * e["S_P"] + b1[2] * e[o_field])) ** 2 for e in te)
        tot_se0 += s0
        tot_se1 += s1
        m0 = s0 / len(te)
        m1 = s1 / len(te)
        per_g[g] = (len(te), m0, m1, m0 - m1)
    n = len(events)
    mse0 = tot_se0 / n
    mse1 = tot_se1 / n
    dmse = mse0 - mse1
    gain = 100.0 * dmse / mse0
    pos = sum(1 for g in grps if per_g[g][3] > 0.0)
    return n, len(grps), mse0, mse1, dmse, gain, pos, per_g


def main():
    res = json.load(open(os.path.join(HERE, "results.json")))
    checks = 0
    max_diff = 0.0

    def assert_eq(name, got, exp):
        nonlocal checks, max_diff
        checks += 1
        if isinstance(exp, int):
            assert got == exp, f"FAIL {name}: got {got} != exp {exp}"
        else:
            diff = abs(got - exp)
            if diff > max_diff:
                max_diff = diff
            assert diff <= TOL, f"FAIL {name}: got {got} != exp {exp} (diff={diff})"

    s01_p = os.path.join(DATA_DIR, "sperm-whale-dialogues.csv")
    s05_p = os.path.join(DATA_DIR, "Haifa_annotations.csv")
    check_sha(s01_p, res["inputs"]["S01_sha256"])
    check_sha(s05_p, res["inputs"]["S05_sha256"])
    checks += 2

    raw_s01 = parse_dataset(s01_p, "REC", "Whale", "TsTo", 28, True)
    assert_eq("s01_raw_qualifying", len(raw_s01), res["s01_exclusions"]["qualifying"])
    counts = {}
    for e in raw_s01:
        counts[e["group"]] = counts.get(e["group"], 0) + 1
    kept = sorted(g for g, c in counts.items() if c >= 5)
    s01 = [e for e in raw_s01 if e["group"] in kept]

    # Full OLS
    b0 = solve_ols([[1.0, e["S_P"]] for e in s01], [e["dS"] for e in s01])
    b1 = solve_ols([[1.0, e["S_P"], e["S_O"]] for e in s01], [e["dS"] for e in s01])
    assert_eq("M0_alpha", b0[0], res["s01_full_ols"]["M0_alpha"])
    assert_eq("M0_gamma_SP", b0[1], res["s01_full_ols"]["M0_gamma_SP"])
    assert_eq("M1_alpha", b1[0], res["s01_full_ols"]["M1_alpha"])
    assert_eq("M1_gamma_SP", b1[1], res["s01_full_ols"]["M1_gamma_SP"])
    assert_eq("M1_beta_SO", b1[2], res["s01_full_ols"]["M1_beta_SO"])

    # Main LODO
    n, ng, mse0, mse1, dmse, gain, pos, per_g = eval_lodo(s01, "S_O")
    assert_eq("lodo_n", n, res["s01_lodo"]["n_events"])
    assert_eq("lodo_ng", ng, res["s01_lodo"]["n_groups"])
    assert_eq("lodo_mse0", mse0, res["s01_lodo"]["mse0"])
    assert_eq("lodo_mse1", mse1, res["s01_lodo"]["mse1"])
    assert_eq("lodo_dmse", dmse, res["s01_lodo"]["delta_mse"])
    assert_eq("lodo_gain", gain, res["s01_lodo"]["gain_pct"])
    assert_eq("lodo_pos", pos, res["s01_lodo"]["pos_groups"])
    for g, (gn, gm0, gm1, gdm) in per_g.items():
        ref = res["s01_lodo"]["per_group"][g]
        assert_eq(f"g_{g}_n", gn, ref["n"])
        assert_eq(f"g_{g}_mse0", gm0, ref["mse0"])
        assert_eq(f"g_{g}_mse1", gm1, ref["mse1"])
        assert_eq(f"g_{g}_dmse", gdm, ref["delta_mse"])

    # Future mirror
    fm = [e for e in s01 if e["S_Ofut"] is not None]
    assert_eq("fm_n", len(fm), res["s01_future_mirror"]["n_matched"])
    _, _, pm0, pm1, pdm, pg, _, _ = eval_lodo(fm, "S_O")
    _, _, fm0, fm1, fdm, fg, _, _ = eval_lodo(fm, "S_Ofut")
    assert_eq("fm_past_dmse", pdm, res["s01_future_mirror"]["past_delta_mse"])
    assert_eq("fm_past_gain", pg, res["s01_future_mirror"]["past_gain_pct"])
    assert_eq("fm_fut_dmse", fdm, res["s01_future_mirror"]["future_delta_mse"])
    assert_eq("fm_fut_gain", fg, res["s01_future_mirror"]["future_gain_pct"])

    # Sensitivities
    lg = res["s01_sensitivity"]["lldo_dropped_group"]
    ln, _, lm0, lm1, ldm, lgain, lpos, _ = eval_lodo([e for e in s01 if e["group"] != lg], "S_O")
    assert_eq("lldo_n", ln, res["s01_sensitivity"]["lldo"]["n_events"])
    assert_eq("lldo_gain", lgain, res["s01_sensitivity"]["lldo"]["gain_pct"])
    assert_eq("lldo_pos", lpos, res["s01_sensitivity"]["lldo"]["pos_groups"])

    an, _, _, _, adm, again, apos, _ = eval_lodo([e for e in s01 if e["gap_OT"] >= 0.5], "S_O")
    assert_eq("arr_n", an, res["s01_sensitivity"]["arrival_ge_05s"]["n_events"])
    assert_eq("arr_gain", again, res["s01_sensitivity"]["arrival_ge_05s"]["gain_pct"])

    sn, _, _, _, sdm, sgain, spos, _ = eval_lodo([e for e in s01 if e["n_T"] == e["n_P"]], "S_O")
    assert_eq("same_n_n", sn, res["s01_sensitivity"]["same_nclicks"]["n_events"])
    assert_eq("same_n_gain", sgain, res["s01_sensitivity"]["same_nclicks"]["gain_pct"])

    # S05 Frozen transfer
    s05 = parse_dataset(s05_p, "Recording", "SegmentWhale", "TfS", 39, False)
    assert_eq("s05_n", len(s05), res["s05_transfer"]["n_events"])
    s05_grps = sorted(set(e["group"] for e in s05))
    assert_eq("s05_ng", len(s05_grps), res["s05_transfer"]["n_groups"])
    s05_se0 = sum((e["dS"] - (b0[0] + b0[1] * e["S_P"])) ** 2 for e in s05) / len(s05)
    s05_se1 = sum((e["dS"] - (b1[0] + b1[1] * e["S_P"] + b1[2] * e["S_O"])) ** 2 for e in s05) / len(s05)
    s05_dm = s05_se0 - s05_se1
    s05_gain = 100.0 * s05_dm / s05_se0
    assert_eq("s05_mse0", s05_se0, res["s05_transfer"]["mse0"])
    assert_eq("s05_mse1", s05_se1, res["s05_transfer"]["mse1"])
    assert_eq("s05_dmse", s05_dm, res["s05_transfer"]["delta_mse"])
    assert_eq("s05_gain", s05_gain, res["s05_transfer"]["gain_pct"])
    pos_recs = 0
    for g in s05_grps:
        sub = [e for e in s05 if e["group"] == g]
        gm0 = sum((e["dS"] - (b0[0] + b0[1] * e["S_P"])) ** 2 for e in sub) / len(sub)
        gm1 = sum((e["dS"] - (b1[0] + b1[1] * e["S_P"] + b1[2] * e["S_O"])) ** 2 for e in sub) / len(sub)
        if gm0 - gm1 > 0.0:
            pos_recs += 1
        ref_g = res["s05_transfer"]["per_group"][g]
        assert_eq(f"s05_{g}_n", len(sub), ref_g["n"])
        assert_eq(f"s05_{g}_dmse", gm0 - gm1, ref_g["delta_mse"])
    assert_eq("s05_pos_recs", pos_recs, res["s05_transfer"]["pos_groups"])

    print(f"INDEPENDENT CHECK PASSED: {checks}/{checks} checks matched (max_abs_diff = {max_diff:.3e})")


if __name__ == "__main__":
    main()
