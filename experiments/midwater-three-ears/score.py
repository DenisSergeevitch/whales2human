#!/usr/bin/env python3
"""Pre-registered blind Test scorer for FRAM F5-17 mid-water 3-ear recovery.
Implements experiments/midwater-three-ears/plan.md verbatim (commit b2dd7f7ba5).
Deletes every downloaded FLAC immediately after decoding; stores only derived CSVs.
"""
import argparse, base64, csv, hashlib, json, os, subprocess, tempfile, urllib.request
from collections import defaultdict
import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks, hilbert
from scipy.ndimage import median_filter
from scipy.optimize import least_squares
from scipy.stats import binomtest

GCS_API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
GCS_DL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
PREFIX = "fram/audio/fram_f5-17_sv1088/audio/"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

Z_S = 808.0
H_BOT = 2100.0
C_SOUND = 1475.0
DT_SURF_MAX = 2.0 * Z_S / C_SOUND * 1000.0         # 1095.59 ms
DT_BOT_MAX = 2.0 * (H_BOT - Z_S) / C_SOUND * 1000.0  # 1751.86 ms
ZONE_B_LO, ZONE_B_HI = 1120.0, 1752.0              # 632 ms unambiguous bottom
ZONE_C_LO, ZONE_C_HI = 1780.0, 2200.0              # 420 ms unphysical beyond-bottom
TEST_MIN_DATE = "20160811"
TEST_MAX_DATE = "20170718"
MONTH_BUCKETS = [
    "201608", "201609", "201610", "201611", "201612",
    "201701", "201702", "201703", "201704", "201705", "201706", "201707",
]
N_PER_MONTH = 10
FS = 48000
MAX_LAG = 2210
Z_PRI, W_PRI = 7.5, 7
Z_SEC, W_SEC = 6.5, 7


def list_test_manifest():
    by_month = defaultdict(list)
    tok = None
    while True:
        u = f"{GCS_API}?prefix={PREFIX}&maxResults=1000&fields=items(name,size,md5Hash,crc32c),nextPageToken"
        if tok:
            u += f"&pageToken={tok}"
        d = json.loads(urllib.request.urlopen(u, timeout=30).read().decode())
        for o in d.get("items", []):
            bn = o["name"].split("/")[-1]
            if not bn.endswith(".flac"):
                continue
            dt = bn.split("_")[-1][:8]
            if TEST_MIN_DATE <= dt <= TEST_MAX_DATE:
                ym = dt[:6]
                if ym in MONTH_BUCKETS:
                    by_month[ym].append(o)
        tok = d.get("nextPageToken")
        if not tok:
            break

    selected = []
    for ym in MONTH_BUCKETS:
        arr = sorted(by_month[ym], key=lambda x: x["name"])
        if not arr:
            continue
        if len(arr) <= N_PER_MONTH:
            picks = arr
        else:
            idxs = np.linspace(0, len(arr) - 1, N_PER_MONTH, dtype=int)
            picks = [arr[i] for i in idxs]
        for p in picks:
            bn = p["name"].split("/")[-1]
            dt = bn.split("_")[-1][:8]
            assert TEST_MIN_DATE <= dt <= TEST_MAX_DATE, f"SPLIT VIOLATION: {bn}"
            selected.append({
                "file": bn,
                "gcs_path": p["name"],
                "month": f"{ym[:4]}-{ym[4:]}",
                "date": f"{dt[:4]}-{dt[4:6]}-{dt[6:]}",
                "size_bytes": int(p.get("size", 0)),
                "md5_b64": p.get("md5Hash", ""),
                "crc32c": p.get("crc32c", ""),
                "month_total_files": len(arr),
            })
    return selected


