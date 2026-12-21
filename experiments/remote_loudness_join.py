"""T02 · Test whether loudness asymmetry creates directional joining on S62R remote hydrophones."""
import argparse
import hashlib
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
import soundfile as sf
import xlrd

FS = 96_000
SEC = 10**9
MS = 10**6
ECHO_TOL_NS = 2 * MS
CLEAN_MARGIN_NS = 12 * MS
COLLISION_PRIMARY_NS = 15 * MS
COLLISION_STRICT_NS = 30 * MS
W_NEAR_MAX_NS = 200 * MS
W_JOIN_MIN_NS = 200 * MS
W_JOIN_MAX_NS = 1_000 * MS
W_CTRL_MIN_NS = 2_000 * MS
W_CTRL_MAX_NS = 4_000 * MS
W_CTRL_GAP_NS = 200 * MS
SNR_GATE_DB = 6.0
DONOR_SNR_DB = 12.0
PRIMARY_DL_DB = 6.0
BOOT_DRAWS = 10_000
BOOT_SEED = 20261221
ROT_DRAWS = 999
ROT_SEED = 20261222

S120_DATE_GROUPS = {
    "CETI23-109": "CETI23-2023-03-04",
    "CETI23-116": "CETI23-2023-03-04",
    "CETI23-184": "CETI23-2023-03-10",
    "CETI23-192": "CETI23-2023-03-10",
    "CETI23-205": "CETI23-2023-03-13",
    "CETI23-221": "CETI23-2023-03-13",
    "CETI23-225": "CETI23-2023-03-13",
}


def load_manifest():
    sha_path = Path(__file__).with_name("paired-opening.sha256")
    out = {}
    for line in sha_path.read_text().splitlines():
        digest, rel = line.split()
        if rel.startswith("Remote/"):
            out[rel] = digest
    return out


MANIFEST = load_manifest()
STEMS = sorted({Path(k).stem for k in MANIFEST})


def checked(root: Path, rel: str) -> Path:
    path = root / rel
    if not path.exists():
        raise FileNotFoundError(f"Missing required input: {path}")
    with path.open("rb") as f:
        got = hashlib.file_digest(f, "sha256").hexdigest()
    if got != MANIFEST[rel]:
        raise ValueError(f"SHA-256 mismatch for {rel}: got {got}, expected {MANIFEST[rel]}")
    return path


def stem_cluster(stem: str) -> str:
    return re.sub(r"[a-z]+$", "", stem)


def date_cluster(stem: str) -> str:
    base = stem_cluster(stem)
    return S120_DATE_GROUPS.get(base, base)


@dataclass
class Coda:
    stem: str
    row_id: int
    ts: tuple  # nanosecond timestamps
    icis: tuple
    t_start: int
    t_end: int
    level_db: float | None = None
    level_c1_db: float | None = None
    level_peak_db: float | None = None
    level_meanbg_db: float | None = None
    level_30ms_db: float | None = None
    n_clean_snr: int = 0
    c1_clean_snr_db: float | None = None
    c1_peak_idx: int | None = None


@dataclass
class PairRec:
    stem: str
    cluster: str
    date_cl: str
    a: Coda
    b: Coda
    dt_ns: int
    dl_db: float
    overlapping: bool
    window: str  # "near", "join", "ctrl"
    dl_c1: float | None = None
    dl_peak: float | None = None
    dl_meanbg: float | None = None
    dl_30ms: float | None = None
    wf_pass: bool | None = None


def bandpass_2_20k(x: np.ndarray, fs: int = FS) -> np.ndarray:
    sos = signal.butter(4, [2000, 20000], fs=fs, btype="bandpass", output="sos")
    return signal.sosfiltfilt(sos, x)


def parse_xls_codas(xls_path: Path, stem: str):
    sheet = xlrd.open_workbook(str(xls_path)).sheet_by_index(0)
    raw_rows = sheet.nrows
    invalid = 0
    dups = 0
    seen = set()
    codas = []
    for i in range(raw_rows):
        vals = [v for v in sheet.row_values(i) if v != ""]
        if len(vals) < 2:
            invalid += 1
            continue
        ts = tuple(round(float(v) * SEC) for v in vals)
        if any(b <= a for a, b in pairwise(ts)):
            invalid += 1
            continue
        if ts in seen:
            dups += 1
            continue
        seen.add(ts)
        icis = tuple(b - a for a, b in pairwise(ts))
        codas.append(Coda(stem=stem, row_id=i + 1, ts=ts, icis=icis,
                          t_start=ts[0], t_end=ts[-1]))
    codas.sort(key=lambda c: (c.t_start, c.row_id))
    return codas, {"raw_rows": raw_rows, "invalid": invalid, "exact_dups": dups,
                   "dedup_codas": len(codas)}


