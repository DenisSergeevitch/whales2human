#!/usr/bin/env python3
"""Stage B: Stream [-68, +72] min transiently around each blind-eye-verified anchor call,
compute HARP-rest-aware departures (forward & time-reversed), 30 shifted moments, surfacing-cycle
('since') timestamps, compact echogram arrays (for blind surface cards + independent recount),
and secondary caller-vs-departing-whale voice profiles.

Raw audio is NEVER kept on disk; only compact derived arrays go to --cache (outside Git).
"""
import argparse, csv, multiprocessing as mp, pathlib, time
import numpy as np
import core as C


def _worker_init():
    C.clicks(np.random.default_rng(0).normal(size=C.FS * 2).astype("f4") * 1e-3)


def select_anchors(calls_csv, call_key_csv, call_words_txt):
    """Select the 1st eye-verified ('call') readable coda per encounter (lowest clutter, then clock)."""
    num_to_call = {r["number"].strip(): r["call"].strip() for r in csv.DictReader(open(call_key_csv))}
    verdict = {}
    for line in open(call_words_txt):
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0] in num_to_call:
            verdict[num_to_call[parts[0]]] = parts[1].lower()

    by_enc = {}
    for r in csv.DictReader(open(calls_csv)):
        if r["readable"] == "1":
            by_enc.setdefault(int(r["encounter"]), []).append(r)

    anchors = []
    excluded = []
    for eid, cs in sorted(by_enc.items()):
        cs.sort(key=lambda r: (float(r["clutter"]), float(r["clock"])))
        chosen = None
        for r in cs[:5]:
            if verdict.get(r["call"]) == "call":
                chosen = r
                break
        if chosen is not None:
            anchors.append(chosen)
        else:
            excluded.append((eid, cs[0]["deployment"], [verdict.get(r["call"], "unreviewed") for r in cs[:5]]))
    return anchors, excluded