def download_and_decode(gcs_path, tmp_dir, dur_s=180, expected_size=None, expected_md5_b64=None):
    local = os.path.join(tmp_dir, os.path.basename(gcs_path))
    try:
        for attempt in range(3):
            try:
                urllib.request.urlretrieve(GCS_DL + gcs_path, local)
                break
            except Exception:
                if attempt == 2:
                    raise
        if expected_size is not None and int(expected_size) > 0:
            got_size = os.path.getsize(local)
            if got_size != int(expected_size):
                raise RuntimeError(f"size mismatch for {gcs_path}: got {got_size}, expected {expected_size}")
        if expected_md5_b64:
            md5 = hashlib.md5()
            with open(local, "rb") as fh:
                for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                    md5.update(chunk)
            got_md5 = base64.b64encode(md5.digest()).decode("ascii")
            if got_md5 != expected_md5_b64:
                raise RuntimeError(f"md5 mismatch for {gcs_path}: got {got_md5}, expected {expected_md5_b64}")
        raw = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", local, "-t", str(dur_s), "-ac", "1", "-f", "s16le", "-"],
            capture_output=True, check=True
        ).stdout
    finally:
        if os.path.exists(local):
            os.remove(local)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64)


def preprocess(x, sos_main, sos_pol):
    xf = sosfiltfilt(sos_main, x)
    xp = sosfiltfilt(sos_pol, x)
    bs = 48
    n_b = len(xf) // bs
    e_ms = np.max(np.abs(xf[: n_b * bs].reshape(n_b, bs)), axis=1) + 1e-9
    le = np.log10(e_ms)
    le_norm = le - median_filter(le, size=201)
    return le_norm, xp


def peak_w(z, i):
    h = z[i] * 0.5
    lo, hi = i, i
    while lo > 0 and z[lo] > h:
        lo -= 1
    while hi < len(z) - 1 and z[hi] > h:
        hi += 1
    return hi - lo


def solve_rz(ds_ms, db_ms):
    ds = ds_ms / 1000.0 * C_SOUND
    db = db_ms / 1000.0 * C_SOUND
    if ds <= 0 or db <= 0 or ds >= 2.0 * Z_S or db >= 2.0 * (H_BOT - Z_S):
        return None
    def res(v):
        r, zw = v
        d0 = np.hypot(r, zw - Z_S)
        return [
            np.hypot(r, zw + Z_S) - d0 - ds,
            np.hypot(r, 2.0 * H_BOT - zw - Z_S) - d0 - db,
        ]
    best = None
    for r0 in (1500.0, 4500.0, 9000.0):
        for z0 in (300.0, 800.0, 1300.0):
            s = least_squares(res, [r0, z0], bounds=([50.0, 20.0], [20000.0, 2050.0]), max_nfev=150)
            err = float(np.hypot(*s.fun))
            if best is None or err < best[0]:
                best = (err, float(s.x[0]), float(s.x[1]))
    if best and best[0] <= 15.0:
        return {"r_m": round(best[1], 1), "z_m": round(best[2], 1), "err_m": round(best[0], 3)}
    return None


def hilbert_polarity(xp, abs_pks_ms, lag_ms):
    w_p = int(0.0020 * FS)
    r_s = int(0.0015 * FS)
    corrs = []
    for pm in abs_pks_ms:
        i0 = int(round(pm * FS / 1000.0))
        i1 = int(round((pm + lag_ms) * FS / 1000.0))
        if i0 - r_s - w_p < 0 or i1 + r_s + w_p >= len(xp):
            continue
        env0 = np.abs(hilbert(xp[i0 - r_s : i0 + r_s + 1]))
        i0 = i0 - r_s + int(np.argmax(env0))
        env1 = np.abs(hilbert(xp[i1 - r_s : i1 + r_s + 1]))
        if np.max(env1) < 2.0 * (np.median(env1) + 1e-9):
            continue
        i1 = i1 - r_s + int(np.argmax(env1))
        a = xp[i0 - w_p : i0 + w_p]
        b = xp[i1 - w_p : i1 + w_p]
        c0 = float(np.dot(a, b) / ((np.linalg.norm(a) + 1e-9) * (np.linalg.norm(b) + 1e-9)))
        corrs.append(c0)
    if not corrs:
        return None
    return round(float(np.median(corrs)), 4)