def measure_coda_levels(codas: list[Coda], y: np.ndarray, fs: int = FS):
    """Compute collision-free symmetric dB levels for each deduplicated coda."""
    n_samples = len(y)
    dur_ns = round(n_samples * SEC / fs)
    all_clicks = sorted((t, c.row_id) for c in codas for t in c.ts)
    times_arr = np.array([t for t, _ in all_clicks], dtype=np.int64)
    rows_arr = np.array([r for _, r in all_clicks], dtype=np.int64)

    def has_other_click(t_ns: int, own_row: int, tol_ns: int) -> bool:
        lo = int(np.searchsorted(times_arr, t_ns - tol_ns, side="left"))
        hi = int(np.searchsorted(times_arr, t_ns + tol_ns, side="right"))
        for idx in range(lo, hi):
            if rows_arr[idx] != own_row:
                return True
        return False

    for c in codas:
        rms_vals, peak_vals, meanbg_vals, strict_vals = [], [], [], []
        for k, t_ns in enumerate(c.ts):
            if t_ns < CLEAN_MARGIN_NS or t_ns > dur_ns - CLEAN_MARGIN_NS:
                continue
            if has_other_click(t_ns, c.row_id, COLLISION_PRIMARY_NS):
                continue
            m = round(t_ns * fs / SEC)
            if m - 192 < 0 or m + 193 > n_samples:
                continue
            j = (m - 192) + int(np.argmax(np.abs(y[m - 192 : m + 193])))
            if j < 960 or j + 960 > n_samples:
                continue
            rms_sig = float(np.sqrt(np.mean(y[j - 144 : j + 145] ** 2)))
            rms_pre = float(np.sqrt(np.mean(y[j - 960 : j - 480] ** 2)))
            rms_post = float(np.sqrt(np.mean(y[j + 480 : j + 960] ** 2)))
            bg_min = min(rms_pre, rms_post)
            bg_mean = 0.5 * (rms_pre + rms_post)
            snr_min = 20.0 * math.log10((rms_sig + 1e-12) / (bg_min + 1e-12))
            snr_mean = 20.0 * math.log10((rms_sig + 1e-12) / (bg_mean + 1e-12))
            lvl = 20.0 * math.log10(rms_sig + 1e-12)
            pk = 20.0 * math.log10(float(abs(y[j])) + 1e-12)
            if k == 0:
                c.c1_clean_snr_db = snr_min
                c.c1_peak_idx = j
                if snr_min >= SNR_GATE_DB:
                    c.level_c1_db = lvl
            if snr_min >= SNR_GATE_DB:
                rms_vals.append(lvl)
                peak_vals.append(pk)
                if not has_other_click(t_ns, c.row_id, COLLISION_STRICT_NS):
                    strict_vals.append(lvl)
            if snr_mean >= SNR_GATE_DB:
                meanbg_vals.append(lvl)
        c.n_clean_snr = len(rms_vals)
        if len(rms_vals) >= 2:
            c.level_db = float(np.median(rms_vals))
            c.level_peak_db = float(np.median(peak_vals))
        if len(meanbg_vals) >= 2:
            c.level_meanbg_db = float(np.median(meanbg_vals))
        if len(strict_vals) >= 2:
            c.level_30ms_db = float(np.median(strict_vals))


def is_echo_copy(a: Coda, b: Coda) -> bool:
    if len(a.icis) != len(b.icis):
        return False
    return all(abs(x - y) <= ECHO_TOL_NS for x, y in zip(a.icis, b.icis))


def waveform_shape_62(y_3_20: np.ndarray, t_ns: int, fs: int = FS):
    """Exact #62 paired_opening.py waveform extraction on 3-20 kHz bandpass."""
    k = round(t_ns * fs / SEC)
    if k < 2880 or k + 2880 > len(y_3_20):
        return None
    pulse = y_3_20[k - 2880 : k + 2880]
    power = ndimage.uniform_filter1d(pulse ** 2, 24)
    j = 2688 + int(np.argmax(power[2688:3073]))
    if power[j] <= 0 or power[j] < 16.0 * float(np.median(power)):
        return None
    return pulse[j - 67 : j + 67]


def wf_match_62(a: np.ndarray, b: np.ndarray) -> float:
    windows = np.lib.stride_tricks.sliding_window_view(b, 96)
    core = a[19:-19]
    denom = np.maximum(np.linalg.norm(windows, axis=1) * np.linalg.norm(core), 1e-18)
    return float(np.max(np.abs(windows @ core) / denom))


def check_waveform_pair_62(y_3_20: np.ndarray, a: Coda, b: Coda) -> bool | None:
    waves = [waveform_shape_62(y_3_20, t) for c in (a, b) for t in c.ts[:2]]
    if any(w is None for w in waves):
        return None
    w0, w1, w2, w3 = waves
    within = min(wf_match_62(w0, w1), wf_match_62(w2, w3))
    across = max(wf_match_62(u, v) for u in (w0, w1) for v in (w2, w3))
    return bool(within >= 0.65 and across < 0.55)


def extract_pairs(codas: list[Coda], stem: str, y_3_20: np.ndarray | None = None):
    cl = stem_cluster(stem)
    dcl = date_cluster(stem)
    pairs = []
    counts = Counter()
    n = len(codas)
    for i in range(n):
        a = codas[i]
        for j in range(i + 1, n):
            b = codas[j]
            dt = b.t_start - a.t_start
            if dt <= 0:
                continue
            if dt > W_CTRL_MAX_NS:
                break
            if dt < W_NEAR_MAX_NS:
                win = "near"
            elif W_JOIN_MIN_NS <= dt <= W_JOIN_MAX_NS:
                win = "join"
            elif W_CTRL_MIN_NS <= dt <= W_CTRL_MAX_NS and b.t_start > a.t_end + W_CTRL_GAP_NS:
                win = "ctrl"
            else:
                continue
            counts[f"{win}_raw"] += 1
            if is_echo_copy(a, b):
                counts[f"{win}_echo"] += 1
                continue
            if a.level_db is None or b.level_db is None:
                counts[f"{win}_nolevel"] += 1
                continue
            dl = b.level_db - a.level_db
            dl_c1 = (b.level_c1_db - a.level_c1_db) if (a.level_c1_db is not None and b.level_c1_db is not None) else None
            dl_peak = (b.level_peak_db - a.level_peak_db) if (a.level_peak_db is not None and b.level_peak_db is not None) else None
            dl_mb = (b.level_meanbg_db - a.level_meanbg_db) if (a.level_meanbg_db is not None and b.level_meanbg_db is not None) else None
            dl_30 = (b.level_30ms_db - a.level_30ms_db) if (a.level_30ms_db is not None and b.level_30ms_db is not None) else None
            wf_ok = None
            if y_3_20 is not None and win == "join" and abs(dl) >= PRIMARY_DL_DB:
                wf_ok = check_waveform_pair_62(y_3_20, a, b)
            pairs.append(PairRec(
                stem=stem, cluster=cl, date_cl=dcl, a=a, b=b,
                dt_ns=dt, dl_db=dl, overlapping=(b.t_start < a.t_end),
                window=win, dl_c1=dl_c1, dl_peak=dl_peak,
                dl_meanbg=dl_mb, dl_30ms=dl_30, wf_pass=wf_ok,
            ))
            counts[f"{win}_valid"] += 1
    return pairs, counts


def disjoint_nearest(pairs: list[PairRec]) -> list[PairRec]:
    by_stem = defaultdict(list)
    for p in pairs:
        by_stem[p.stem].append(p)
    out = []
    for stem in sorted(by_stem):
        used = set()
        for p in sorted(by_stem[stem], key=lambda q: (q.dt_ns, q.a.row_id, q.b.row_id)):
            if p.a.row_id in used or p.b.row_id in used:
                continue
            used.add(p.a.row_id)
            used.add(p.b.row_id)
            out.append(p)
    return out


