"""Independent verification script for T02 S62R remote loudness-order join test.

Written independently from experiments/remote-loudness-join-plan.md without
importing experiments/remote_loudness_join.py. Uses stdlib wave PCM decoding,
brute-force collision and pair scans, and an independent bootstrap/sign-flip engine.
"""
import argparse
import hashlib
import math
import statistics
import wave
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
import xlrd

NS = 10**9
MS = 10**6
FS_EXPECTED = 96_000


def read_wav_channel0_stdlib(path: Path):
    """Independent PCM WAV reader using Python stdlib wave (no soundfile)."""
    with wave.open(str(path), "rb") as w:
        nch = w.getnchannels()
        sw = w.getsampwidth()
        fs = w.getframerate()
        nframes = w.getnframes()
        raw = w.readframes(nframes)
    if fs != FS_EXPECTED:
        raise ValueError(f"Expected {FS_EXPECTED} Hz, got {fs} in {path}")
    if sw == 2:
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        vals = (b[:, 0].astype(np.int32)
                | (b[:, 1].astype(np.int32) << 8)
                | (b[:, 2].astype(np.int32) << 16))
        vals = np.where(vals >= (1 << 23), vals - (1 << 24), vals)
        arr = vals.astype(np.float64) / float(1 << 23)
    elif sw == 4:
        arr = np.frombuffer(raw, dtype="<i4").astype(np.float64) / float(1 << 31)
    else:
        raise ValueError(f"Unsupported sample width {sw} in {path}")
    arr = arr.reshape(nframes, nch)
    return arr[:, 0], fs


def load_remote_hashes():
    p = Path(__file__).with_name("paired-opening.sha256")
    hashes = {}
    for line in p.read_text().splitlines():
        h, rel = line.split()
        if rel.startswith("Remote/"):
            hashes[rel] = h
    return hashes


def verify_file(root: Path, rel: str, expected: str) -> Path:
    path = root / rel
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError(f"Hash mismatch for {rel}")
    return path


def stem_group(stem: str) -> str:
    while stem and stem[-1].islower():
        stem = stem[:-1]
    return stem