def eval_stack(le_win, pks, z_thr, w_max):
    if len(pks) < 12:
        return {"1e": 0, "2e": 0, "rz": 0, "nB": 0, "nC": 0, "peaks": [], "sol": None, "uniq_b": 0, "dom_ici": 0.0}
    dom_ici = float(np.median(np.diff(np.sort(pks)))) if len(pks) >= 5 else 0.0
    stk = np.zeros(MAX_LAG)
    cnt = 0
    for p in pks:
        idx = int(p)
        if 0 <= idx and idx + MAX_LAG <= len(le_win):
            stk += le_win[idx : idx + MAX_LAG]
            cnt += 1
    if cnt < 10:
        return {"1e": 0, "2e": 0, "rz": 0, "nB": 0, "nC": 0, "peaks": [], "sol": None, "uniq_b": 0, "dom_ici": round(dom_ici, 1)}
    stk /= cnt
    resid = stk - median_filter(stk, size=61)
    mad = np.median(np.abs(resid[20:])) * 1.4826 + 1e-6
    z = resid / mad
    z[:20] = 0.0
    ep, _ = find_peaks(z, height=z_thr, distance=12)

    kept_phys = []
    n_B = 0
    n_C = 0
    for i in sorted(ep, key=lambda k: z[k], reverse=True):
        wd = peak_w(z, i)
        if wd > w_max:
            continue
        if dom_ici > 0:
            skip = False
            for m in (1, 2, 3):
                if abs(i - m * dom_ici) <= 35.0 and not (z[i] >= 10.0 and wd <= 6):
                    skip = True
            if skip:
                continue
        if ZONE_B_LO <= i <= ZONE_B_HI:
            n_B += 1
        elif ZONE_C_LO <= i <= ZONE_C_HI:
            n_C += 1
        if i <= DT_BOT_MAX:
            if not any(abs(i - pr["lag_ms"]) <= 10.0 or abs(i - 2.0 * pr["lag_ms"]) <= 10.0 for pr in kept_phys):
                kept_phys.append({"lag_ms": float(i), "z": round(float(z[i]), 3), "w_ms": int(wd)})

    has1 = int(len(kept_phys) >= 1)
    has2 = int(len(kept_phys) >= 2)
    sol_chosen = None
    has_rz = 0
    uniq_b = 0
    if has2:
        l1, l2 = kept_phys[0]["lag_ms"], kept_phys[1]["lag_ms"]
        s_ab = solve_rz(l1, l2)
        s_ba = solve_rz(l2, l1)
        if s_ab or s_ba:
            has_rz = 1
            if (l1 >= ZONE_B_LO) or (l2 >= ZONE_B_LO) or (bool(s_ab) != bool(s_ba)):
                uniq_b = 1
            sol_chosen = s_ab if s_ab else s_ba
            if s_ab and s_ba and l1 >= ZONE_B_LO:
                sol_chosen = s_ba
    return {
        "1e": has1, "2e": has2, "rz": has_rz,
        "nB": n_B, "nC": n_C,
        "peaks": kept_phys[:2],
        "sol": sol_chosen,
        "uniq_b": uniq_b,
        "dom_ici": round(dom_ici, 1),
    }