def cluster_inference(join_pairs: list[PairRec], ctrl_pairs: list[PairRec],
                      cluster_attr: str = "cluster", threshold: float = PRIMARY_DL_DB,
                      dl_attr: str = "dl_db", seed: int = BOOT_SEED,
                      n_draws: int = BOOT_DRAWS):
    j_ql, j_lq = Counter(), Counter()
    c_ql, c_lq = Counter(), Counter()
    for p in join_pairs:
        v = getattr(p, dl_attr)
        if v is None or abs(v) < threshold:
            continue
        cl = getattr(p, cluster_attr)
        if v >= threshold:
            j_ql[cl] += 1
        else:
            j_lq[cl] += 1
    for p in ctrl_pairs:
        v = getattr(p, dl_attr)
        if v is None or abs(v) < threshold:
            continue
        cl = getattr(p, cluster_attr)
        if v >= threshold:
            c_ql[cl] += 1
        else:
            c_lq[cl] += 1

    active_join = sorted(set(j_ql) | set(j_lq))
    active_ctrl = sorted(set(c_ql) | set(c_lq))
    all_cl = sorted(set(active_join) | set(active_ctrl))

    n_ql = sum(j_ql.values())
    n_lq = sum(j_lq.values())
    n_tot = n_ql + n_lq
    p_ql = n_ql / n_tot if n_tot else float("nan")
    or_ql = (n_ql / n_lq) if n_lq else (float("inf") if n_ql else float("nan"))

    c_n_ql = sum(c_ql.values())
    c_n_lq = sum(c_lq.values())
    c_tot = c_n_ql + c_n_lq
    p_ctrl = c_n_ql / c_tot if c_tot else float("nan")
    delta_p = p_ql - p_ctrl if (n_tot and c_tot) else float("nan")

    cl_rates = [j_ql[cl] / (j_ql[cl] + j_lq[cl]) for cl in active_join]
    p_cl_mean = float(np.mean(cl_rates)) if cl_rates else float("nan")

    # Cluster bootstrap for p_QL and p_QL_cluster
    rng = np.random.default_rng(seed)
    boot_p, boot_cl, boot_dp = [], [], []
    if active_join:
        jq = np.array([j_ql[cl] for cl in active_join], dtype=np.int64)
        jl = np.array([j_lq[cl] for cl in active_join], dtype=np.int64)
        k = len(active_join)
        idx = rng.integers(0, k, size=(n_draws, k))
        s_q = jq[idx].sum(axis=1)
        s_l = jl[idx].sum(axis=1)
        boot_p = (s_q / (s_q + s_l)).tolist()
        rates_arr = jq / (jq + jl)
        boot_cl = rates_arr[idx].mean(axis=1).tolist()

    if all_cl and n_tot and c_tot:
        jq_all = np.array([j_ql[cl] for cl in all_cl], dtype=np.int64)
        jl_all = np.array([j_lq[cl] for cl in all_cl], dtype=np.int64)
        cq_all = np.array([c_ql[cl] for cl in all_cl], dtype=np.int64)
        cl_all = np.array([c_lq[cl] for cl in all_cl], dtype=np.int64)
        ka = len(all_cl)
        idx_a = rng.integers(0, ka, size=(n_draws, ka))
        sj_q = jq_all[idx_a].sum(axis=1)
        sj_t = sj_q + jl_all[idx_a].sum(axis=1)
        sc_q = cq_all[idx_a].sum(axis=1)
        sc_t = sc_q + cl_all[idx_a].sum(axis=1)
        ok = (sj_t > 0) & (sc_t > 0)
        if np.any(ok):
            boot_dp = (sj_q[ok] / sj_t[ok] - sc_q[ok] / sc_t[ok]).tolist()

    def ci95(arr):
        if not arr:
            return (float("nan"), float("nan"))
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return (float(lo), float(hi))

    ci_p = ci95(boot_p)
    ci_cl = ci95(boot_cl)
    ci_dp = ci95(boot_dp)

    # Sign-flip permutation test on active_join clusters (exact if <= 14 clusters)
    p_two = float("nan")
    p_one = float("nan")
    sign_mode = "none"
    if active_join:
        diffs = np.array([j_ql[cl] - j_lq[cl] for cl in active_join], dtype=np.int64)
        obs_diff = int(diffs.sum())
        k = len(active_join)
        if k <= 14:
            sign_mode = f"exact({1 << k})"
            ge_one = 0
            ge_two = 0
            for mask in range(1 << k):
                tot_d = 0
                for bit in range(k):
                    tot_d += int(diffs[bit]) if (mask & (1 << bit)) else -int(diffs[bit])
                if tot_d >= obs_diff:
                    ge_one += 1
                if abs(tot_d) >= abs(obs_diff):
                    ge_two += 1
            p_one = ge_one / (1 << k)
            p_two = ge_two / (1 << k)
        else:
            sign_mode = f"mc({n_draws})"
            signs = rng.choice([-1, 1], size=(n_draws, k))
            sim = signs @ diffs
            p_one = (1 + int(np.sum(sim >= obs_diff))) / (n_draws + 1)
            p_two = (1 + int(np.sum(np.abs(sim) >= abs(obs_diff)))) / (n_draws + 1)

    # LOCO range
    loco_p, loco_dp = [], []
    if len(active_join) > 1:
        for cl in active_join:
            rq = n_ql - j_ql[cl]
            rl = n_lq - j_lq[cl]
            if rq + rl > 0:
                loco_p.append((cl, rq / (rq + rl)))
    if len(all_cl) > 1 and n_tot and c_tot:
        for cl in all_cl:
            rq, rl = n_ql - j_ql[cl], n_lq - j_lq[cl]
            cq, cl_ = c_n_ql - c_ql[cl], c_n_lq - c_lq[cl]
            if rq + rl > 0 and cq + cl_ > 0:
                loco_dp.append((cl, rq / (rq + rl) - cq / (cq + cl_)))

    # Frozen decision rule
    if n_tot < 30 or len(active_join) < 5:
        verdict = "INCONCLUSIVE_LOW_SUPPORT"
    elif (p_ql > 0.50 and ci_p[0] > 0.50 and p_two <= 0.05
          and all(val > 0.50 for _, val in loco_p)
          and not math.isnan(delta_p) and delta_p > 0.0 and ci_dp[0] > 0.0):
        verdict = "H_MASK_SUPPORTED"
    elif ci_p[1] < 0.60:
        verdict = "H_SYM_SUPPORTED"
    elif p_ql < 0.50 and ci_p[1] < 0.50 and p_two <= 0.05:
        verdict = "REVERSED_LQ_EXCESS"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "n_ql": n_ql, "n_lq": n_lq, "n_tot": n_tot,
        "active_clusters": len(active_join),
        "p_ql": p_ql, "or_ql": or_ql, "ci_p": ci_p,
        "p_cl_mean": p_cl_mean, "ci_cl": ci_cl,
        "ctrl_ql": c_n_ql, "ctrl_lq": c_n_lq, "ctrl_tot": c_tot,
        "ctrl_clusters": len(active_ctrl),
        "p_ctrl": p_ctrl, "delta_p": delta_p, "ci_dp": ci_dp,
        "boot_dp_draws": len(boot_dp),
        "p_sign_two": p_two, "p_sign_one": p_one, "sign_mode": sign_mode,
        "loco_p_range": (min(v for _, v in loco_p), max(v for _, v in loco_p)) if loco_p else (float("nan"), float("nan")),
        "loco_dp_range": (min(v for _, v in loco_dp), max(v for _, v in loco_dp)) if loco_dp else (float("nan"), float("nan")),
        "per_cluster": [(cl, j_ql[cl], j_lq[cl], c_ql[cl], c_lq[cl]) for cl in all_cl],
        "verdict": verdict,
    }


