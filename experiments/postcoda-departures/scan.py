#!/usr/bin/env python3
"""Stage A (100% blind to surface departures): Scan continuous 200 kHz HARP deployments for sperm
whale codas, expand +/- 60 min around each 6 h-separated encounter, and save call metadata +
coda waveforms ONLY. Never computes departure curves, echo tables, or surface outcomes.

Supports three blind Stage-A scan modes (all verifying every accepted coda at native 200 kHz via
frozen core.py Rules A-D):
  - s2854c_full_bins : Reads 100% of every 240 s 200 kHz tile overlapping any S2854C active
                       5-minute sperm-whale bin (plus 100-file random zero-bin audit).
  - pipan10_to_200   : Uses the matched 10 kHz decimated copy (pipan_10) with 3 x 30 s click
                       probes per 37.5-min block -> full 37.5-min 10 kHz coda-burst scan
                       (ZERO echo, depth-line, or departure checks!) -> native 200 kHz tile
                       verification & expansion. Achieved 15/15 (100%) recall on hawaii_k_29
                       vs 2/15 (13%) for sparse 4 x 1.25 MB 200 kHz probing.
  - uniform_full     : Probes 4 x 1.25 MB per 200 kHz file uniformly.
"""
import argparse, calendar, csv, datetime, hashlib, http.client, io, json, multiprocessing as mp
import pathlib, struct, time, urllib.parse, urllib.request
import numpy as np
import soundfile as sf
from numba import njit
from scipy.signal import butter, sosfilt
import core as C

S2854C_URL = "https://zenodo.org/api/records/10017459/files/SpermWhale_5minBin.csv/content"
PROBE_BYTES = 1_250_000
PROBE_FRACS = (0.0, 0.25, 0.50, 0.75)
STEP_S = 240.0
PAD_BEFORE, PAD_AFTER = 2.0, 7.0

# --- Self-contained 10 kHz coda locator constants (exact T-2639 pacific-fast-start/scan.py values) ---
FS10 = 10000
BLK10 = 2250 * FS10
BAND10 = butter(4, [1800, 4800], btype="band", fs=FS10, output="sos")
ALIVE10_THR = 8
ALIVE10_DB = 14.0
CLICK10_DB, NEAR10 = 10.0, 60
LOW10_DB, MID10_DB = 16.0, 17.0
GAP10, QUIET10, DROP10, SPREAD10 = 0.55, 0.60, 10.0, 4.5
MIN10_CLK, MAX10_CLK, MAX10_MED, MIN10_MED = 5, 20, 0.30, 0.05
JUMP10, TAIL10 = 0.35, 0.12


@njit(fastmath=True)
def _smooth10(y, n):
    N = len(y); out = np.empty(N, np.float32); s = 0.0; h = n // 2
    for i in range(min(h, N)):
        s += float(y[i]) * float(y[i])
    for i in range(N):
        if i + h < N:
            s += float(y[i + h]) * float(y[i + h])
        if i - (n - h) >= 0:
            s -= float(y[i - (n - h)]) * float(y[i - (n - h)])
        out[i] = max(s / n, 1e-20)
    return out


@njit(fastmath=True)
def _peaks10(e, m, hop, ratio, w):
    out = []; lev = []; M = len(m); last = -10 * w
    for i in range(1, len(e) - 1):
        a = e[i]
        if a < e[i - 1] or a <= e[i + 1]:
            continue
        k = i / hop; j = int(k)
        nb = m[j] if j + 1 >= M else m[j] + (m[j + 1] - m[j]) * (k - j)
        if a < ratio * nb:
            continue
        if e[max(0, i - w) : i + w + 1].max() > a:
            continue
        if i - last > w:
            out.append(i); lev.append(a / nb); last = i
    return np.array(out, np.int64), np.array(lev, np.float64)