def mcnemar_one_sided(n_real_only, n_null_only):
    n = n_real_only + n_null_only
    if n == 0:
        return 1.0
    return float(binomtest(n_real_only, n, 0.5, alternative="greater").pvalue)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild-manifest", action="store_true", help="Rebuild manifest.csv from live GCS listing instead of reading the committed manifest.")
    args = ap.parse_args()

    rng = np.random.default_rng(20261228)
    man_path = os.path.join(OUT_DIR, "manifest.csv")
    if args.rebuild_manifest or not os.path.exists(man_path):
        print("Listing FRAM F5-17 blind Test manifest...", flush=True)
        manifest = list_test_manifest()
        with open(man_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
            w.writeheader()
            w.writerows(manifest)
    else:
        with open(man_path, newline="") as f:
            manifest = list(csv.DictReader(f))
        print(f"Loaded committed manifest {man_path} ({len(manifest)} files).", flush=True)
    print(f"Selected {len(manifest)} blind Test files across {len(set(m['month'] for m in manifest))} months.", flush=True)

    sos_main = butter(4, [2000, 14000], btype="bandpass", fs=FS, output="sos")
    sos_pol = butter(4, [1000, 8000], btype="bandpass", fs=FS, output="sos")

    active_wins = []  # temporary RAM buffer (float32 32.25 KB each -> tiny!)
    tmp_dir = tempfile.mkdtemp(prefix="fram_test_")
    errors = []

    try:
        for idx, meta in enumerate(manifest):
            try:
                x = download_and_decode(
                    meta["gcs_path"], tmp_dir, dur_s=180,
                    expected_size=meta.get("size_bytes"),
                    expected_md5_b64=meta.get("md5_b64"),
                )
                le_norm, xp = preprocess(x, sos_main, sos_pol)
            except Exception as exc:
                errors.append({"file": meta["file"], "error": str(exc)})
                print(f"  [{idx+1:3d}/{len(manifest)}] ERROR {meta['file']}: {exc}", flush=True)
                continue

            n_file_act = 0
            for t0 in (0, 30, 60, 90, 120):
                b0 = t0 * 1000
                if b0 + 30000 + MAX_LAG > len(le_norm):
                    continue
                pks, _ = find_peaks(le_norm[b0 : b0 + 30000], height=0.65, distance=260)
                if len(pks) < 12:
                    continue
                n_file_act += 1
                le_win = le_norm[b0 : b0 + 30000 + MAX_LAG].astype(np.float32)
                rp = eval_stack(le_win, pks, Z_PRI, W_PRI)
                rs = eval_stack(le_win, pks, Z_SEC, W_SEC)
                pj = np.clip(pks + rng.uniform(-50.0, 50.0, size=len(pks)), 0, 29999)
                jp = eval_stack(le_win, pj, Z_PRI, W_PRI)
                js = eval_stack(le_win, pj, Z_SEC, W_SEC)

                pol1 = ""
                pol2 = ""
                if rs["1e"] and len(rs["peaks"]) >= 1:
                    abs_pks = [b0 + int(p) for p in pks]
                    v1 = hilbert_polarity(xp, abs_pks, rs["peaks"][0]["lag_ms"])
                    pol1 = "" if v1 is None else v1
                    if len(rs["peaks"]) >= 2:
                        v2 = hilbert_polarity(xp, abs_pks, rs["peaks"][1]["lag_ms"])
                        pol2 = "" if v2 is None else v2

                active_wins.append({
                    "file": meta["file"], "month": meta["month"], "date": meta["date"], "t0": t0,
                    "n_trig": int(len(pks)), "dom_ici_ms": rp["dom_ici"],
                    "le_win": le_win, "pks": pks.copy(),
                    "rp": rp, "rs": rs, "jp": jp, "js": js,
                    "pol1": pol1, "pol2": pol2,
                })
            if (idx + 1) % 10 == 0 or idx == 0 or n_file_act > 0:
                print(f"  [{idx+1:3d}/{len(manifest)}] {meta['month']} {meta['file']}  act_wins={n_file_act}", flush=True)
    finally:
        if os.path.isdir(tmp_dir):
            for fn in os.listdir(tmp_dir):
                os.remove(os.path.join(tmp_dir, fn))
            os.rmdir(tmp_dir)

    N = len(active_wins)
    print(f"\nActive windows collected: {N} (errors={len(errors)})", flush=True)

    # Cross-file swapped-trigger null (prefer next window from a DIFFERENT file)
    rows = []
    # Map (file, t0) -> index for adjacent continuity
    pos_map = {(w["file"], w["t0"]): i for i, w in enumerate(active_wins)}
    for i, w in enumerate(active_wins):
        j = (i + 1) % N
        for step in range(1, N):
            cand = (i + step) % N
            if active_wins[cand]["file"] != w["file"]:
                j = cand
                break
        sp = eval_stack(active_wins[j]["le_win"], w["pks"], Z_PRI, W_PRI)
        ss = eval_stack(active_wins[j]["le_win"], w["pks"], Z_SEC, W_SEC)

        # Adjacent-window continuity (primary & secondary)
        def check_adj(key):
            wr = w[key]
            if not wr["rz"]:
                return 0
            nxt_idx = pos_map.get((w["file"], w["t0"] + 30))
            if nxt_idx is None:
                return 0
            nr = active_wins[nxt_idx][key]
            if not nr["rz"]:
                return 0
            a1, a2 = sorted([p["lag_ms"] for p in wr["peaks"][:2]])
            b1, b2 = sorted([p["lag_ms"] for p in nr["peaks"][:2]])
            return int(abs(a1 - b1) <= 20.0 and abs(a2 - b2) <= 35.0)

        rp, rs, jp, js = w["rp"], w["rs"], w["jp"], w["js"]
        rows.append({
            "file": w["file"], "month": w["month"], "date": w["date"], "t0": w["t0"],
            "n_trig": w["n_trig"], "dom_ici_ms": w["dom_ici_ms"],
            "real_1e": rp["1e"], "real_2e": rp["2e"], "real_rz": rp["rz"],
            "lag1_ms": rp["peaks"][0]["lag_ms"] if len(rp["peaks"]) >= 1 else "",
            "z1": rp["peaks"][0]["z"] if len(rp["peaks"]) >= 1 else "",
            "lag2_ms": rp["peaks"][1]["lag_ms"] if len(rp["peaks"]) >= 2 else "",
            "z2": rp["peaks"][1]["z"] if len(rp["peaks"]) >= 2 else "",
            "r_m": rp["sol"]["r_m"] if rp["sol"] else "",
            "z_m": rp["sol"]["z_m"] if rp["sol"] else "",
            "err_m": rp["sol"]["err_m"] if rp["sol"] else "",
            "unique_bottom_zone": rp["uniq_b"],
            "n_zoneB": rp["nB"], "n_zoneC": rp["nC"],
            "jit_1e": jp["1e"], "jit_2e": jp["2e"], "jit_rz": jp["rz"],
            "swap_1e": sp["1e"], "swap_2e": sp["2e"], "swap_rz": sp["rz"],
            "adj_cont": check_adj("rp"),
            # Pre-registered secondary sensitivity (z >= 6.5, w <= 7)
            "sec_real_1e": rs["1e"], "sec_real_2e": rs["2e"], "sec_real_rz": rs["rz"],
            "sec_lag1_ms": rs["peaks"][0]["lag_ms"] if len(rs["peaks"]) >= 1 else "",
            "sec_lag2_ms": rs["peaks"][1]["lag_ms"] if len(rs["peaks"]) >= 2 else "",
            "sec_r_m": rs["sol"]["r_m"] if rs["sol"] else "",
            "sec_z_m": rs["sol"]["z_m"] if rs["sol"] else "",
            "sec_unique_bottom_zone": rs["uniq_b"],
            "sec_n_zoneB": rs["nB"], "sec_n_zoneC": rs["nC"],
            "sec_jit_1e": js["1e"], "sec_jit_rz": js["rz"],
            "sec_swap_1e": ss["1e"], "sec_swap_rz": ss["rz"],
            "sec_adj_cont": check_adj("rs"),
            "pol1_sec": w["pol1"], "pol2_sec": w["pol2"],
        })

    # Write test_windows.csv
    csv_path = os.path.join(OUT_DIR, "test_windows.csv")
    if rows:
        with open(csv_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    # Summarize results
    def summarize(tag, rk1, rkrz, jk1, jkrz, sk1, skrz, nbk, nck, adjk):
        r1 = sum(r[rk1] for r in rows)
        rrz = sum(r[rkrz] for r in rows)
        j1 = sum(r[jk1] for r in rows)
        jrz = sum(r[jkrz] for r in rows)
        s1 = sum(r[sk1] for r in rows)
        srz = sum(r[skrz] for r in rows)
        nB = sum(r[nbk] for r in rows)
        nC = sum(r[nck] for r in rows)
        adj = sum(r[adjk] for r in rows)
        months_rz = sorted({r["month"] for r in rows if r[rkrz] == 1})

        # Paired McNemar
        rj_only = sum(1 for r in rows if r[rkrz] == 1 and r[jkrz] == 0)
        jr_only = sum(1 for r in rows if r[rkrz] == 0 and r[jkrz] == 1)
        rs_only = sum(1 for r in rows if r[rkrz] == 1 and r[skrz] == 0)
        sr_only = sum(1 for r in rows if r[rkrz] == 0 and r[skrz] == 1)
        p_jit = mcnemar_one_sided(rj_only, jr_only)
        p_swp = mcnemar_one_sided(rs_only, sr_only)
        rat_jit = rrz / jrz if jrz > 0 else float("inf")
        rat_swp = rrz / srz if srz > 0 else float("inf")

        # Zone B vs Zone C exact binomial (null p0 = 632 / 1052)
        p0_B = 632.0 / (632.0 + 420.0)
        p_zone = float(binomtest(nB, nB + nC, p0_B, alternative="greater").pvalue) if (nB + nC) > 0 else 1.0
        rate_B = nB / 6.32
        rate_C = nC / 4.20

        # LOMO
        all_months = sorted({r["month"] for r in rows})
        lomo_min_exc_jit = None
        lomo_min_rat_jit = None
        lomo_min_exc_swp = None
        lomo_min_rat_swp = None
        for m in all_months:
            sub = [r for r in rows if r["month"] != m]
            sr_ = sum(r[rkrz] for r in sub)
            sj_ = sum(r[jkrz] for r in sub)
            ss_ = sum(r[skrz] for r in sub)
            ej = sr_ - sj_; es = sr_ - ss_
            rj = sr_ / sj_ if sj_ > 0 else float("inf")
            rs_ = sr_ / ss_ if ss_ > 0 else float("inf")
            lomo_min_exc_jit = ej if lomo_min_exc_jit is None else min(lomo_min_exc_jit, ej)
            lomo_min_rat_jit = rj if lomo_min_rat_jit is None else min(lomo_min_rat_jit, rj)
            lomo_min_exc_swp = es if lomo_min_exc_swp is None else min(lomo_min_exc_swp, es)
            lomo_min_rat_swp = rs_ if lomo_min_rat_swp is None else min(lomo_min_rat_swp, rs_)

        g1 = (
            rrz >= 20 and len(months_rz) >= 4
            and p_jit < 0.01 and rat_jit >= 5.0
            and p_swp < 0.01 and rat_swp >= 5.0
            and (lomo_min_exc_jit or 0) > 0 and (lomo_min_rat_jit or 0) >= 3.0
            and (lomo_min_exc_swp or 0) > 0 and (lomo_min_rat_swp or 0) >= 3.0
        )
        g2 = (rate_B > rate_C) and (p_zone < 0.01)
        # UTC-date-grouped paired exact McNemar
        act_dates = sorted({r["date"] for r in rows})
        d_real = {r["date"] for r in rows if r[rkrz] == 1}
        d_jit = {r["date"] for r in rows if r[jkrz] == 1}
        d_swp = {r["date"] for r in rows if r[skrz] == 1}
        pd_jit = mcnemar_one_sided(len(d_real - d_jit), len(d_jit - d_real))
        pd_swp = mcnemar_one_sided(len(d_real - d_swp), len(d_swp - d_real))

        lines = [
            f"--- {tag} ---",
            f"  active_windows : {N}",
            f"  real 1e / rz   : {r1}/{N} ({100*r1/max(1,N):.1f}%) / {rrz}/{N} ({100*rrz/max(1,N):.1f}%) across {len(months_rz)} months {months_rz}",
            f"  jitter 1e / rz : {j1}/{N} ({100*j1/max(1,N):.1f}%) / {jrz}/{N} ({100*jrz/max(1,N):.1f}%)  [real_only={rj_only}, jit_only={jr_only}, ratio={rat_jit:.2f}x, p={p_jit:.3e}]",
            f"  swap 1e / rz   : {s1}/{N} ({100*s1/max(1,N):.1f}%) / {srz}/{N} ({100*srz/max(1,N):.1f}%)  [real_only={rs_only}, swap_only={sr_only}, ratio={rat_swp:.2f}x, p={p_swp:.3e}]",
            f"  UTC dates      : real={len(d_real)}/{len(act_dates)} | jit={len(d_jit)}/{len(act_dates)} (p={pd_jit:.3e}) | swap={len(d_swp)}/{len(act_dates)} (p={pd_swp:.3e})",
            f"  LOMO min exc/rat vs jitter : {lomo_min_exc_jit} / {lomo_min_rat_jit:.2f}x",
            f"  LOMO min exc/rat vs swap   : {lomo_min_exc_swp} / {lomo_min_rat_swp:.2f}x",
            f"  Zone B [1120..1752] (632ms): {nB} ({rate_B:.2f} per 100ms)",
            f"  Zone C [1780..2200] (420ms): {nC} ({rate_C:.2f} per 100ms)  [exact binom p={p_zone:.4e}, p0={p0_B:.4f}]",
            f"  Adj-window continuity (rz) : {adj}/{rrz} ({100*adj/max(1,rrz):.1f}%)",
            f"  Gate 1 (3-ear excess)      : {'PASS' if g1 else 'FAIL'}",
            f"  Gate 2 (Zone B > Zone C)   : {'PASS' if g2 else 'FAIL'}",
            f"  OVERALL                    : {'PASS' if (g1 and g2) else ('PARTIAL' if g1 else 'FAIL/UNDERPOWERED')}",
        ]
        return lines

    out_lines = [
        "FRAM F5-17 Mid-Water Three-Ear Blind Test Results",
        f"Plan commit: b2dd7f7ba5  |  Files selected: {len(manifest)}  |  Decode errors: {len(errors)}",
        f"Files with >=1 active 30s window: {len({r['file'] for r in rows})}/{len(manifest)}",
        f"Total active 30s windows: {N}",
        "",
    ]
    out_lines += summarize("PRIMARY (z >= 7.5, w <= 7 ms)", "real_1e", "real_rz", "jit_1e", "jit_rz", "swap_1e", "swap_rz", "n_zoneB", "n_zoneC", "adj_cont")
    out_lines.append("")
    out_lines += summarize("SECONDARY SENSITIVITY (z >= 6.5, w <= 7 ms)", "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "sec_swap_1e", "sec_swap_rz", "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont")
    out_lines.append("")
    pol1s = [float(r["pol1_sec"]) for r in rows if r["pol1_sec"] != ""]
    if pol1s:
        out_lines.append(f"Descriptive Hilbert-peak polarity (sec 1st echo, n={len(pol1s)}): median={np.median(pol1s):.4f}, frac_neg={np.mean(np.array(pol1s)<0):.3f}")
    out_lines.append("")
    out_lines.append("Monthly breakdown (active / pri_rz / sec_rz / pri_B / pri_C / sec_B / sec_C):")
    for m in sorted({r["month"] for r in rows}):
        sub = [r for r in rows if r["month"] == m]
        out_lines.append(
            f"  {m}: act={len(sub):3d}  pri_rz={sum(r['real_rz'] for r in sub):2d}  sec_rz={sum(r['sec_real_rz'] for r in sub):2d}  "
            f"pri_B={sum(r['n_zoneB'] for r in sub):2d}  pri_C={sum(r['n_zoneC'] for r in sub):2d}  "
            f"sec_B={sum(r['sec_n_zoneB'] for r in sub):2d}  sec_C={sum(r['sec_n_zoneC'] for r in sub):2d}"
        )
    if errors:
        out_lines.append("\nErrors:")
        for e in errors:
            out_lines.append(f"  {e['file']}: {e['error']}")

    res_txt = "\n".join(out_lines) + "\n"
    with open(os.path.join(OUT_DIR, "results.txt"), "w") as f:
        f.write(res_txt)
    print("\n" + res_txt)


if __name__ == "__main__":
    main()