def run_check(root: Path):
    hashes = load_remote_hashes()
    stems = sorted({Path(rel).stem for rel in hashes})
    sos = butter(4, [2000.0, 20000.0], fs=FS_EXPECTED, btype="bandpass", output="sos")

    tot_raw = tot_invalid = tot_dups = tot_dedup = tot_valid = 0
    join_raw = join_echo = join_nolvl = join_valid = 0
    ctrl_raw = ctrl_echo = ctrl_nolvl = ctrl_valid = 0
    near_raw = near_echo = near_nolvl = near_valid = 0

    j_ql_by_cl = defaultdict(int)
    j_lq_by_cl = defaultdict(int)
    c_ql_by_cl = defaultdict(int)
    c_lq_by_cl = defaultdict(int)
    ovl_ql = ovl_lq = nonovl_ql = nonovl_lq = 0
    near_ql = near_lq = 0
    tiers_j = defaultdict(lambda: [0, 0])
    tiers_c = defaultdict(lambda: [0, 0])
    c1_ql = c1_lq = pk_ql = pk_lq = strict_ql = strict_lq = 0

    # Test C counters
    inj_acc = defaultdict(lambda: [0, 0, 0])
    taper = np.ones(481, dtype=np.float64)
    for k in range(48):
        w = 0.5 * (1.0 - math.cos(math.pi * k / 48.0))
        taper[k] = w
        taper[480 - k] = w

    for stem in stems:
        xls_p = verify_file(root, f"Remote/{stem}.xls", hashes[f"Remote/{stem}.xls"])
        wav_p = verify_file(root, f"Remote/{stem}.WAV", hashes[f"Remote/{stem}.WAV"])

        wb = xlrd.open_workbook(str(xls_p))
        sh = wb.sheet_by_index(0)
        tot_raw += sh.nrows
        seen_tuples = set()
        rows = []
        for r_i in range(sh.nrows):
            vals = [v for v in sh.row_values(r_i) if v != ""]
            if len(vals) < 2:
                tot_invalid += 1
                continue
            ts = tuple(round(float(v) * NS) for v in vals)
            ok_inc = all(ts[k + 1] > ts[k] for k in range(len(ts) - 1))
            if not ok_inc:
                tot_invalid += 1
                continue
            if ts in seen_tuples:
                tot_dups += 1
                continue
            seen_tuples.add(ts)
            icis = tuple(ts[k + 1] - ts[k] for k in range(len(ts) - 1))
            rows.append({
                "row": r_i + 1, "ts": ts, "icis": icis,
                "start": ts[0], "end": ts[-1],
                "L": None, "L1": None, "Lp": None, "L30": None,
                "c1_snr": None, "c1_j": None,
            })
        rows.sort(key=lambda d: (d["start"], d["row"]))
        tot_dedup += len(rows)

        x0, fs = read_wav_channel0_stdlib(wav_p)
        y = sosfiltfilt(sos, x0)
        nsamp = len(y)
        dur_ns = round(nsamp * NS / fs)

        # Brute-force click collision check and level measurement
        all_other_clicks = [(t, d["row"]) for d in rows for t in d["ts"]]
        for d in rows:
            lvls, pks, s30 = [], [], []
            for k, t_ns in enumerate(d["ts"]):
                if t_ns < 12 * MS or t_ns > dur_ns - 12 * MS:
                    continue
                clash15 = any(r_o != d["row"] and abs(t_o - t_ns) <= 15 * MS
                              for t_o, r_o in all_other_clicks)
                if clash15:
                    continue
                m = round(t_ns * fs / NS)
                if m < 192 or m + 193 > nsamp:
                    continue
                j = (m - 192) + int(np.argmax(np.abs(y[m - 192 : m + 193])))
                if j < 960 or j + 960 > nsamp:
                    continue
                r_sig = math.sqrt(float(np.mean(y[j - 144 : j + 145] ** 2)))
                r_pre = math.sqrt(float(np.mean(y[j - 960 : j - 480] ** 2)))
                r_post = math.sqrt(float(np.mean(y[j + 480 : j + 960] ** 2)))
                snr = 20.0 * math.log10((r_sig + 1e-12) / (min(r_pre, r_post) + 1e-12))
                l_db = 20.0 * math.log10(r_sig + 1e-12)
                p_db = 20.0 * math.log10(float(abs(y[j])) + 1e-12)
                if k == 0:
                    d["c1_snr"] = snr
                    d["c1_j"] = j
                    if snr >= 6.0:
                        d["L1"] = l_db
                if snr >= 6.0:
                    lvls.append(l_db)
                    pks.append(p_db)
                    clash30 = any(r_o != d["row"] and abs(t_o - t_ns) <= 30 * MS
                                  for t_o, r_o in all_other_clicks)
                    if not clash30:
                        s30.append(l_db)
            if len(lvls) >= 2:
                d["L"] = statistics.median(lvls)
                d["Lp"] = statistics.median(pks)
                tot_valid += 1
            if len(s30) >= 2:
                d["L30"] = statistics.median(s30)

        cl = stem_group(stem)
        # Brute-force ordered pairs
        n_r = len(rows)
        for i in range(n_r):
            a = rows[i]
            for j in range(i + 1, n_r):
                b = rows[j]
                dt = b["start"] - a["start"]
                if dt <= 0 or dt > 4000 * MS:
                    continue
                if dt < 200 * MS:
                    win = "near"
                    near_raw += 1
                elif 200 * MS <= dt <= 1000 * MS:
                    win = "join"
                    join_raw += 1
                elif 2000 * MS <= dt <= 4000 * MS and b["start"] > a["end"] + 200 * MS:
                    win = "ctrl"
                    ctrl_raw += 1
                else:
                    continue

                is_echo = (len(a["icis"]) == len(b["icis"])
                           and all(abs(u - v) <= 2 * MS for u, v in zip(a["icis"], b["icis"])))
                if is_echo:
                    if win == "near": near_echo += 1
                    elif win == "join": join_echo += 1
                    else: ctrl_echo += 1
                    continue

                if a["L"] is None or b["L"] is None:
                    if win == "near": near_nolvl += 1
                    elif win == "join": join_nolvl += 1
                    else: ctrl_nolvl += 1
                    continue

                dl = b["L"] - a["L"]
                if win == "near":
                    near_valid += 1
                    if dl >= 6.0: near_ql += 1
                    elif dl <= -6.0: near_lq += 1
                elif win == "join":
                    join_valid += 1
                    ad = abs(dl)
                    tkey = "<3" if ad < 3 else ("3-6" if ad < 6 else ("6-12" if ad < 12 else ">=12"))
                    if dl > 0: tiers_j[tkey][0] += 1
                    elif dl < 0: tiers_j[tkey][1] += 1
                    if dl >= 6.0:
                        j_ql_by_cl[cl] += 1
                        if b["start"] < a["end"]: ovl_ql += 1
                        else: nonovl_ql += 1
                    elif dl <= -6.0:
                        j_lq_by_cl[cl] += 1
                        if b["start"] < a["end"]: ovl_lq += 1
                        else: nonovl_lq += 1
                    if a["L1"] is not None and b["L1"] is not None:
                        d1 = b["L1"] - a["L1"]
                        if d1 >= 6.0: c1_ql += 1
                        elif d1 <= -6.0: c1_lq += 1
                    if a["Lp"] is not None and b["Lp"] is not None:
                        dpk = b["Lp"] - a["Lp"]
                        if dpk >= 6.0: pk_ql += 1
                        elif dpk <= -6.0: pk_lq += 1
                    if a["L30"] is not None and b["L30"] is not None:
                        d30 = b["L30"] - a["L30"]
                        if d30 >= 6.0: strict_ql += 1
                        elif d30 <= -6.0: strict_lq += 1
                else:
                    ctrl_valid += 1
                    ad = abs(dl)
                    tkey = "<3" if ad < 3 else ("3-6" if ad < 6 else ("6-12" if ad < 12 else ">=12"))
                    if dl > 0: tiers_c[tkey][0] += 1
                    elif dl < 0: tiers_c[tkey][1] += 1
                    if dl >= 6.0: c_ql_by_cl[cl] += 1
                    elif dl <= -6.0: c_lq_by_cl[cl] += 1

        # Independent Test C pulse injection
        val_rows = [d for d in rows if d["L"] is not None]
        if len(val_rows) >= 2:
            donors = []
            for d in val_rows:
                if d["c1_snr"] is not None and d["c1_snr"] >= 12.0 and d["c1_j"] is not None:
                    jj = d["c1_j"]
                    if jj >= 240 and jj + 241 <= nsamp:
                        crop = y[jj - 240 : jj + 241] * taper
                        rms = math.sqrt(float(np.mean(crop[96:385] ** 2)))
                        if rms > 0:
                            donors.append(crop / rms)
            if donors:
                k_top = max(1, math.ceil(0.30 * len(val_rows)))
                tops = sorted(val_rows, key=lambda d: (-d["L"], d["row"]))[:k_top]
                margin = round(1.2 * fs)
                ancs = [d for d in tops if margin <= round(d["start"] * fs / NS) <= nsamp - margin]
                for ai, anc in enumerate(ancs):
                    don = donors[ai % len(donors)]
                    anc_rms = 10.0 ** (anc["L"] / 20.0)
                    a0 = round(anc["start"] * fs / NS)
                    for dl_i in (6.0, 12.0, 18.0):
                        pls = don * (anc_rms * 10.0 ** (-dl_i / 20.0))
                        for dms in (250, 450, 650, 850):
                            off = round(dms * fs / 1000)
                            res_pair = []
                            for pos in (a0 - off, a0 + off):
                                if pos < 3000 or pos + 3001 > nsamp:
                                    res_pair = None
                                    break
                                buf = y[pos - 3000 : pos + 3001].copy()
                                opk = float(np.max(np.abs(buf[2904:3097])))
                                buf[2760:3241] += pls
                                kp = 2904 + int(np.argmax(np.abs(buf[2904:3097])))
                                s_rms = math.sqrt(float(np.mean(buf[kp - 144 : kp + 145] ** 2)))
                                p_pre = math.sqrt(float(np.mean(buf[kp - 2400 : kp - 480] ** 2)))
                                p_post = math.sqrt(float(np.mean(buf[kp + 480 : kp + 2400] ** 2)))
                                snr_i = 20.0 * math.log10((s_rms + 1e-12) / (0.5 * (p_pre + p_post) + 1e-12))
                                g_i = 20.0 * math.log10((float(abs(buf[kp])) + 1e-12) / (opk + 1e-12))
                                res_pair.append(1 if (snr_i >= 6.0 and g_i >= 3.0) else 0)
                            if res_pair is not None:
                                inj_acc[dl_i][0] += 1
                                inj_acc[dl_i][1] += res_pair[0]
                                inj_acc[dl_i][2] += res_pair[1]

    j_ql = sum(j_ql_by_cl.values())
    j_lq = sum(j_lq_by_cl.values())
    c_ql = sum(c_ql_by_cl.values())
    c_lq = sum(c_lq_by_cl.values())
    act_j = sorted(set(j_ql_by_cl) | set(j_lq_by_cl))

    print("=== INDEPENDENT CHECK (stdlib wave + brute-force) ===")
    print(f"funnel: raw={tot_raw} invalid={tot_invalid} exact_dups={tot_dups} dedup={tot_dedup} valid={tot_valid}")
    print(f"near:   raw={near_raw} echo={near_echo} nolvl={near_nolvl} valid={near_valid} | >=6dB Q->L={near_ql} L->Q={near_lq}")
    print(f"join:   raw={join_raw} echo={join_echo} nolvl={join_nolvl} valid={join_valid} | >=6dB Q->L={j_ql} L->Q={j_lq} clusters={len(act_j)}")
    print(f"ctrl:   raw={ctrl_raw} echo={ctrl_echo} nolvl={ctrl_nolvl} valid={ctrl_valid} | >=6dB Q->L={c_ql} L->Q={c_lq}")
    if j_ql + j_lq:
        p_j = j_ql / (j_ql + j_lq)
        p_c = c_ql / (c_ql + c_lq) if (c_ql + c_lq) else float("nan")
        print(f"p_QL={p_j:.6f} OR_QL={(j_ql / j_lq if j_lq else float('inf')):.4f} p_ctrl={p_c:.6f} delta_p={p_j - p_c:+.6f}")
    print(f"overlap split: ovl Q->L={ovl_ql} L->Q={ovl_lq} | nonovl Q->L={nonovl_ql} L->Q={nonovl_lq}")
    print(f"sensitivities: click1={c1_ql}/{c1_lq} peak={pk_ql}/{pk_lq} strict30ms={strict_ql}/{strict_lq}")
    for k in ("<3", "3-6", "6-12", ">=12"):
        print(f"tier {k:>4s}: join={tiers_j[k][0]}/{tiers_j[k][1]} ctrl={tiers_c[k][0]}/{tiers_c[k][1]}")
    for dl_i in (6.0, 12.0, 18.0):
        n_i, b_i, a_i = inj_acc[dl_i]
        print(f"inj {dl_i:4.1f}dB: n={n_i} Before={b_i} ({100*b_i/n_i if n_i else 0:.2f}%) "
              f"After={a_i} ({100*a_i/n_i if n_i else 0:.2f}%)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    run_check(ap.parse_args().root)
