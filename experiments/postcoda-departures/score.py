#!/usr/bin/env python3
"""Score the pre-registered primary hypothesis (6 to 12 min post-coda surface departures) and all
pre-registered controls & secondary diagnostics. Run ONCE after surface_words.txt is committed!

Primary frozen verdict rules (plan.md):
  HELD:      N >= 40 whole encounters, p_all <= 0.025, p_pre <= 0.05, p_since <= 0.05,
             p_eye <= 0.05, obs/exp_all >= 1.5 (and independent recount.py parity)
  NOT HELD:  N >= 40 whole encounters, upper 97.5% encounter-bootstrap CI of obs/exp_all < 2.0
             (and independent recount.py parity)
  UNDECIDED: anything else
"""
import argparse, csv, pathlib
import numpy as np

DRAWS = 100000
MIN_ENC = 40
ALPHA_ALL = 0.025
ALPHA_CTRL = 0.05
MIN_RATIO_HELD = 1.5
MAX_CI_NOT_HELD = 2.0
WEIGHTS_GULF = (-8.40, 1.63, 1.02)


def _load_encounters(moments_csv, turned=""):
    by = {}
    for r in csv.DictReader(open(moments_csv)):
        if r["turned"] == turned:
            by.setdefault(r["call"], []).append(r)
    E = []
    for call_id, rs in sorted(by.items()):
        m0 = [r for r in rs if int(r["moment"]) == 0]
        if m0 and int(m0[0]["whole"]) == 1:
            E.append(rs)
    return E


def _perm_within(E, val_fn, cond_fn=None, seed=1):
    g = np.random.default_rng(seed)
    obs = 0.0
    sims = np.zeros(DRAWS, dtype=np.float64)
    exp = 0.0
    used = 0
    for rs in E:
        vals = []
        v0 = None
        for r in rs:
            if int(r["whole"]) != 1:
                continue
            m = int(r["moment"])
            v = float(val_fn(r))
            if m == 0:
                v0 = v
                vals.append(v)
            elif cond_fn is None or cond_fn(r):
                vals.append(v)
        if v0 is not None and vals:
            obs += v0
            exp += float(np.mean(vals))
            sims += g.choice(vals, DRAWS)
            used += 1
    p = float((sims >= obs - 1e-9).mean()) if used else 1.0
    return obs, exp, p, used


def _perm_since(E, tol_s=180.0, seed=1):
    g = np.random.default_rng(seed)
    obs = 0.0
    exp = 0.0
    sims = np.zeros(DRAWS, dtype=np.float64)
    used = 0
    for rs in E:
        r0 = next(r for r in rs if int(r["moment"]) == 0)
        s0 = float(r0["s_since_up"]) if r0["s_since_up"] != "" else np.nan
        vals = []
        for r in rs:
            if int(r["whole"]) != 1:
                continue
            m = int(r["moment"])
            sm = float(r["s_since_up"]) if r["s_since_up"] != "" else np.nan
            same = (m == 0) or (
                (np.isfinite(s0) and np.isfinite(sm) and abs(sm - s0) <= tol_s)
                or (np.isnan(s0) and np.isnan(sm))
            )
            if same:
                vals.append(float(r["leave_6_12"]))
        if len(vals) >= 1:
            v0 = float(r0["leave_6_12"])
            obs += v0
            exp += float(np.mean(vals))
            sims += g.choice(vals, DRAWS)
            if len(vals) > 1:
                used += 1
    p = float((sims >= obs - 1e-9).mean())
    return obs, exp, p, used


def _ratio_ci(E, val_fn, seed=2):
    g = np.random.default_rng(seed)
    y_call = np.array([float(val_fn(next(r for r in rs if int(r["moment"]) == 0))) for rs in E])
    y_ctrl = np.array([np.mean([float(val_fn(r)) for r in rs if int(r["whole"]) == 1]) for rs in E])
    ratio = float(y_call.sum() / max(y_ctrl.sum(), 1e-9))
    idx = g.integers(0, len(E), (DRAWS, len(E)))
    br = y_call[idx].sum(1) / np.maximum(y_ctrl[idx].sum(1), 1e-9)
    lo, hi = np.percentile(br, [2.5, 97.5])
    return ratio, float(lo), float(hi)


