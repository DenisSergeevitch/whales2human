#!/usr/bin/env python3
"""Post-review diagnostics addressing @DenisSergeevitch's pre-scoring review on PR #3021.

Imports frozen audit.py unmodified (keeping plan.md, audit.py, fetch_s63w.py,
and inputs.sha256 byte-identical to pre-scoring commit ab30605b2) and quantifies:
  1. Point 1 (faint/absent second whale on C and D): false-D and +lag placebo
     rates of frozen classify_3d_sym on S2b_u_collide_4ch when W2's amplitude
     on unseen channels C and D is scaled by 1.00x (exact frozen baseline),
     0.25x (faint), or 0.00x (absent on C and D).
  2. Point 2 (Part 2 catalog independence): exact count of candidate catalog
     tracks removed by audit.py:909's dedup_u_earlier and drop_echoes_pooled_noamp,
     plus all 7 variants re-scored on completely unfiltered (raw merge_pulses)
     and V0-only (standard S.drop_echoes) cross-pair catalogs alongside frozen.

All outputs are strictly post-review exploratory diagnostics and do not modify
the frozen pre-registered verdicts (Claim 1: FAIL, Claim 2: FAIL).
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit as A  # noqa: E402


def run_s2b_cd_gain(S, X4, t0_bg, d0_bg, tpls, ref, gid_seed: int, cd_gain: float, fs=A.FS):
    """Exact copy of frozen audit.run_adversarial_4ch_s2b with W2 amplitude on C,D scaled by cd_gain."""
    if len(tpls) < 2:
        return dict(planted_pairs=0, w2_flagged_g50=0, w2_D=0, w2_F=0, w2_U=0, pl_plus=0)
    t0_a, d0_a = np.asarray(t0_bg, float), np.asarray(d0_bg, float)
    rng = np.random.default_rng(gid_seed + 9091)
    r_ch, nr_ch = (0, 1) if ref == 0 else (1, 0)
    Y4 = [x.copy() for x in X4]
    pre = int(0.0005 * fs)
    dur = len(X4[0]) / fs
    w2_truth = []
    for wi, st0 in enumerate(np.arange(2.0, dur - 3.0, 4.5)):
        i1 = int(rng.integers(len(tpls)))
        i2 = (i1 + 1 + int(rng.integers(len(tpls) - 1))) % len(tpls)
        wr1, wnr1 = tpls[i1]
        wr2, wnr2 = tpls[i2]
        sc = float(rng.uniform(1.1, 1.5))
        pace = float(rng.uniform(0.065, 0.105))
        ts1 = st0 + np.concatenate([[0.0], np.cumsum(pace * (1.0 + 0.04 * rng.standard_normal(11)))])
        lag = float(rng.uniform(0.006, 0.018))
        if wi % 2 == 0:
            ts2 = ts1 + lag + np.linspace(-0.00065, 0.00065, len(ts1))
            g1, g2 = 1.5, 1.0
        else:
            ts2 = ts1 + lag + rng.uniform(-0.0003, 0.0003, size=len(ts1))
            g1, g2 = 1.0, 1.25
        bg_d = d0_a[(t0_a >= st0 - 2.0) & (t0_a <= st0 + 3.0)]
        d12_1 = None
        for _ in range(30):
            cand_d = float(rng.uniform(-0.025, 0.025))
            cand_d2 = cand_d - lag
            s_c1 = -cand_d if ref else cand_d
            s_c2 = -cand_d2 if ref else cand_d2
            if abs(cand_d) < 0.002 or abs(cand_d2) < 0.002 or abs(cand_d2) > 0.045:
                continue
            if len(bg_d) == 0 or (np.min(np.abs(bg_d - s_c1)) > 0.003 and np.min(np.abs(bg_d - s_c2)) > 0.003):
                d12_1 = cand_d
                break
        if d12_1 is None:
            continue
        d12_2 = d12_1 - lag
        dC_1 = float(rng.uniform(-0.020, 0.010))
        dD_1 = dC_1 + float(rng.uniform(-0.012, 0.012))
        dC_2 = dC_1 + (0.012 if dC_1 < 0 else -0.012)
        dD_2 = dC_2 + (dD_1 - dC_1) + (0.010 if (dD_1 - dC_1) < 0 else -0.010)
        for ti in ts1:
            A.add_pulse(Y4[r_ch], ti, wr1, pre, sc * g1, fs)
            A.add_pulse(Y4[nr_ch], ti + d12_1, wnr1, pre, sc * g1, fs)
            A.add_pulse(Y4[2], ti + dC_1, wr1, pre, sc * g1, fs)
            A.add_pulse(Y4[3], ti + dD_1, wnr1, pre, sc * g1, fs)
        for ti in ts2:
            A.add_pulse(Y4[r_ch], ti, wr2, pre, sc * g2, fs)
            A.add_pulse(Y4[nr_ch], ti + d12_2, wnr2, pre, sc * g2, fs)
            if cd_gain > 0.0:
                A.add_pulse(Y4[2], ti + dC_2, wr2, pre, sc * g2 * cd_gain, fs)
                A.add_pulse(Y4[3], ti + dD_2, wnr2, pre, sc * g2 * cd_gain, fs)
        w2_truth.append(dict(ts2=ts2, d12_2=(-d12_2 if ref else d12_2)))

    B4_y = [S.band(x, fs) for x in Y4]
    Ry = S.separate(Y4[0], Y4[1], fs, r=ref)
    t, d, s, lvl = A.tracks_to_table(Ry["t"], Ry["amp"], Ry["tracks"], ref, S.MINTR)
    res = dict(planted_pairs=len(w2_truth), w2_flagged_g50=0, w2_D=0, w2_F=0, w2_U=0, pl_plus=0)
    if len(t) < 20:
        return res
    gd = A.analyze_ghosts_exact(t, d, s, lvl, +1 if ref == 0 else -1)
    pk = np.rint(np.array(t) * fs).astype(int)
    curC, valC, L = A.gcc_curves(S, B4_y[r_ch], B4_y[2], pk, fs, A.MAXLAG_4CH)
    curD, valD, _ = A.gcc_curves(S, B4_y[r_ch], B4_y[3], pk, fs, A.MAXLAG_4CH)
    for w2 in w2_truth:
        best_si, best_h = None, 0
        for si, idxs in gd["src_clicks"].items():
            if abs(float(median(d[i] for i in idxs)) - w2["d12_2"]) > 0.0015:
                continue
            h = sum(1 for x in w2["ts2"] if np.any(np.abs(np.array([t[i] for i in idxs]) - x) <= 0.0020))
            if h > best_h:
                best_h, best_si = h, si
        if best_si is None or best_h < 5 or best_si not in gd["g50"]:
            continue
        res["w2_flagged_g50"] += 1
        ps = gd["primary_leader"].get(best_si)
        if ps is None:
            res["w2_U"] += 1
            continue
        cat, pl, _, _, _, _ = A.classify_3d_sym(B4_y, (2, 3), t, gd, curC, valC, curD, valD, L, best_si, ps, True, fs)
        res["w2_" + cat] += 1
        res["pl_plus"] += int(pl)
    return res


def build_catalogs_ablation(S, B4, cat_pidx, eval_pidx, eval_ref, fs=A.FS):
    """Build raw, V0-only, post-u, and frozen cross-pair catalogs from cat_pidx."""
    Bc = [B4[cat_pidx[0]], B4[cat_pidx[1]]]
    Det = [S.detect(b, fs) for b in Bc]
    cref = int(Det[1][2] > Det[0][2])
    pk, amp, _ = Det[cref]
    t = pk / fs
    z = [np.unique(d[0][S.buzz(d[0] / fs)] // (2 * fs)) for d in Det]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z))
    pk, amp, t = pk[ok], amp[ok], t[ok]
    if len(t) < 20:
        return dict(raw=[], v0_std=[], after_u=[], frozen=[], counts=(0, 0, 0, 0))

    cand = S.delays(Bc[cref], Bc[1 - cref], pk, fs)
    tr_raw = S.merge_pulses(t, amp, S.rescue(t, amp, S.label(t, cand), Det[1 - cref][0] / fs, cand))
    tr_v0 = S.drop_echoes(t, amp, tr_raw)
    tr_u = A.dedup_u_earlier(t, tr_raw, S.MINTR)
    tr_frozen = A.drop_echoes_pooled_noamp(t, tr_u, S.MINTR, S.ECHO)

    r_cat = cat_pidx[cref]
    e0, e1 = eval_pidx

    def project(tr_list):
        events = []
        for q, _ in tr_list:
            if len(q) < 8:
                continue
            ts = t[q]
            pkq = np.rint(ts * fs).astype(int)
            c0 = S.delays(B4[r_cat], B4[e0], pkq, fs)
            c1 = S.delays(B4[r_cat], B4[e1], pkq, fs)
            m0 = A.cluster_mode([[x[0] for x in c[:4] if x[1] >= 0.12] for c in c0])
            m1 = A.cluster_mode([[x[0] for x in c[:4] if x[1] >= 0.12] for c in c1])
            if m0 is None or m1 is None:
                continue
            cohs = [A.pair_coh(B4[e0], B4[e1], float(ti) + m0, float(ti) + m1, fs) for ti in A.sample_idxs(list(ts), 16)]
            if not cohs or median(cohs) < A.COH_MIN:
                continue
            d_eval_signed = m1 - m0
            t_eval_ref = ts + (m0 if eval_ref == 0 else m1)
            events.append(dict(t_ref=t_eval_ref, d_signed=d_eval_signed, t0=float(t_eval_ref[0]), t1=float(t_eval_ref[-1])))
        return events

    return dict(
        raw=project(tr_raw),
        v0_std=project(tr_v0),
        after_u=project(tr_u),
        frozen=project(tr_frozen),
        counts=(
            sum(1 for q, _ in tr_raw if len(q) >= 8),
            sum(1 for q, _ in tr_v0 if len(q) >= 8),
            sum(1 for q, _ in tr_u if len(q) >= 8),
            sum(1 for q, _ in tr_frozen if len(q) >= 8),
        ),
    )


def worker(task):
    audio_dir_s, repo_root_s, g, sha_map = task
    audio_dir = Path(audio_dir_s)
    repo_root = Path(repo_root_s)
    sys.path.insert(0, str(repo_root / "experiments/watkins-masters"))
    import separate as S

    gid, date, stems = g["gid"], g["date"], g["stems"]
    X4 = A.load_4ch_verified(audio_dir, stems, sha_map)
    B4 = [S.band(x, A.FS) for x in X4]

    out = dict(gid=gid, date=date, pairs=[], s2b={})
    t0_12, d0_12 = [], []
    p12_trusted = False

    for pname, pidx, oidx in (("12", (0, 1), (2, 3)), ("34", (2, 3), (0, 1))):
        Xp = [X4[pidx[0]], X4[pidx[1]]]
        Bp = [B4[pidx[0]], B4[pidx[1]]]
        ref, _n_det, vmap = A.run_all_variants_pair(S, Bp, A.FS)
        trusted, _real_g, _ch_g = A.compute_trust_gate(S, Xp, vmap["V0_base"], A.FS)
        t0, amp0, tr0 = vmap["V0_base"]
        t, d, _, _ = A.tracks_to_table(t0, amp0, tr0, ref, S.MINTR)
        if pname == "12":
            t0_12, d0_12 = t, d
            p12_trusted = trusted
        if not trusted:
            continue

        cats = build_catalogs_ablation(S, B4, oidx, pidx, ref, A.FS)
        evals = {}
        for cname in ("raw", "v0_std", "frozen"):
            evals[cname] = {
                vn: A.eval_variant_on_catalog(cats[cname], vmap[vn][0], vmap[vn][2], ref, S.MINTR)
                for vn in A.VARIANTS
            }
        out["pairs"].append(dict(
            pair_id=f"{gid}_{pname}",
            date=date,
            tr8_counts=cats["counts"],
            ev_counts=(len(cats["raw"]), len(cats["v0_std"]), len(cats["after_u"]), len(cats["frozen"])),
            evals=evals,
        ))

    if p12_trusted:
        tpls, ref12 = A.extract_templates_4ch(S, X4, B4, A.FS)
        if tpls:
            gid_seed = int(hashlib.sha256(gid.encode()).hexdigest()[:8], 16) % 100000
            for gain in (1.0, 0.25, 0.0):
                out["s2b"][gain] = run_s2b_cd_gain(S, X4, t0_12, d0_12, tpls, ref12, gid_seed, gain, A.FS)
    return out


def summarize_catalog(pairs, cname):
    dates = sorted(set(p["date"] for p in pairs))
    rows = {}
    for vn in A.VARIANTS:
        n_ev = sum(p["evals"][cname][vn]["n_ev"] for p in pairs)
        matched = sum(p["evals"][cname][vn]["matched"] for p in pairs)
        excess = sum(p["evals"][cname][vn]["excess"] for p in pairs)
        dtot = sum(p["evals"][cname][vn]["dual_tot"] for p in pairs)
        dboth = sum(p["evals"][cname][vn]["dual_both"] for p in pairs)
        cov_pool = 100.0 * matched / max(1, n_ev)
        ex_pool = 100.0 * excess / max(1, n_ev)
        d_covs, d_exs = [], []
        for dt in dates:
            sub = [p for p in pairs if p["date"] == dt]
            ne = sum(p["evals"][cname][vn]["n_ev"] for p in sub)
            if ne > 0:
                d_covs.append(100.0 * sum(p["evals"][cname][vn]["matched"] for p in sub) / ne)
                d_exs.append(100.0 * sum(p["evals"][cname][vn]["excess"] for p in sub) / ne)
        cov_deq = sum(d_covs) / len(d_covs) if d_covs else 0.0
        ex_deq = sum(d_exs) / len(d_exs) if d_exs else 0.0
        rows[vn] = dict(
            n_ev=n_ev, matched=matched, cov_pool=cov_pool, cov_deq=cov_deq,
            excess=excess, ex_pool=ex_pool, ex_deq=ex_deq, dtot=dtot, dboth=dboth,
        )
    return rows


def main():
    ap = argparse.ArgumentParser(description="Post-review diagnostics for PR #3021")
    ap.add_argument("audio_dir", type=Path)
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--role", choices=("development", "scoring"), required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    t0 = time.time()
    groups, sha_map = A.load_groups_and_hashes(args.repo_root, args.role)
    tasks = [(str(args.audio_dir), str(args.repo_root), g, sha_map) for g in groups]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(worker, tasks))

    pairs = [p for r in results for p in r["pairs"]]
    s2b_groups = [r for r in results if r["s2b"]]

    print(f"=== POST-REVIEW DIAGNOSTICS (role={args.role}, groups={len(groups)}, trusted_pairs={len(pairs)}, p12_trusted_groups={len(s2b_groups)}) ===")
    print()
    print("--- DIAGNOSTIC 1 (Denis Point 1): S2b_u_collide_4ch with W2 amplitude on C,D scaled ---")
    print("cd_gain  planted  flagged_g50  w2_D (rate)     w2_F (rate)     w2_U  pl_plus")
    for gain in (1.0, 0.25, 0.0):
        pl = sum(r["s2b"][gain]["planted_pairs"] for r in s2b_groups)
        fg = sum(r["s2b"][gain]["w2_flagged_g50"] for r in s2b_groups)
        wd = sum(r["s2b"][gain]["w2_D"] for r in s2b_groups)
        wf = sum(r["s2b"][gain]["w2_F"] for r in s2b_groups)
        wu = sum(r["s2b"][gain]["w2_U"] for r in s2b_groups)
        pp = sum(r["s2b"][gain]["pl_plus"] for r in s2b_groups)
        print(f"{gain:6.2f}x  {pl:7d}  {fg:11d}  {wd:4d} ({100.0*wd/max(1,fg):5.1f}%)  {wf:4d} ({100.0*wf/max(1,fg):5.1f}%)  {wu:4d}  {pp:7d}")

    print()
    print("--- DIAGNOSTIC 2 (Denis Point 2): Part 2 catalog filter accounting & unfiltered re-scoring ---")
    tr_raw = sum(p["tr8_counts"][0] for p in pairs)
    tr_v0 = sum(p["tr8_counts"][1] for p in pairs)
    tr_u = sum(p["tr8_counts"][2] for p in pairs)
    tr_fr = sum(p["tr8_counts"][3] for p in pairs)
    ev_raw = sum(p["ev_counts"][0] for p in pairs)
    ev_v0 = sum(p["ev_counts"][1] for p in pairs)
    ev_u = sum(p["ev_counts"][2] for p in pairs)
    ev_fr = sum(p["ev_counts"][3] for p in pairs)
    print(f"Candidate >=8-click tracks on cat_pidx: raw={tr_raw}, V0(drop_echoes)={tr_v0} (-{tr_raw-tr_v0}), after_dedup_u={tr_u} (-{tr_raw-tr_u}), frozen(+noamp_echo)={tr_fr} (-{tr_u-tr_fr}, total -{tr_raw-tr_fr})")
    print(f"Projected 4-ch coherent catalog events: raw={ev_raw}, V0(drop_echoes)={ev_v0} (-{ev_raw-ev_v0}), after_dedup_u={ev_u} (-{ev_raw-ev_u}), frozen(+noamp_echo)={ev_fr} (-{ev_u-ev_fr}, total -{ev_raw-ev_fr})")

    for cname, label in (
        ("raw", "UNFILTERED raw merge_pulses catalog (no echo filter, no u-filter)"),
        ("v0_std", "V0-only standard S.drop_echoes catalog (no V3 filters)"),
        ("frozen", "Frozen audit.py:909 catalog (dedup_u_earlier + drop_echoes_pooled_noamp)"),
    ):
        rows = summarize_catalog(pairs, cname)
        v0, v3 = rows["V0_base"], rows["V3_uwave_echo"]
        cov_drop_p = v0["cov_pool"] - v3["cov_pool"]
        cov_drop_d = v0["cov_deq"] - v3["cov_deq"]
        ex_red_p = 100.0 * (v0["ex_pool"] - v3["ex_pool"]) / max(v0["ex_pool"], 1e-12)
        ex_red_d = 100.0 * (v0["ex_deq"] - v3["ex_deq"]) / max(v0["ex_deq"], 1e-12)
        print()
        print(f"  [{label}] n_ev={v0['n_ev']}, dual_pairs={v0['dtot']}")
        for vn in A.VARIANTS:
            r = rows[vn]
            print(f"    {vn:15s}: cov={r['matched']:3d}/{r['n_ev']:3d} ({r['cov_pool']:5.1f}%, deq={r['cov_deq']:5.1f}%) | ex/100={r['ex_pool']:5.1f} ({r['excess']:4d}, deq={r['ex_deq']:5.1f}) | dual={r['dboth']:2d}/{r['dtot']:3d}")
        print(f"    -> V3 vs V0: cov_drop={cov_drop_d:+.1f} pp deq / {cov_drop_p:+.1f} pp pool | ex/100_red={ex_red_d:.1f}% deq / {ex_red_p:.1f}% pool")
    print(f"\nElapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