def rotation_test_b(codas_by_stem: dict[str, list[Coda]], mode: str = "median",
                    n_rot: int = ROT_DRAWS, seed: int = ROT_SEED):
    """Test B: rotate Low relative to High within each file's active span."""
    rng = np.random.default_rng(seed)
    obs_lh = 0
    obs_hl = 0
    sim_lh = np.zeros(n_rot, dtype=np.int64)
    sim_hl = np.zeros(n_rot, dtype=np.int64)
    used_files = 0
    for stem in sorted(codas_by_stem):
        valid = [c for c in codas_by_stem[stem] if c.level_db is not None]
        if len(valid) < 6:
            continue
        t_min = min(c.t_start for c in valid)
        t_max = max(c.t_start for c in valid)
        span = t_max - t_min
        if span <= 2 * SEC:
            continue
        lvls = np.array([c.level_db for c in valid])
        if mode == "median":
            med = float(np.median(lvls))
            high = [c for c in valid if c.level_db > med]
            low = [c for c in valid if c.level_db < med]
        elif mode == "tertile":
            order = sorted(valid, key=lambda c: (c.level_db, c.row_id))
            k = len(order) // 3
            low = order[:k]
            high = order[-k:]
            if float(np.median([c.level_db for c in high])) - float(np.median([c.level_db for c in low])) < PRIMARY_DL_DB:
                continue
        else:
            raise ValueError(mode)
        if not high or not low:
            continue
        used_files += 1
        # Observed (excluding echo copies)
        for l_c in low:
            for h_c in high:
                if is_echo_copy(l_c, h_c):
                    continue
                dt = h_c.t_start - l_c.t_start
                if W_JOIN_MIN_NS <= dt <= W_JOIN_MAX_NS:
                    obs_lh += 1
                elif W_JOIN_MIN_NS <= -dt <= W_JOIN_MAX_NS:
                    obs_hl += 1
        # Circular shifts of Low within [t_min, t_max]
        h_arr = np.array([c.t_start - t_min for c in high], dtype=np.int64)
        l_arr = np.array([c.t_start - t_min for c in low], dtype=np.int64)
        shifts = rng.integers(0, span, size=n_rot, dtype=np.int64)
        for r in range(n_rot):
            l_rot = (l_arr + shifts[r]) % span
            diff = h_arr[:, None] - l_rot[None, :]
            sim_lh[r] += int(np.sum((diff >= W_JOIN_MIN_NS) & (diff <= W_JOIN_MAX_NS)))
            sim_hl[r] += int(np.sum((-diff >= W_JOIN_MIN_NS) & (-diff <= W_JOIN_MAX_NS)))
    exp_lh = float(sim_lh.mean()) if used_files else 0.0
    exp_hl = float(sim_hl.mean()) if used_files else 0.0
    oe_lh = obs_lh / exp_lh if exp_lh > 0 else float("nan")
    oe_hl = obs_hl / exp_hl if exp_hl > 0 else float("nan")
    r_dir = oe_lh / oe_hl if (exp_lh > 0 and exp_hl > 0 and oe_hl > 0) else float("nan")
    p_lh = (1 + int(np.sum(sim_lh >= obs_lh))) / (n_rot + 1) if used_files else float("nan")
    p_hl = (1 + int(np.sum(sim_hl >= obs_hl))) / (n_rot + 1) if used_files else float("nan")
    obs_diff = obs_lh - obs_hl
    sim_diff = sim_lh - sim_hl
    p_dir_one = (1 + int(np.sum(sim_diff >= obs_diff))) / (n_rot + 1) if used_files else float("nan")
    return {
        "mode": mode, "files": used_files,
        "obs_lh": obs_lh, "exp_lh": exp_lh, "oe_lh": oe_lh, "p_lh": p_lh,
        "obs_hl": obs_hl, "exp_hl": exp_hl, "oe_hl": oe_hl, "p_hl": p_hl,
        "r_dir": r_dir, "p_dir_one": p_dir_one,
    }