def _blind_eye(key_csv, words_txt, seed=3):
    said = {}
    for line in open(words_txt):
        p = line.strip().split()
        if len(p) >= 2:
            said[p[0]] = int(p[1])
    pairs = {}
    for r in csv.DictReader(open(key_csv)):
        pairs.setdefault(r["call"], {})[float(r["moment"]) == 0.0] = said[r["number"]]
    c_vals = np.array([v[True] for v in pairs.values() if True in v and False in v], dtype=np.float64)
    o_vals = np.array([v[False] for v in pairs.values() if True in v and False in v], dtype=np.float64)
    d = c_vals - o_vals
    g = np.random.default_rng(seed)
    sims = (g.choice([-1.0, 1.0], (DRAWS, len(d))) * d).sum(1)
    p = float((sims >= d.sum() - 1e-9).mean()) if len(d) else 1.0
    return int(c_vals.sum()), int(o_vals.sum()), len(d), p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--moments", required=True)
    ap.add_argument("--surface-key", required=True)
    ap.add_argument("--surface-words", required=True)
    ap.add_argument("--voice-pairs", default="")
    args = ap.parse_args()

    E = _load_encounters(args.moments, turned="")
    E_turn = _load_encounters(args.moments, turned="turned")
    N = len(E)
    print(f"=== PRIMARY TEST: Surface departures 6 to 12 minutes after a coda (N = {N} whole encounters) ===\n")

    obs, exp_all, p_all, _ = _perm_within(E, lambda r: r["leave_6_12"])
    _, exp_pre, p_pre, _ = _perm_within(E, lambda r: r["leave_6_12"], cond_fn=lambda r: int(r["moment"]) <= -720)
    _, exp_since, p_since, n_since = _perm_since(E, tol_s=180.0)
    ratio, ci_lo, ci_hi = _ratio_ci(E, lambda r: r["leave_6_12"])
    eye_c, eye_o, n_eye, p_eye = _blind_eye(args.surface_key, args.surface_words)

    print(f"Observed 6-12 min departures at call : {obs:.0f}")
    print(f"a. All whole moments ([-36,+51]m)    : expected {exp_all:.2f}, ratio {ratio:.2f}x (95% CI {ci_lo:.2f} to {ci_hi:.2f}), p = {p_all:.4g}")
    print(f"b. Pre-call moments (<= -12m)        : expected {exp_pre:.2f}, p = {p_pre:.4g}")
    print(f"c. Surfacing-matched (since +/-3m)   : expected {exp_since:.2f} ({n_since}/{N} enc matched), p = {p_since:.4g}")
    print(f"d. Blind-eye echograms (6-12 min)    : {eye_c} call vs {eye_o} control ({n_eye} pairs), p = {p_eye:.4g}")

    held = (N >= MIN_ENC) and (p_all <= ALPHA_ALL) and (p_pre <= ALPHA_CTRL) and (p_since <= ALPHA_CTRL) and (p_eye <= ALPHA_CTRL) and (ratio >= MIN_RATIO_HELD)
    not_held = (N >= MIN_ENC) and (ci_hi < MAX_CI_NOT_HELD)
    verdict = "HELD" if held else ("NOT HELD" if not_held else "UNDECIDED")
    print(f"\nPRIMARY VERDICT (automated + blind eye; verify recount.py parity): {verdict}\n")

    print("=== PRE-REGISTERED CONTROLS & SECONDARY DIAGNOSTICS (no vote on Primary Verdict) ===")
    # 1. Time-reversed negative control
    t_obs, t_exp, t_p, _ = _perm_within(E_turn, lambda r: r["leave_6_12"])
    print(f"1. Time-reversed negative control (sign=-1, 6-12m): {t_obs:.0f} vs {t_exp:.2f}, p = {t_p:.4g}")

    # 2. Surfacing-matched tolerances (+/- 2m, +/- 5m, and no-prior-surfacing stratum)
    for tol in (120.0, 300.0):
        _, es, ps, ns = _perm_since(E, tol_s=tol)
        print(f"2. Surfacing-matched (+/-{tol/60:.0f}m): {obs:.0f} vs {es:.2f} ({ns}/{N} enc), p = {ps:.4g}")
    E_no_up = [rs for rs in E if next(r for r in rs if int(r["moment"]) == 0)["s_since_up"] == ""]
    E_has_up = [rs for rs in E if next(r for r in rs if int(r["moment"]) == 0)["s_since_up"] != ""]
    for lab, sub in (("no prior surfacing heard", E_no_up), ("prior surfacing heard", E_has_up)):
        if sub:
            o_s, e_s, p_s, _ = _perm_since(sub, tol_s=180.0)
            print(f"   Stratum [{lab}] (N={len(sub)}): {o_s:.0f} vs {e_s:.2f}, p = {p_s:.4g}")

    # 3. 0-15 min + Gulf Poisson forecast (T-2994 Count 1 comparison)
    o15, e15, p15, _ = _perm_within(E, lambda r: r["leave_0_15"])
    r15, lo15, hi15 = _ratio_ci(E, lambda r: r["leave_0_15"])
    f_raw = lambda r: np.exp(WEIGHTS_GULF[0] + WEIGHTS_GULF[1] * np.log1p(float(r["pieces"])) + WEIGHTS_GULF[2] * float(r["rising"]))
    far_obs = sum(float(r["leave_0_15"]) for rs in E for r in rs if int(r["whole"]) == 1 and abs(int(r["moment"])) >= 900)
    far_fc = sum(f_raw(r) for rs in E for r in rs if int(r["whole"]) == 1 and abs(int(r["moment"])) >= 900)
    scale = far_obs / max(far_fc, 1e-9)
    fc0 = sum(scale * f_raw(next(r for r in rs if int(r["moment"]) == 0)) for rs in E)
    p_pois = float((np.random.default_rng(1).poisson(fc0, DRAWS) >= o15).mean())
    print(f"3. Quarter-hour (0-15m, T-2994 Count 1): {o15:.0f} vs {e15:.2f} ctrl ({r15:.2f}x, {lo15:.2f}..{hi15:.2f}, p={p15:.4g}); scaled Gulf forecast {fc0:.2f} (scale={scale:.2f}, Poisson p={p_pois:.4g})")

    # 4. Beyond the first (6-12m and 0-15m)
    o_b6, e_b6, p_b6, _ = _perm_within(E, lambda r: max(0.0, float(r["leave_6_12"]) - 1.0))
    o_b15, e_b15, p_b15, _ = _perm_within(E, lambda r: max(0.0, float(r["leave_0_15"]) - 1.0))
    print(f"4. Beyond the first: 6-12m = {o_b6:.0f} vs {e_b6:.2f} (p={p_b6:.4g}); 0-15m = {o_b15:.0f} vs {e_b15:.2f} (p={p_b15:.4g})")

    # 5. Breakdown by ocean, site, deployment, and coda kind
    for field in ("ocean", "site", "deployment", "kind"):
        print(f"\n5. Breakdown by {field} (6-12 min):")
        vals = sorted({rs[0][field] for rs in E})
        for v in vals:
            sub = [rs for rs in E if rs[0][field] == v]
            osub, esub, psub, _ = _perm_within(sub, lambda r: r["leave_6_12"])
            print(f"   {v:20s}: N={len(sub):3d}, obs={osub:3.0f}, exp={esub:5.2f}, ratio={osub/max(esub,1e-9):5.2f}x, p={psub:.4g}")

    # 6. Leave-one-encounter-out (drop max-contributing encounter) & leave-one-site-out
    print("\n6. Dominance & sensitivity checks:")
    enc_obs = [(rs[0]["call"], int(next(r for r in rs if int(r["moment"]) == 0)["leave_6_12"])) for rs in E]
    top_call, top_n = max(enc_obs, key=lambda x: x[1])
    sub_no_top = [rs for rs in E if rs[0]["call"] != top_call]
    ont, ent, pnt, _ = _perm_within(sub_no_top, lambda r: r["leave_6_12"])
    print(f"   Drop top encounter ({top_call}, {top_n} dep): N={len(sub_no_top)}, obs={ont:.0f}, exp={ent:.2f}, p={pnt:.4g}")
    for s in sorted({rs[0]["site"] for rs in E}):
        sub = [rs for rs in E if rs[0]["site"] != s]
        if sub:
            os_, es_, ps_, _ = _perm_within(sub, lambda r: r["leave_6_12"])
            print(f"   Leave-out site {s:18s}: N={len(sub):3d}, obs={os_:3.0f}, exp={es_:5.2f}, p={ps_:.4g}")

    # 7. Secondary voice likeness (strictly paired on valid voice_likeness rows!)
    if args.voice_pairs and pathlib.Path(args.voice_pairs).exists():
        vrows = list(csv.DictReader(open(args.voice_pairs)))
        paired = [(float(r["voice_likeness"]), float(r["bg_likeness"])) for r in vrows if r["voice_likeness"] != "" and r["bg_likeness"] != ""]
        lks = [float(r["voice_likeness"]) for r in vrows if r["voice_likeness"] != ""]
        bgs = [bg for _, bg in paired]
        if lks:
            print(f"\n7. Secondary caller-vs-departing-whale voice likeness (6-12 min, n={len(lks)} of {len(vrows)} automated departures):")
            print(f"   Median likeness={np.median(lks):.3f} (mean {np.mean(lks):.3f}) vs paired same-encounter background median={np.median(bgs) if bgs else np.nan:.3f} (n_bg={len(bgs)})")


if __name__ == "__main__":
    main()