def _process_anchor(args):
    anchor, dep_row, file_list, cache_dir, shapes_dir = args
    call_id = anchor["call"]
    dep = anchor["deployment"]
    H = float(dep_row["hydrophone_depth_m"])
    clock_mid = float(anchor["clock_mid"])
    t0 = time.time()

    z = C.span_harp_aware(file_list, clock_mid, before=C.BEFORE_S, after=C.TOTAL_S - C.BEFORE_S, keep_shapes=True)
    n_cols = int(C.TOTAL_S / C.COLUMN)
    hole = np.array([(q == 0).mean() > 0.95 for q in np.array_split(z["L"], n_cols)])

    Af, Nf = C.echo_table(z, C.TOTAL_S, sign=1)
    At, Nt = C.echo_table(z, C.TOTAL_S, sign=-1)

    dep_f = C.find_departures(Af, Nf, H)
    dep_t = C.find_departures(At, Nt, H)
    P_f = C.echo_pieces(Af, Nf)
    P_t = C.echo_pieces(At, Nt)

    # Save compact L, t, s & A, N to scratch cache (for blind surface cards + independent recount!)
    cache_dir = pathlib.Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe = call_id.replace(":", "__").replace("@", "_")
    np.savez_compressed(cache_dir / f"{safe}_Lts.npz", L=z["L"], t=z["t"], s=z["s"].astype("f4"), before=C.BEFORE_S, H=H)
    np.savez_compressed(cache_dir / f"{safe}_AN.npz", A=Af, N=Nf)

    # Build departures rows (relative to anchor call middle, in seconds)
    dep_rows = []
    for turned_label, deps in (("", dep_f), ("turned", dep_t)):
        for x in deps:
            t_rel = x[0] * C.COLUMN - C.BEFORE_S
            dep_rows.append(dict(
                encounter=anchor["encounter"], call=call_id, deployment=dep,
                ocean=dep_row["ocean"], site=dep_row["site"], kind=anchor["kind"],
                turned=turned_label, s_after_call=round(t_rel, 1),
                score=round(x[1], 2), s1=round(x[2], 2), s2=round(x[3], 2),
                s3=round(x[4], 2), s4=round(x[5], 2), away_m=round(x[6], 0), speed_ms=round(x[7], 3),
            ))

    # Build 30 shifted moments (forward & turned)
    mom_rows = []
    for turned_label, deps, P in (("", dep_f, P_f), ("turned", dep_t, P_t)):
        at_s = np.array([x[0] * C.COLUMN for x in deps], dtype=np.float64)
        up_s = P[P[:, 1] <= -C.SLOPE + 1e-6, 0] if len(P) else np.zeros(0)
        for m_rel in C.MOMENTS:
            s = float(m_rel + C.BEFORE_S)
            c0 = max(0, int((s - C.KNOWN_S - 1800.0) / C.COLUMN))
            c1 = min(n_cols, int((s + C.QUARTER_S + 240.0) / C.COLUMN))
            whole = int(not hole[c0:c1].any())
            half = (P[:, 0] > s - C.KNOWN_S - 1800.0) & (P[:, 0] <= s - C.KNOWN_S) if len(P) else np.zeros(0, bool)
            late = half & (P[:, 0] > s - C.KNOWN_S - C.QUARTER_S) if len(P) else np.zeros(0, bool)
            n_pieces = int(half.sum())
            rising = float((P[late, 1] <= -C.SLOPE + 1e-6).sum() / (late.sum() + 3)) if len(P) else 0.0
            prev_up = up_s[up_s <= s - C.KNOWN_S]
            s_since_up = f"{s - float(prev_up.max()):.0f}" if len(prev_up) else ""
            l_612 = int(((at_s > s + C.WHEN_6_12[0]) & (at_s <= s + C.WHEN_6_12[1])).sum())
            l_015 = int(((at_s > s) & (at_s <= s + C.QUARTER_S)).sum())
            mom_rows.append(dict(
                encounter=anchor["encounter"], call=call_id, deployment=dep,
                ocean=dep_row["ocean"], site=dep_row["site"], kind=anchor["kind"],
                turned=turned_label, moment=int(m_rel), whole=whole,
                leave_6_12=l_612, leave_0_15=l_015,
                pieces=n_pieces, rising=round(rising, 4), s_since_up=s_since_up,
            ))

    # Secondary diagnostic: caller vs departing whale voice likeness for departures in 6-12 min!
    voice_rows = []
    coda_npz = pathlib.Path(shapes_dir) / dep / f"{anchor['file']}_{float(anchor['start']):.4f}.npz"
    if coda_npz.exists() and len(z["t"]):
        cw = np.load(coda_npz)["call_w"]
        o_call, e_call = C.voice_halves(cw)
        if o_call is not None:
            # Compute background likeness against other 4-min stretches (> 20 min away)
            bg_likes = []
            for bg_t in (C.BEFORE_S - 1800.0, C.BEFORE_S + 2100.0):
                m_bg = (z["t"] >= bg_t) & (z["t"] < bg_t + 240.0) & (z["s"] >= 22.0)
                if m_bg.sum() >= 12:
                    idx_bg = np.flatnonzero(m_bg)
                    if len(idx_bg) > 80:
                        idx_bg = idx_bg[np.linspace(0, len(idx_bg) - 1, 80).astype(int)]
                    ob, eb = C.voice_halves(z["w"][idx_bg])
                    lk = C.voice_likeness(o_call, e_call, ob, eb)
                    if np.isfinite(lk):
                        bg_likes.append(lk)
            bg_mean = float(np.mean(bg_likes)) if bg_likes else np.nan
            for x in dep_f:
                t_rel = x[0] * C.COLUMN - C.BEFORE_S
                if C.WHEN_6_12[0] < t_rel <= C.WHEN_6_12[1]:
                    t_a = x[0] * C.COLUMN
                    m_dep = (z["t"] >= t_a) & (z["t"] < t_a + 240.0) & (z["s"] >= 22.0)
                    idx_d = np.flatnonzero(m_dep)
                    if len(idx_d) >= 8:
                        if len(idx_d) > 80:
                            idx_d = idx_d[np.linspace(0, len(idx_d) - 1, 80).astype(int)]
                        od, ed = C.voice_halves(z["w"][idx_d])
                        lk = C.voice_likeness(o_call, e_call, od, ed)
                        voice_rows.append(dict(
                            encounter=anchor["encounter"], call=call_id, deployment=dep,
                            s_after_call=round(t_rel, 1), n_dep_clicks=len(idx_d),
                            voice_likeness=round(float(lk), 4) if np.isfinite(lk) else "",
                            bg_likeness=round(bg_mean, 4) if np.isfinite(bg_mean) else "",
                        ))

    rec_rows = [dict(deployment=dep, call=call_id, key=k, size=sz, etag=et) for k, sz, et in z["used_keys"]]
    print(f"  [E{int(anchor['encounter']):03d}] {call_id}: clicks={len(z['t']):5d}, whole0={mom_rows[12]['whole']}, dt={time.time()-t0:.1f}s", flush=True)
    return dep_rows, mom_rows, voice_rows, rec_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deployments-csv", default=str(pathlib.Path(__file__).with_name("deployments.csv")))
    ap.add_argument("--calls", required=True)
    ap.add_argument("--call-key", required=True)
    ap.add_argument("--call-words", required=True)
    ap.add_argument("--shapes", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=6)
    args = ap.parse_args()

    dep_map = {r["deployment"]: r for r in csv.DictReader(open(args.deployments_csv))}
    anchors, excluded = select_anchors(args.calls, args.call_key, args.call_words)
    print(f"Selected {len(anchors)} verified anchor encounters ({len(excluded)} excluded by blind call review)", flush=True)

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "anchors.csv", "w", newline="") as f:
        if anchors:
            W = csv.DictWriter(f, list(anchors[0].keys()), lineterminator="\n")
            W.writeheader(); W.writerows(anchors)

    # Pre-list GCS files once per active deployment
    needed_deps = sorted({a["deployment"] for a in anchors})
    flists = {d: C.list_deployment_files(dep_map[d]["gcs_prefix"], deployment=d) for d in needed_deps}

    jobs = [(a, dep_map[a["deployment"]], flists[a["deployment"]], args.cache, args.shapes) for a in anchors]
    all_deps, all_moms, all_voices, all_recs = [], [], [], []
    with mp.Pool(args.procs, initializer=_worker_init) as pool:
        for dr, mr, vr, rr in pool.imap(_process_anchor, jobs, chunksize=1):
            all_deps.extend(dr); all_moms.extend(mr); all_voices.extend(vr); all_recs.extend(rr)

    schemas = {
        "departures.csv": ["encounter", "call", "deployment", "ocean", "site", "kind", "turned", "s_after_call", "score", "s1", "s2", "s3", "s4", "away_m", "speed_ms"],
        "moments.csv": ["encounter", "call", "deployment", "ocean", "site", "kind", "turned", "moment", "whole", "leave_6_12", "leave_0_15", "pieces", "rising", "s_since_up"],
        "voice_pairs.csv": ["encounter", "call", "deployment", "s_after_call", "n_dep_clicks", "voice_likeness", "bg_likeness"],
        "stageB_recordings.csv": ["deployment", "call", "key", "size", "etag"],
    }
    for fname, rows in (
        ("departures.csv", all_deps),
        ("moments.csv", all_moms),
        ("voice_pairs.csv", all_voices),
        ("stageB_recordings.csv", all_recs),
    ):
        with open(out / fname, "w", newline="") as f:
            W = csv.DictWriter(f, schemas[fname], lineterminator="\n")
            W.writeheader()
            if rows:
                W.writerows(rows)
    print(f"Stage B complete: {len(anchors)} anchors, {len(all_moms)} moment rows, {len(all_deps)} departure rows", flush=True)


if __name__ == "__main__":
    main()