def pulse_injection_test_c(y: np.ndarray, codas: list[Coda], fs: int = FS):
    """Test C: inject real clean donor clicks before vs after loud coda onsets."""
    n = len(y)
    valid = [c for c in codas if c.level_db is not None]
    if len(valid) < 2:
        return {}
    # Extract normalized donor pulses (clean click 1 with SNR >= 12 dB)
    taper = np.ones(481, dtype=np.float64)
    hann = 0.5 * (1.0 - np.cos(np.pi * np.arange(48) / 48.0))
    taper[:48] = hann
    taper[-48:] = hann[::-1]
    donors = []
    for c in valid:
        if c.c1_clean_snr_db is not None and c.c1_clean_snr_db >= DONOR_SNR_DB and c.c1_peak_idx is not None:
            j = c.c1_peak_idx
            if j >= 240 and j + 241 <= n:
                crop = y[j - 240 : j + 241].astype(np.float64) * taper
                rms = float(np.sqrt(np.mean(crop[240 - 144 : 240 + 145] ** 2)))
                if rms > 0:
                    donors.append(crop / rms)
    if not donors:
        return {}

    # Loud anchors: top 30% of valid codas by L(c), with >= 1.2 s audio margin
    k_top = max(1, math.ceil(0.30 * len(valid)))
    top_codas = sorted(valid, key=lambda c: (-c.level_db, c.row_id))[:k_top]
    margin_samp = int(round(1.2 * fs))
    anchors = [c for c in top_codas
               if margin_samp <= round(c.t_start * fs / SEC) <= n - margin_samp]
    if not anchors:
        return {}

    stats = defaultdict(lambda: [0, 0, 0])  # (dL, delta_ms) -> [n_pairs, rec_before, rec_after]
    half_win = 3000  # +-31.25 ms
    for a_idx, anc in enumerate(anchors):
        donor = donors[a_idx % len(donors)]
        anc_rms = 10.0 ** (anc.level_db / 20.0)
        anc_samp = round(anc.t_start * fs / SEC)
        for dl_inj in (6.0, 12.0, 18.0):
            pulse = donor * (anc_rms * (10.0 ** (-dl_inj / 20.0)))
            for delta_ms in (250, 450, 650, 850):
                off = int(round(delta_ms * fs / 1000))
                rec_flags = []
                for pos in (anc_samp - off, anc_samp + off):
                    if pos < half_win or pos + half_win + 1 > n:
                        rec_flags = None
                        break
                    seg = y[pos - half_win : pos + half_win + 1].copy()
                    orig_pk = float(np.max(np.abs(seg[half_win - 96 : half_win + 97])))
                    seg[half_win - 240 : half_win + 241] += pulse
                    kp = (half_win - 96) + int(np.argmax(np.abs(seg[half_win - 96 : half_win + 97])))
                    sig_rms = float(np.sqrt(np.mean(seg[kp - 144 : kp + 145] ** 2)))
                    fl_pre = float(np.sqrt(np.mean(seg[kp - 2400 : kp - 480] ** 2)))
                    fl_post = float(np.sqrt(np.mean(seg[kp + 480 : kp + 2400] ** 2)))
                    clutter = 0.5 * (fl_pre + fl_post)
                    snr = 20.0 * math.log10((sig_rms + 1e-12) / (clutter + 1e-12))
                    gain = 20.0 * math.log10((float(abs(seg[kp])) + 1e-12) / (orig_pk + 1e-12))
                    rec_flags.append(int(snr >= 6.0 and gain >= 3.0))
                if rec_flags is not None:
                    st = stats[(dl_inj, delta_ms)]
                    st[0] += 1
                    st[1] += rec_flags[0]
                    st[2] += rec_flags[1]
    return stats


def make_synthetic_click(fs: int = FS) -> np.ndarray:
    t = np.arange(-144, 145) / fs
    return np.exp(-0.5 * (t / 0.00025) ** 2) * np.sin(2.0 * np.pi * 8000.0 * t)