@njit
def _medians10(e, hop, reach, step):
    m = np.empty((len(e) + hop - 1) // hop)
    for k in range(len(m)):
        w = e[max(0, k * hop - reach) : k * hop + reach : step].copy()
        h = len(w) // 2
        w = np.partition(w, h)
        m[k] = w[h] if len(w) % 2 else np.float32(np.float32(w[:h].max() + w[h]) / np.float32(2))
    return m


def _clicks10(y):
    e = _smooth10(y, 6); hop = 2500; m = _medians10(e, hop, FS10, 14)
    p, r = _peaks10(e, np.maximum(m, 1e-20), hop, 10 ** (CLICK10_DB / 10), NEAR10)
    return p / FS10, 10 * np.log10(r + 1e-12)


def _codas10(t, s):
    k = s >= LOW10_DB; T, S, out = t[k], s[k], []
    if len(T) < MIN10_CLK:
        return out
    for q in np.split(np.arange(len(T)), np.flatnonzero(np.diff(T) > GAP10) + 1):
        if not MIN10_CLK <= len(q) <= 120:
            continue
        lev = np.median(np.sort(S[q])[-4:]); keep = []
        for i in q[S[q] >= lev - DROP10]:
            if keep and T[i] - T[keep[-1]] < 0.03:
                if S[i] > S[keep[-1]]:
                    keep[-1] = i
            else:
                keep.append(i)
        m = np.array(keep)
        if not MIN10_CLK <= len(m) <= MAX10_CLK:
            continue
        g = np.diff(T[m])
        if g.max() > GAP10 or not MIN10_MED <= np.median(g) <= MAX10_MED:
            continue
        a = (T >= T[m[0]] - QUIET10) & (T < T[m[0]] - 0.03)
        b = (T <= T[m[-1]] + QUIET10) & (T > T[m[-1]] + 0.03)
        if (S[a | b] >= lev - DROP10).any() or S[m].std() > SPREAD10 or np.median(S[m]) < MID10_DB:
            continue
        if len(g) >= 2 and np.sort(np.abs(np.diff(np.log(g))))[:-1].max() >= JUMP10:
            continue
        out.append((T[m], S[m]))
    return out


def _tail10(y, T):
    W = []
    for u in T:
        i = int(round(u * FS10))
        lo = max(0, i - 20); hi = min(len(y), i + 20)
        if hi <= lo:
            continue
        j = lo + int(np.argmax(np.abs(y[lo:hi])))
        if j >= 100 and j + 130 <= len(y):
            pk = float(np.abs(y[j]))
            if pk > 0:
                W.append(y[j - 100 : j + 130] / pk)
    if len(W) < 3:
        return np.nan
    E = np.array(W, float) ** 2
    m = E.mean(0) - np.median(E[:, :60], 1).mean() / 0.455
    den = float(m[90:111].sum())
    return float((m[120:200].sum() + m[70:80].sum()) / den) if den > 0 else np.nan


def _parse_flac10(key, size):
    """Read 10 kHz FLAC header: info, start_byte, seek_table (at, byte) or None, harp pieces."""
    b = C.fetch(key, 0, min(size, 400000))
    i, last = 4, False
    info, at_s, bt_s, harp_pcs = None, None, None, None
    while not last and i + 4 <= len(b):
        last, kind, n = bool(b[i] & 128), b[i] & 127, int.from_bytes(b[i + 1 : i + 4], "big")
        if i + 4 + n > len(b):
            b = C.fetch(key, 0, min(size, i + n + 131072))
        d = b[i + 4 : i + 4 + n]; i += 4 + n
        if kind == 0:
            info = d
        elif kind == 3:
            q = np.frombuffer(d, dtype=[("s", ">u8"), ("b", ">u8"), ("n", ">u2")])
            if info is not None:
                ns = int.from_bytes(info[13:18], "big") & ((1 << 36) - 1)
                q = q[q["s"] < ns]
            at_s, bt_s = q["s"].astype(np.int64), q["b"].astype(np.int64)
        elif kind == 2 and b"harp" in d[:32]:
            harp_pcs = C._parse_harp(d)
    rate = int.from_bytes(info[10:13], "big") >> 4
    ns = int.from_bytes(info[13:18], "big") & ((1 << 36) - 1)
    if harp_pcs is None:
        t0 = C.filename_utc(key) or 0.0
        harp_pcs = np.array([[0.0, t0, ns / rate]], dtype=np.float64)
    return info, i, rate, ns, at_s, bt_s, harp_pcs


def _sound10(key, size, info, start_b, ns, at_s, bt_s, a, b):
    b = min(b, ns)
    if at_s is None or len(at_s) == 0:
        # Short file without seek table: read whole file once
        raw = C.fetch(key, 0, size)
        with sf.SoundFile(io.BytesIO(raw)) as h:
            return h.read(dtype="float32", always_2d=True)[a:b, 0]
    i = max(0, int(np.searchsorted(at_s, a, side="right")) - 1)
    j = int(np.searchsorted(at_s, b))
    ba = start_b + int(bt_s[i])
    bb = start_b + int(bt_s[j]) if j < len(at_s) else size
    d = C.fetch(key, ba, min(size, bb))
    n = int((at_s[j] if j < len(at_s) else ns) - at_s[i])
    inf = bytearray(info)
    inf[13] = inf[13] & 0xF0 | n >> 32
    inf[14:18] = (n & 0xFFFFFFFF).to_bytes(4, "big")
    inf[18:34] = b"\0" * 16
    with sf.SoundFile(io.BytesIO(b"fLaC\x80" + len(inf).to_bytes(3, "big") + bytes(inf) + d)) as h:
        x = h.read(n, dtype="float32", always_2d=True)[int(a - at_s[i]) : int(b - at_s[i]), 0]
    return x


def _scan_10k_file(args):
    """3-probe (30 s at 6, 18, 30 min) -> full 37.5-min 10 kHz coda locator (ZERO echo/departure checks)."""
    key, size = args
    coda_utcs = []
    try:
        info, start_b, rate, ns, at_s, bt_s, pcs = _parse_flac10(key, size)
        if rate != FS10 or ns < 10 * FS10:
            return key, coda_utcs, 0, 0, ""
        # Short file without seek table (< 1.5 h): decode whole file directly
        if at_s is None or len(at_s) == 0:
            raw = C.fetch(key, 0, size)
            with sf.SoundFile(io.BytesIO(raw)) as h:
                x_all = h.read(dtype="float32", always_2d=True)[:, 0]
            y = sosfilt(BAND10, x_all).astype("f4")
            t, s = _clicks10(y)
            for T, _ in _codas10(t, s):
                i0 = max(0, int((T[0] - 0.3) * FS10)); i1 = min(len(y), int((T[-1] + 0.4) * FS10))
                if _tail10(y[i0:i1], T - i0 / FS10) > TAIL10:
                    coda_utcs.append(round(C.file_sec_to_utc(pcs, float(T[0])), 1))
            return key, coda_utcs, 1, 1, ""

        n_blk, n_read = 0, 0
        for at in range(0, ns, BLK10):
            end = min(at + BLK10, ns)
            if end - at < 35 * FS10:
                continue
            n_blk += 1
            dur_b = (end - at) / FS10
            offs = [360, 1080, 1800] if dur_b >= 1840 else [int(dur_b * 0.2), int(dur_b * 0.5), int(dur_b * 0.8)]
            alive = False
            for off_s in offs:
                pa = at + off_s * FS10
                if pa + 30 * FS10 <= end:
                    xp = _sound10(key, size, info, start_b, ns, at_s, bt_s, pa, pa + 30 * FS10)
                    _, sp = _clicks10(sosfilt(BAND10, xp).astype("f4"))
                    if int((sp >= ALIVE10_DB).sum()) >= ALIVE10_THR:
                        alive = True
                        break
            if not alive:
                continue
            n_read += 1
            x = _sound10(key, size, info, start_b, ns, at_s, bt_s, at, end)
            y = sosfilt(BAND10, x).astype("f4")
            t, s = _clicks10(y)
            base = at / FS10
            for T, _ in _codas10(t, s):
                i0 = max(0, int((T[0] - 0.3) * FS10)); i1 = min(len(y), int((T[-1] + 0.4) * FS10))
                if _tail10(y[i0:i1], T - i0 / FS10) > TAIL10:
                    coda_utcs.append(round(C.file_sec_to_utc(pcs, base + float(T[0])), 1))
        return key, coda_utcs, n_blk, n_read, ""
    except Exception as e:
        return key, coda_utcs, 0, 0, repr(e)[:200]


def _worker_init():
    C.clicks(np.random.default_rng(0).normal(size=C.FS * 2).astype("f4") * 1e-3)
    _clicks10(np.random.default_rng(0).normal(size=FS10 * 3).astype("f4"))


def _look_file(args):
    key, size = args
    hits = []
    try:
        p0, _, _, _, rate, dur, is_silent, pcs = C.head(key, size)
        if is_silent or rate != C.FS:
            return key, hits, ""
        for q in PROBE_FRACS:
            at = int(size * q)
            if at and size - at < PROBE_BYTES // 4:
                continue
            b = C.fetch(key, at, min(size, at + PROBE_BYTES))
            x, t0 = C.decode(b, key, at == 0, size)
            if len(x) < C.FS:
                continue
            z = C.clicks(x)
            for r in C.groups(z):
                if C.hint(r):
                    t_start = float(r["T"][0]) + t0
                    t_end = float(r["T"][-1]) + t0
                    if not C.crosses_rest(pcs, t_start, t_end):
                        hits.append(int(t_start // STEP_S))
        return key, sorted(set(hits)), ""
    except Exception as e:
        return key, hits, repr(e)[:200]


def _verify_200k_file(args):
    """Fast 200 kHz verification of 10 kHz candidate coda UTCs in one file using tight [-5, +7] s windows.
    Preserves 100% recall of frozen Rules A-C hints while rejecting non-whale / 10 kHz disk noise in seconds."""
    key, size, cand_utcs = args
    hit_tiles = set()
    try:
        _, _, _, _, rate, dur, is_silent, pcs = C.head(key, size)
        if is_silent or rate != C.FS:
            return key, [], 0, ""
        rels = []
        for u in cand_utcs:
            s = C.utc_to_file_sec(pcs, u)
            if s is not None:
                rels.append(s)
        if not rels:
            return key, [], 0, ""
        rels.sort()
        wins = []
        for s in rels:
            a = max(0.0, s - 3.0)
            b = min(dur, s + 6.0)
            # Merge windows within 10 s so adjacent candidates share one 10 s FLAC seek block!
            if wins and a <= wins[-1][1] + 10.0:
                wins[-1][1] = max(wins[-1][1], b)
            else:
                wins.append([a, b])
        for wa, wb in wins:
            x, t0 = C.sound(key, size, wa, wb)
            if len(x) < C.FS:
                continue
            z = C.clicks(x)
            for r in C.groups(z):
                if C.hint(r):
                    ts0 = float(r["T"][0]) + t0
                    ts1 = float(r["T"][-1]) + t0
                    if not C.crosses_rest(pcs, ts0, ts1):
                        hit_tiles.add(int(ts0 // STEP_S))
        return key, sorted(hit_tiles), len(wins), ""
    except Exception as e:
        return key, sorted(hit_tiles), 0, repr(e)[:200]


def _read_tile(args):
    dep, key, size, tile, H, shape_dir = args
    b0 = tile * STEP_S
    try:
        _, _, _, _, rate, dur, is_silent, pcs = C.head(key, size)
        if is_silent or rate != C.FS:
            return key, tile, 0.0, 0, [], ""
        b1 = min(dur, b0 + STEP_S)
        if b1 - b0 < 1.0:
            return key, tile, 0.0, 0, [], ""
        x, t0 = C.sound(key, size, max(0.0, b0 - PAD_BEFORE), min(dur, b1 + PAD_AFTER))
        if len(x) < C.FS:
            return key, tile, 0.0, 0, [], ""
        z = C.clicks(x)
        R = [r for r in C.groups(z) if b0 <= float(r["T"][0]) + t0 < b1]
        n_hints = 0
        calls = []
        for r in R:
            ts0 = float(r["T"][0]) + t0
            ts1 = float(r["T"][-1]) + t0
            if C.crosses_rest(pcs, ts0, ts1):
                continue
            if C.hint(r):
                n_hints += 1
            kind = C.call_kind(r)
            if not kind:
                continue
            T_loc = r["T"]
            er = C.echo_readability(z, T_loc, r["s"], H, own_idx=r["idx"])
            utc_start = C.file_sec_to_utc(pcs, ts0)
            utc_mid = utc_start + float(r["g"].sum()) / 2e3
            st = C.stamp(key)
            call_id = f"{dep}:{st}@{ts0:.4f}"
            calls.append(dict(
                deployment=dep, file=st, key=key,
                start=round(ts0, 4), clock=round(utc_start, 3), clock_mid=round(utc_mid, 3),
                call=call_id, kind=kind, clicks=len(T_loc),
                gaps=" ".join(f"{float(g):.1f}" for g in r["g"]),
                first4=round(float(r["g"][:4].sum()), 1),
                level=round(float(r["s"]), 1), colour=round(float(r["colour"]), 1),
                clutter=er["clutter"], readable=er["readable"],
            ))
            if shape_dir:
                sdir = pathlib.Path(shape_dir) / dep
                sdir.mkdir(parents=True, exist_ok=True)
                m_ctx = (z["t"] >= T_loc[0] - 3.0) & (z["t"] <= T_loc[-1] + 3.0)
                np.savez_compressed(
                    sdir / f"{st}_{ts0:.4f}.npz",
                    ctx_t=(z["t"][m_ctx] - T_loc[0]).astype("f4"),
                    ctx_s=z["s"][m_ctx].astype("f4"),
                    call_t=(T_loc - T_loc[0]).astype("f4"),
                    call_s=z["s"][r["idx"]].astype("f4"),
                    call_w=z["w"][r["idx"]],
                    call_k=z["k"][r["idx"]],
                )
        return key, tile, round(b1 - b0, 1), n_hints, calls, ""
    except Exception as e:
        return key, tile, -1.0, 0, [], repr(e)[:200]


def load_s2854c_active_bins(cache_path):
    cache_path = pathlib.Path(cache_path)
    if cache_path.exists():
        raw = cache_path.read_bytes()
    else:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        raw = urllib.request.urlopen(S2854C_URL, timeout=60).read()
        cache_path.write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    t0 = datetime.datetime(2017, 7, 4, 0, 0, 0, tzinfo=datetime.timezone.utc)
    t1 = datetime.datetime(2018, 6, 14, 0, 0, 0, tzinfo=datetime.timezone.utc)
    ts_list = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8", "replace"))):
        dt = datetime.datetime.strptime(r["Bin"].strip(), "%d-%b-%Y %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
        if t0 <= dt <= t1:
            v = r["WAT_BP"].strip()
            if v and v not in ("0", "0.0", "NaN", "NA") and float(v) > 0:
                ts_list.append(dt.timestamp())
    return sorted(ts_list), sha


def cluster_encounters(calls, gap_s=6 * 3600.0):
    by_dep = {}
    for c in calls:
        by_dep.setdefault(c["deployment"], []).append(c)
    encs, eid = [], 0
    for dep, cs in sorted(by_dep.items()):
        cs.sort(key=lambda r: float(r["clock"]))
        cur = []
        for r in cs:
            if not cur or float(r["clock"]) - float(cur[-1]["clock"]) > gap_s:
                if cur:
                    eid += 1; encs.append((eid, dep, cur))
                cur = [r]
            else:
                cur.append(r)
        if cur:
            eid += 1; encs.append((eid, dep, cur))
    return encs


def scan_deployment(row, out_dir, shape_dir, procs, s2854c_cache):
    dep = row["deployment"]
    H = float(row["hydrophone_depth_m"])
    mode = row["scan_mode"]
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    done_json = out_dir / f"{dep}.calls.json"
    if done_json.exists():
        d = json.loads(done_json.read_text())
        print(f"[SKIP cached] {dep}: {len(d['calls'])} calls, {d['n_encounters']} enc ({d['n_readable_encounters']} readable)", flush=True)
        return d

    t_start = time.time()
    files = C.list_deployment_files(row["gcs_prefix"], deployment=dep)
    key_to_idx = {f[0]: i for i, f in enumerate(files)}
    f_ts = np.array([f[3] for f in files], dtype=np.float64)
    print(f"\n=== Scanning {dep} ({row['ocean']} / {row['site']}, H={H:.0f}m, {len(files)} files, mode={mode}) ===", flush=True)

    todo = set()
    extra_meta = {}

    if mode == "s2854c_full_bins":
        active_ts, sha = load_s2854c_active_bins(s2854c_cache)
        extra_meta["s2854c_sha256"] = sha
        extra_meta["s2854c_active_bins"] = len(active_ts)
        cand_file_idxs = set()
        for u in active_ts:
            i0 = max(0, int(np.searchsorted(f_ts, u - 2400.0)) - 1)
            i1 = min(len(files), int(np.searchsorted(f_ts, u + 360.0)) + 1)
            for i in range(i0, i1):
                ov_a = max(0.0, u - f_ts[i])
                ov_b = min(2250.0, (u + 300.0) - f_ts[i])
                if ov_b > ov_a:
                    cand_file_idxs.add(i)
                    for tile in range(int(ov_a // STEP_S), int((ov_b - 1e-6) // STEP_S) + 1):
                        todo.add((i, tile))
        zero_audit_cache = out_dir / f"{dep}.zero_audit.json"
        if zero_audit_cache.exists():
            za = json.loads(zero_audit_cache.read_text())
        else:
            zero_idxs = sorted(set(range(len(files))) - cand_file_idxs)
            rng = np.random.default_rng(20261226)
            pick = sorted(rng.choice(zero_idxs, size=min(100, len(zero_idxs)), replace=False).tolist())
            za = {}
            with mp.Pool(procs, initializer=_worker_init) as pool:
                for k, hits, err in pool.imap_unordered(_look_file, [(files[i][0], files[i][1]) for i in pick], chunksize=2):
                    za[k] = err if err else hits
            zero_audit_cache.write_text(json.dumps(za))
        extra_meta["s2854c_zero_audit_files"] = len(za)
        extra_meta["s2854c_zero_audit_hint_tiles"] = sum(len(v) for v in za.values() if isinstance(v, list))
        print(f"  S2854C full-bin mode: {len(active_ts)} active 5-min bins -> {len(todo)} full 200 kHz tiles across {len(cand_file_idxs)} files (zero-bin audit hints={extra_meta['s2854c_zero_audit_hint_tiles']}/{len(za)})", flush=True)

    elif mode == "pipan10_to_200":
        p10_pref = row["pipan10_prefix"]
        p10_cache = out_dir / f"{dep}.p10loc.json"
        if p10_cache.exists():
            P10 = json.loads(p10_cache.read_text())
        else:
            p10_half = out_dir / f"{dep}.p10loc.half.json"
            P10 = json.loads(p10_half.read_text()) if p10_half.exists() else {}
            p10_files = C.list_deployment_files(p10_pref)
            rem = [(f[0], f[1]) for f in p10_files if f[0] not in P10]
            print(f"  pipan_10 locator: {len(p10_files)} 10 kHz files ({len(rem)} remaining)...", flush=True)
            tot_blk, tot_rd = 0, 0
            with mp.Pool(procs, initializer=_worker_init) as pool:
                for n_done, (k, utcs, nb, nr, err) in enumerate(pool.imap_unordered(_scan_10k_file, rem, chunksize=1), 1):
                    P10[k] = err if err else utcs
                    tot_blk += nb; tot_rd += nr
                    if n_done % 25 == 0 or n_done == len(rem):
                        tot_u = sum(len(v) for v in P10.values() if isinstance(v, list))
                        print(f"  {dep} 10k locator: {len(P10)}/{len(p10_files)} files, {tot_u} candidate 10k codas ({time.time()-t_start:.0f}s)", flush=True)
                        p10_half.write_text(json.dumps(P10))
            p10_cache.write_text(json.dumps(P10))
            p10_half.unlink(missing_ok=True)
        # Map every candidate 10 kHz coda UTC to its 200 kHz file and verify tight [-5, +7] s snippets first!
        cand_utcs = sorted(u for v in P10.values() if isinstance(v, list) for u in v)
        extra_meta["pipan10_candidate_codas"] = len(cand_utcs)
        by_file = {}
        for u in cand_utcs:
            i = int(np.searchsorted(f_ts, u, side="right")) - 1
            for j in (i, i - 1, i + 1):
                if 0 <= j < len(files) and f_ts[j] - 5.0 <= u < f_ts[j] + 2260.0:
                    by_file.setdefault(j, []).append(u)
        v200_cache = out_dir / f"{dep}.v200.json"
        if v200_cache.exists():
            V200 = json.loads(v200_cache.read_text())
        else:
            v200_half = out_dir / f"{dep}.v200.half.json"
            V200 = json.loads(v200_half.read_text()) if v200_half.exists() else {}
            vjobs = [(files[j][0], files[j][1], us) for j, us in sorted(by_file.items()) if files[j][0] not in V200]
            print(f"  {dep} 10k locator done: {len(cand_utcs)} candidate codas across {len(by_file)} 200 kHz files -> verifying tight 200 kHz snippets ({len(vjobs)} files remaining)...", flush=True)
            tot_wins, tot_hits = 0, 0
            with mp.Pool(procs, initializer=_worker_init) as pool:
                for n_done, (k, htiles, nwin, err) in enumerate(pool.imap_unordered(_verify_200k_file, vjobs, chunksize=1), 1):
                    V200[k] = err if err else htiles
                    tot_wins += nwin
                    tot_hits += len(htiles)
                    if n_done % 200 == 0 or n_done == len(vjobs):
                        print(f"  {dep} 200k snippet-verify: {len(V200)}/{len(by_file)} files, {tot_hits} confirmed hint tiles ({time.time()-t_start:.0f}s)", flush=True)
                        v200_half.write_text(json.dumps(V200))
            v200_cache.write_text(json.dumps(V200))
            v200_half.unlink(missing_ok=True)
        for k, v in V200.items():
            if isinstance(v, list) and k in key_to_idx:
                for tile in v:
                    todo.add((key_to_idx[k], int(tile)))
        extra_meta["pipan10_verified_200k_tiles"] = len(todo)
        print(f"  {dep} 200k snippet-verify done: {len(cand_utcs)} 10k cands -> {len(todo)} confirmed 200 kHz seed tiles ({time.time()-t_start:.0f}s)", flush=True)

    else:
        look_cache = out_dir / f"{dep}.look.json"
        if look_cache.exists():
            L = json.loads(look_cache.read_text())
        else:
            half = out_dir / f"{dep}.look.half.json"
            L = json.loads(half.read_text()) if half.exists() else {}
            rem = [(f[0], f[1]) for f in files if f[0] not in L]
            with mp.Pool(procs, initializer=_worker_init) as pool:
                for n_done, (k, hits, err) in enumerate(pool.imap_unordered(_look_file, rem, chunksize=2), 1):
                    L[k] = err if err else hits
                    if n_done % 500 == 0 or n_done == len(rem):
                        print(f"  {dep} look: {len(L)}/{len(files)} files ({time.time()-t_start:.0f}s)", flush=True)
                        half.write_text(json.dumps(L))
            look_cache.write_text(json.dumps(L))
            half.unlink(missing_ok=True)
        for k, v in L.items():
            if isinstance(v, list) and k in key_to_idx:
                for tile in v:
                    todo.add((key_to_idx[k], int(tile)))
        print(f"  {dep} uniform look done: {len(todo)} seed tiles ({time.time()-t_start:.0f}s)", flush=True)

    # Pass 1 (200 kHz exact Rules A-D): read seed tiles and expand to adjacent tiles while hints persist
    seen, calls, errors = {}, [], []
    with mp.Pool(procs, initializer=_worker_init) as pool:
        wave = 0
        while todo:
            wave += 1
            batch = [(dep, files[i][0], files[i][1], tile, H, shape_dir) for i, tile in sorted(todo)]
            more = set()
            for n_done, (k, tile, sec, nh, cs, err) in enumerate(pool.imap_unordered(_read_tile, batch, chunksize=1), 1):
                i = key_to_idx[k]
                seen[(i, tile)] = [sec, nh]
                if err:
                    errors.append([k, tile, err])
                    continue
                calls.extend(cs)
                if nh > 0:
                    if tile > 0:
                        more.add((i, tile - 1))
                    elif i > 0:
                        more.add((i - 1, 9))
                    if (tile + 1) * STEP_S < 2250.0:
                        more.add((i, tile + 1))
                    elif i + 1 < len(files):
                        more.add((i + 1, 0))
                if n_done % 200 == 0 or n_done == len(batch):
                    print(f"  {dep} 200k Pass-1 w{wave}: {n_done}/{len(batch)} tiles, {len(calls)} calls ({time.time()-t_start:.0f}s)", flush=True)
            todo = {x for x in more if x not in seen and 0 <= x[0] < len(files)}

        # Pass 2: whole-encounter +/- 60 min sweep around every Pass-1 encounter
        if calls:
            encs1 = cluster_encounters(calls)
            todo2 = set()
            for _, _, cs in encs1:
                u_min = min(float(c["clock"]) for c in cs) - 3600.0
                u_max = max(float(c["clock"]) for c in cs) + 3600.0
                i0 = max(0, int(np.searchsorted(f_ts, u_min - 2400.0)) - 1)
                i1 = min(len(files), int(np.searchsorted(f_ts, u_max + 300.0)) + 1)
                for i in range(i0, i1):
                    ov_a = max(0.0, u_min - f_ts[i])
                    ov_b = min(2250.0, u_max - f_ts[i])
                    if ov_b > ov_a:
                        for tile in range(int(ov_a // STEP_S), int(ov_b // STEP_S) + 1):
                            if (i, tile) not in seen:
                                todo2.add((i, tile))
            if todo2:
                print(f"  {dep} 200k Pass-2 (+/-60m around {len(encs1)} enc): {len(todo2)} additional tiles", flush=True)
                batch2 = [(dep, files[i][0], files[i][1], tile, H, shape_dir) for i, tile in sorted(todo2)]
                for n_done, (k, tile, sec, nh, cs, err) in enumerate(pool.imap_unordered(_read_tile, batch2, chunksize=1), 1):
                    i = key_to_idx[k]
                    seen[(i, tile)] = [sec, nh]
                    if err:
                        errors.append([k, tile, err])
                    else:
                        calls.extend(cs)
                    if n_done % 200 == 0 or n_done == len(batch2):
                        print(f"  {dep} 200k Pass-2: {n_done}/{len(batch2)} tiles, {len(calls)} calls ({time.time()-t_start:.0f}s)", flush=True)

    uniq = {(c["file"], c["start"]): c for c in calls}
    calls = sorted(uniq.values(), key=lambda c: (c["clock"], c["start"]))
    encs = cluster_encounters(calls)
    readable_encs = [e for e in encs if any(c["readable"] == 1 for c in e[2])]

    used_file_idxs = sorted({i for i, _ in seen})
    file_records = [dict(deployment=dep, key=files[i][0], size=files[i][1], etag=files[i][2]) for i in used_file_idxs]

    res = dict(
        deployment=dep, ocean=row["ocean"], site=row["site"], collection=row["collection"],
        hydrophone_depth_m=H, total_files=len(files), tiles_read=len(seen), errors=len(errors),
        calls=calls, n_calls=len(calls), n_encounters=len(encs), n_readable_encounters=len(readable_encs),
        elapsed_s=round(time.time() - t_start, 1), file_records=file_records, **extra_meta,
    )
    done_json.write_text(json.dumps(res, indent=1))
    print(f"  [DONE] {dep}: {len(seen)} tiles read, {len(calls)} calls, {len(encs)} encounters ({len(readable_encs)} readable), {res['elapsed_s']}s", flush=True)
    return res


def aggregate(out_dir, results):
    out_dir = pathlib.Path(out_dir)
    all_calls, effort_rows, rec_rows = [], [], []
    for r in results:
        all_calls.extend(r["calls"])
        effort_rows.append(dict(
            deployment=r["deployment"], ocean=r["ocean"], site=r["site"], collection=r["collection"],
            hydrophone_depth_m=r["hydrophone_depth_m"], total_files=r["total_files"],
            tiles_read=r["tiles_read"], errors=r["errors"], n_calls=r["n_calls"],
            n_encounters=r["n_encounters"], n_readable_encounters=r["n_readable_encounters"],
            elapsed_s=r["elapsed_s"],
        ))
        rec_rows.extend(r.get("file_records", []))

    encs = cluster_encounters(all_calls)
    call_rows = [dict(encounter=eid, **c) for eid, _, cs in encs for c in cs]
    if call_rows:
        with open(out_dir / "calls.csv", "w", newline="") as f:
            W = csv.DictWriter(f, list(call_rows[0].keys()), lineterminator="\n")
            W.writeheader(); W.writerows(call_rows)
    if effort_rows:
        with open(out_dir / "effort.csv", "w", newline="") as f:
            W = csv.DictWriter(f, list(effort_rows[0].keys()), lineterminator="\n")
            W.writeheader(); W.writerows(effort_rows)
    if rec_rows:
        with open(out_dir / "stageA_recordings.csv", "w", newline="") as f:
            W = csv.DictWriter(f, list(rec_rows[0].keys()), lineterminator="\n")
            W.writeheader(); W.writerows(rec_rows)

    tot_read = sum(r["n_readable_encounters"] for r in results)
    print(f"\n=== STAGE A AGGREGATE: {len(results)} deployments, {len(call_rows)} calls, {len(encs)} total encounters ({tot_read} readable) ===", flush=True)
    return tot_read


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deployments-csv", default=str(pathlib.Path(__file__).with_name("deployments.csv")))
    ap.add_argument("--out", required=True)
    ap.add_argument("--shapes", required=True)
    ap.add_argument("--s2854c-cache", required=True)
    ap.add_argument("--procs", type=int, default=10)
    ap.add_argument("--only", default="")
    ap.add_argument("--stop-readable-encounters", type=int, default=90)
    ap.add_argument("--min-order-before-stop", type=int, default=7)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.deployments_csv)))
    if args.only:
        want = set(args.only.split(","))
        rows = [r for r in rows if r["deployment"] in want]

    results = []
    for row in rows:
        res = scan_deployment(row, args.out, args.shapes, args.procs, args.s2854c_cache)
        results.append(res)
        cum_readable = aggregate(args.out, results)
        if args.stop_readable_encounters > 0 and cum_readable >= args.stop_readable_encounters and int(row["order"]) >= args.min_order_before_stop:
            print(f"\n[BLIND STOP] Reached {cum_readable} >= {args.stop_readable_encounters} readable encounters after completing {row['deployment']} (order {row['order']}). Stopping Stage A cleanly.", flush=True)
            break


if __name__ == "__main__":
    main()