def run_self_tests():
    """Synthetic tests verifying symmetric null, planted masking, echo rejection, and collision guard."""
    rng = np.random.default_rng(42)
    click = make_synthetic_click()
    click_rms = float(np.sqrt(np.mean(click ** 2)))
    click = click / click_rms

    # 1. Collision-free level guard test
    dur_s = 10
    y_test = rng.normal(0.0, 0.0005, size=dur_s * FS)
    loud_ts = (2_000_000_000, 2_300_000_000, 2_600_000_000)
    # Quiet coda whose click 0 collides (5 ms after loud click 0), clicks 1-2 clean
    quiet_ts = (2_005_000_000, 2_450_000_000, 2_750_000_000)
    for t in loud_ts:
        idx = round(t * FS / SEC)
        y_test[idx - 144 : idx + 145] += 0.5 * click
    for t in quiet_ts:
        idx = round(t * FS / SEC)
        y_test[idx - 144 : idx + 145] += 0.05 * click  # 20 dB quieter
    y_filt = bandpass_2_20k(y_test)
    c_l = Coda("SYN-01", 1, loud_ts, (300 * MS, 300 * MS), loud_ts[0], loud_ts[-1])
    c_q = Coda("SYN-01", 2, quiet_ts, (445 * MS, 300 * MS), quiet_ts[0], quiet_ts[-1])
    measure_coda_levels([c_l, c_q], y_filt)
    assert c_l.n_clean_snr == 2 and c_q.n_clean_snr == 2, (c_l.n_clean_snr, c_q.n_clean_snr)
    assert c_q.level_c1_db is None, "Colliding click 1 should be excluded"
    diff_db = c_l.level_db - c_q.level_db
    assert 19.0 <= diff_db <= 21.0, f"Expected ~20 dB gap without leak, got {diff_db:.2f}"

    # 2. Echo copy rejection test
    echo_ts = tuple(t + 350 * MS for t in loud_ts)
    c_e = Coda("SYN-01", 3, echo_ts, (300 * MS, 300 * MS), echo_ts[0], echo_ts[-1])
    c_e.level_db = c_l.level_db - 12.0
    pairs_e, cnt_e = extract_pairs([c_l, c_e], "SYN-01")
    assert cnt_e["join_echo"] == 1 and len(pairs_e) == 0, (cnt_e, pairs_e)

    # 3. Symmetric null vs planted post-onset masking across 10 synthetic clusters
    sym_j, sym_c, mask_j, mask_c = [], [], [], []
    for k in range(10):
        stem = f"SYN-{k:02d}"
        t_loud = np.sort(rng.uniform(2.0, 200.0, size=35))
        t_quiet = np.sort(rng.uniform(2.0, 200.0, size=35))
        codas_sym = []
        rid = 1
        for t in t_loud:
            t0 = round(float(t) * SEC)
            ts = tuple(t0 + j * 180 * MS for j in range(5))
            c = Coda(stem, rid, ts, (180 * MS,) * 4, ts[0], ts[-1], level_db=-10.0)
            codas_sym.append(c)
            rid += 1
        for t in t_quiet:
            t0 = round(float(t) * SEC)
            ts = tuple(t0 + j * 210 * MS for j in range(4))
            c = Coda(stem, rid, ts, (210 * MS,) * 3, ts[0], ts[-1], level_db=-20.0)
            codas_sym.append(c)
            rid += 1
        codas_sym.sort(key=lambda c: (c.t_start, c.row_id))
        ps, _ = extract_pairs(codas_sym, stem)
        sym_j.extend(p for p in ps if p.window == "join")
        sym_c.extend(p for p in ps if p.window == "ctrl")

        # Planted masking: remove 80% of quiet codas starting during a loud coda [t_L, t_L + 1s]
        loud_starts = [c.t_start for c in codas_sym if c.level_db > -15.0]
        codas_mask = []
        for c in codas_sym:
            if c.level_db < -15.0 and any(0 < c.t_start - tl <= W_JOIN_MAX_NS for tl in loud_starts):
                if rng.random() < 0.85:
                    continue
            codas_mask.append(c)
        pm, _ = extract_pairs(codas_mask, stem)
        mask_j.extend(p for p in pm if p.window == "join")
        mask_c.extend(p for p in pm if p.window == "ctrl")

    res_sym = cluster_inference(sym_j, sym_c, n_draws=2000)
    res_mask = cluster_inference(mask_j, mask_c, n_draws=2000)
    assert res_sym["verdict"] != "H_MASK_SUPPORTED", res_sym
    assert 0.35 <= res_sym["p_ql"] <= 0.65, res_sym["p_ql"]
    assert res_mask["verdict"] == "H_MASK_SUPPORTED", res_mask

    # 4. Pulse-injection masking check: loud 1-s burst masks a quiet click placed AFTER onset
    y_inj = rng.normal(0.0, 0.0005, size=10 * FS)
    anc_t = 5 * SEC
    # Build dense loud clicks at 0..0.9 s after anc_t (every 20 ms) so +0.25..+0.85 s is cluttered
    for off_ms in range(0, 950, 20):
        idx = round((anc_t + off_ms * MS) * FS / SEC)
        y_inj[idx - 144 : idx + 145] += 0.4 * click
    # Clean donor at 1.0 s
    d_t = 1 * SEC
    for k in range(3):
        idx = round((d_t + k * 250 * MS) * FS / SEC)
        y_inj[idx - 144 : idx + 145] += 0.1 * click
    y_inj_f = bandpass_2_20k(y_inj)
    c_d = Coda("SYN-INJ", 1, (d_t, d_t + 250 * MS, d_t + 500 * MS), (250 * MS, 250 * MS), d_t, d_t + 500 * MS)
    c_a = Coda("SYN-INJ", 2, (anc_t, anc_t + 20 * MS, anc_t + 40 * MS), (20 * MS, 20 * MS), anc_t, anc_t + 940 * MS)
    measure_coda_levels([c_d, c_a], y_inj_f)
    inj = pulse_injection_test_c(y_inj_f, [c_d, c_a])
    b_12 = sum(v[1] for (dl, _), v in inj.items() if dl == 12.0)
    a_12 = sum(v[2] for (dl, _), v in inj.items() if dl == 12.0)
    assert b_12 > a_12, f"Expected Before > After recovery under loud burst masking: {b_12} vs {a_12}"

    print("SELF-TESTS PASSED:",
          f"collision_guard={diff_db:.2f}dB",
          f"echo_screen=1/1",
          f"sym_pQL={res_sym['p_ql']:.3f}({res_sym['verdict']})",
          f"mask_pQL={res_mask['p_ql']:.3f}({res_mask['verdict']})",
          f"inj_12dB={b_12}vs{a_12}")


def _partial_echo_matches(a_ts: tuple, b_ts: tuple, tol_ns: int = 5 * MS) -> tuple[int, float]:
    """Post hoc helper: max clicks in B matching A + tau within tol_ns for constant tau > 0."""
    best = 0
    best_tau = 0
    for ta in a_ts:
        for tb in b_ts:
            tau = tb - ta
            if tau <= 0:
                continue
            cnt = sum(1 for x in b_ts if any(abs((x - y) - tau) <= tol_ns for y in a_ts))
            if cnt > best:
                best = cnt
                best_tau = tau
    return best, best_tau / MS


def run_posthoc_diagnostics(j6_all: list[PairRec], codas_by_stem: dict[str, list[Coda]]):
    """Post hoc diagnostics (added after frozen scoring; leaves all frozen scores unchanged)."""
    from scipy import stats

    print("\n=== POST HOC DIAGNOSTICS (exploratory, added after scoring) ===")
    pe5, pe10 = [], []
    for p in j6_all:
        b5, _ = _partial_echo_matches(p.a.ts, p.b.ts, 5 * MS)
        b10, _ = _partial_echo_matches(p.a.ts, p.b.ts, 10 * MS)
        pe5.append((p, b5, b5 / len(p.b.ts)))
        pe10.append((p, b10, b10 / len(p.b.ts)))

    for label, subset in [
        ("const-lag >=3 clicks & >=80% B (5ms)", [x[0] for x in pe5 if x[1] >= 3 and x[2] >= 0.80]),
        ("const-lag >=3 clicks & >=60% B (5ms)", [x[0] for x in pe5 if x[1] >= 3 and x[2] >= 0.60]),
        ("excluding const-lag >=3 & >=60% (5ms)", [x[0] for x in pe5 if not (x[1] >= 3 and x[2] >= 0.60)]),
        ("excluding const-lag >=3 & >=60% (10ms)", [x[0] for x in pe10 if not (x[1] >= 3 and x[2] >= 0.60)]),
    ]:
        ql = sum(p.dl_db > 0 for p in subset)
        lq = sum(p.dl_db < 0 for p in subset)
        pql = ql / (ql + lq) if (ql + lq) else float("nan")
        print(f"  {label:40s}: Q->L={ql:2d} L->Q={lq:2d} tot={ql+lq:2d} p_QL={pql:.4f}")

    rhos = []
    for stem in sorted(codas_by_stem):
        val = [c for c in codas_by_stem[stem] if c.level_db is not None]
        if len(val) >= 6:
            ts = np.array([c.t_start / SEC for c in val])
            lv = np.array([c.level_db for c in val])
            r1 = float(np.corrcoef(lv[:-1], lv[1:])[0, 1])
            rt = float(stats.spearmanr(ts, lv).statistic)
            rhos.append((stem, len(val), r1, rt))
    print(f"  temporal_loudness_drift (files={len(rhos)}): "
          f"median_lag1_r={np.median([x[2] for x in rhos]):.4f} "
          f"median_abs_spearman_time={np.median([abs(x[3]) for x in rhos]):.4f}")


def run_analysis(root: Path, details: bool = False, posthoc: bool = False):
    sos_3_20 = signal.butter(4, [3000, 20000], fs=FS, btype="bandpass", output="sos")
    funnel = Counter()
    all_pairs: list[PairRec] = []
    pair_counts = Counter()
    codas_by_stem: dict[str, list[Coda]] = {}
    inj_totals = defaultdict(lambda: [0, 0, 0])
    inj_files = 0
    file_summary = []

    for stem in STEMS:
        xls_p = checked(root, f"Remote/{stem}.xls")
        wav_p = checked(root, f"Remote/{stem}.WAV")
        codas, f_cnt = parse_xls_codas(xls_p, stem)
        funnel.update(f_cnt)

        x, fs = sf.read(wav_p, always_2d=True)
        if fs != FS:
            raise ValueError(f"Unexpected sample rate {fs} in {stem}")
        x0 = x[:, 0].astype(np.float64)
        y = bandpass_2_20k(x0, fs)
        y_3_20 = signal.sosfiltfilt(sos_3_20, x0)

        measure_coda_levels(codas, y, fs)
        n_valid = sum(c.level_db is not None for c in codas)
        funnel["level_valid_codas"] += n_valid
        funnel["level_excluded_codas"] += len(codas) - n_valid
        codas_by_stem[stem] = codas

        pairs, p_cnt = extract_pairs(codas, stem, y_3_20)
        all_pairs.extend(pairs)
        pair_counts.update(p_cnt)

        inj = pulse_injection_test_c(y, codas, fs)
        if inj:
            inj_files += 1
            for k, v in inj.items():
                inj_totals[k][0] += v[0]
                inj_totals[k][1] += v[1]
                inj_totals[k][2] += v[2]

        j6 = [p for p in pairs if p.window == "join" and abs(p.dl_db) >= PRIMARY_DL_DB]
        file_summary.append((stem, stem_cluster(stem), date_cluster(stem), len(codas), n_valid,
                             sum(p.dl_db >= PRIMARY_DL_DB for p in j6),
                             sum(p.dl_db <= -PRIMARY_DL_DB for p in j6)))

    join_all = [p for p in all_pairs if p.window == "join"]
    ctrl_all = [p for p in all_pairs if p.window == "ctrl"]
    near_all = [p for p in all_pairs if p.window == "near"]

    print("=== SELECTION FUNNEL (S62R, 33 files) ===")
    for k in ("raw_rows", "invalid", "exact_dups", "dedup_codas", "level_valid_codas", "level_excluded_codas"):
        print(f"  {k}: {funnel[k]}")
    print("=== PAIR SCREENING ===")
    for w in ("near", "join", "ctrl"):
        print(f"  {w}: raw={pair_counts[w+'_raw']} echo_excluded={pair_counts[w+'_echo']} "
              f"no_level={pair_counts[w+'_nolevel']} valid={pair_counts[w+'_valid']}")

    # Primary inference (stem-clusters)
    res_stem = cluster_inference(join_all, ctrl_all, "cluster", PRIMARY_DL_DB, "dl_db")
    res_date = cluster_inference(join_all, ctrl_all, "date_cl", PRIMARY_DL_DB, "dl_db")

    def fmt_res(title, r):
        print(f"\n=== {title} ===")
        print(f"  W_join (0.2-1.0s, |dL|>=6dB): Q->L={r['n_ql']} L->Q={r['n_lq']} total={r['n_tot']} "
              f"active_clusters={r['active_clusters']}")
        print(f"  p_QL={r['p_ql']:.6f} (95% CI {r['ci_p'][0]:.6f}..{r['ci_p'][1]:.6f}) "
              f"OR_QL={r['or_ql']:.4f}")
        print(f"  cluster_mean_pQL={r['p_cl_mean']:.6f} (95% CI {r['ci_cl'][0]:.6f}..{r['ci_cl'][1]:.6f})")
        print(f"  W_ctrl (2.0-4.0s non-ovl): Q->L={r['ctrl_ql']} L->Q={r['ctrl_lq']} total={r['ctrl_tot']} "
              f"p_ctrl={r['p_ctrl']:.6f}")
        print(f"  delta_p (join - ctrl)={r['delta_p']:+.6f} (95% CI {r['ci_dp'][0]:+.6f}..{r['ci_dp'][1]:+.6f}, "
              f"draws={r['boot_dp_draws']})")
        print(f"  sign_flip[{r['sign_mode']}]: p_two={r['p_sign_two']:.6f} p_one(Q->L)={r['p_sign_one']:.6f}")
        print(f"  LOCO p_QL={r['loco_p_range'][0]:.6f}..{r['loco_p_range'][1]:.6f} "
              f"LOCO delta_p={r['loco_dp_range'][0]:+.6f}..{r['loco_dp_range'][1]:+.6f}")
        print(f"  VERDICT: {r['verdict']}")

    fmt_res("PRIMARY: STEM-CLUSTERS (27 possible)", res_stem)
    fmt_res("SENSITIVITY: DATE-MERGED CLUSTERS (23 possible)", res_date)

    # Overlap decomposition
    ovl_j = [p for p in join_all if p.overlapping]
    nonovl_j = [p for p in join_all if not p.overlapping]
    fmt_res("DECOMPOSITION: OVERLAPPING (t_B < end_A)", cluster_inference(ovl_j, ctrl_all, "cluster"))
    fmt_res("DECOMPOSITION: NON-OVERLAPPING (t_B >= end_A)", cluster_inference(nonovl_j, ctrl_all, "cluster"))

    # Near-coincident diagnostic (0-0.2 s)
    fmt_res("DIAGNOSTIC: NEAR-COINCIDENT (0.0-0.2s)", cluster_inference(near_all, ctrl_all, "cluster"))

    # Dose-response tiers
    print("\n=== DOSE-RESPONSE TIERS (W_join 0.2-1.0s vs W_ctrl 2.0-4.0s) ===")
    for label, lo, hi in [("<3dB", 0.0, 3.0), ("3-6dB", 3.0, 6.0), ("6-12dB", 6.0, 12.0), (">=12dB", 12.0, 1e9)]:
        jp = [p for p in join_all if lo <= abs(p.dl_db) < hi and p.dl_db != 0.0]
        cp = [p for p in ctrl_all if lo <= abs(p.dl_db) < hi and p.dl_db != 0.0]
        jq = sum(p.dl_db > 0 for p in jp)
        jl = sum(p.dl_db < 0 for p in jp)
        cq = sum(p.dl_db > 0 for p in cp)
        cl_ = sum(p.dl_db < 0 for p in cp)
        pj = jq / (jq + jl) if (jq + jl) else float("nan")
        pc = cq / (cq + cl_) if (cq + cl_) else float("nan")
        print(f"  {label:>6s}: join Q->L={jq:3d} L->Q={jl:3d} (p={pj:.4f}) | ctrl Q->L={cq:3d} L->Q={cl_:3d} (p={pc:.4f})")

    # Disjoint, waveform-dissimilar, and level sensitivities
    j6_all = [p for p in join_all if abs(p.dl_db) >= PRIMARY_DL_DB]
    c6_all = [p for p in ctrl_all if abs(p.dl_db) >= PRIMARY_DL_DB]
    fmt_res("SENSITIVITY: DISJOINT NEAREST-NEIGHBOR PAIRS",
            cluster_inference(disjoint_nearest(j6_all), disjoint_nearest(c6_all), "cluster"))
    wf_j = [p for p in j6_all if p.wf_pass is True]
    wf_fail = sum(p.wf_pass is False for p in j6_all)
    wf_none = sum(p.wf_pass is None for p in j6_all)
    print(f"\n  [#62 waveform two-source screen on W_join |dL|>=6dB: pass={len(wf_j)} fail={wf_fail} weak={wf_none}]")
    fmt_res("SENSITIVITY: #62 WAVEFORM-DISSIMILAR PAIRS ONLY",
            cluster_inference(wf_j, ctrl_all, "cluster"))

    for label, attr in [("CLICK-1 ONLY (onset-available)", "dl_c1"),
                        ("PEAK AMPLITUDE dB", "dl_peak"),
                        ("MEAN FLANK BG SNR", "dl_meanbg"),
                        ("STRICT +-30ms COLLISION GUARD", "dl_30ms")]:
        fmt_res(f"SENSITIVITY: {label}", cluster_inference(join_all, ctrl_all, "cluster", PRIMARY_DL_DB, attr))

    # Test B: Circular rotations
    print("\n=== TEST B: WITHIN-FILE CIRCULAR ROTATION (Low vs High, 0.2-1.0s) ===")
    for mode in ("median", "tertile"):
        rb = rotation_test_b(codas_by_stem, mode=mode)
        print(f"  mode={rb['mode']:7s} files={rb['files']:2d} | "
              f"Low->High: {rb['obs_lh']}/{rb['exp_lh']:.2f} (O/E={rb['oe_lh']:.4f}, p={rb['p_lh']:.4f}) | "
              f"High->Low: {rb['obs_hl']}/{rb['exp_hl']:.2f} (O/E={rb['oe_hl']:.4f}, p={rb['p_hl']:.4f}) | "
              f"R_dir={rb['r_dir']:.4f} p_dir_one={rb['p_dir_one']:.4f}")

    # Test C: Pulse injection
    print(f"\n=== TEST C: DIRECT PULSE-INJECTION VISIBILITY (files={inj_files}) ===")
    for dl_inj in (6.0, 12.0, 18.0):
        tot_n = sum(inj_totals[(dl_inj, d)][0] for d in (250, 450, 650, 850))
        tot_b = sum(inj_totals[(dl_inj, d)][1] for d in (250, 450, 650, 850))
        tot_a = sum(inj_totals[(dl_inj, d)][2] for d in (250, 450, 650, 850))
        rb = tot_b / tot_n if tot_n else float("nan")
        ra = tot_a / tot_n if tot_n else float("nan")
        ratio = rb / ra if ra > 0 else float("nan")
        print(f"  dL_inj={dl_inj:4.1f}dB: n={tot_n:4d} Before={tot_b:4d} ({rb*100:5.2f}%) "
              f"After={tot_a:4d} ({ra*100:5.2f}%) V_before/V_after={ratio:.4f}")
        for d in (250, 450, 650, 850):
            nn, nb, na = inj_totals[(dl_inj, d)]
            if nn:
                print(f"    delta={d}ms: Before={nb}/{nn} ({nb/nn*100:5.1f}%) After={na}/{nn} ({na/nn*100:5.1f}%)")

    print("\n=== PER-CLUSTER SUMMARY (stem-clusters with pairs) ===")
    for cl, jq, jl, cq, cl_ in res_stem["per_cluster"]:
        print(f"  {cl:12s} join Q->L={jq:2d} L->Q={jl:2d} | ctrl Q->L={cq:2d} L->Q={cl_:2d}")

    if details:
        print("\n=== DETAILS: PRIMARY W_JOIN PAIRS (|dL|>=6dB) ===")
        for p in sorted(j6_all, key=lambda q: (q.stem, q.a.t_start, q.b.t_start)):
            tag = "Q->L" if p.dl_db > 0 else "L->Q"
            print(f"  pair {p.stem} {p.cluster} rowA={p.a.row_id} rowB={p.b.row_id} "
                  f"tA={p.a.t_start/SEC:.4f} tB={p.b.t_start/SEC:.4f} dt={p.dt_ns/MS:.1f}ms "
                  f"ovl={int(p.overlapping)} LA={p.a.level_db:.2f} LB={p.b.level_db:.2f} "
                  f"dL={p.dl_db:+.2f} {tag} wf={p.wf_pass}")

    if posthoc:
        run_posthoc_diagnostics(j6_all, codas_by_stem)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", type=Path, help="External data directory containing Remote/")
    ap.add_argument("--test", action="store_true", help="Run synthetic unit tests only")
    ap.add_argument("--details", action="store_true", help="Print per-pair rows")
    ap.add_argument("--posthoc", action="store_true", help="Append labelled post hoc diagnostics")
    args = ap.parse_args()
    if args.test:
        run_self_tests()
    elif args.root is not None:
        run_analysis(args.root, details=args.details, posthoc=args.posthoc)
    else:
        ap.error("Provide root directory or --test")
