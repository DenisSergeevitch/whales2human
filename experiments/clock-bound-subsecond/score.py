#!/usr/bin/env python3
"""Primary scorer for sub-second empirical audit of #4493 1-second clock bounds
and #4488 cross-caller purity on S08 (Hawaii) and S19A (Dominica).

Pure Python standard library (zero external dependencies).
Verifies every pinned SHA-256 before scoring and writes derived aggregates only.

Usage:
    python3 -I experiments/clock-bound-subsecond/score.py --s19a /path/to/retag.csv
    python3 -I experiments/clock-bound-subsecond/score.py --offline
"""
import argparse
import csv
import hashlib
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

PINS = {
    "experiments/hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "experiments/hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "experiments/hawaii-codas-noaa-times.csv": "5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7",
    "experiments/who-calls-next/known-voices.csv": "c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
SHA_RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

# Exact constants from experiments/who-calls-next/voice.py
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
LETTER_MAP = {ch: idx for idx, ch in enumerate(LETTERS)}

PHASES = [k / 100.0 for k in range(100)]
DEV_ENCOUNTERS = {"2017-07-16", "2017-07-19", "2017-07-31", "2017-09-18", "2017-10-28"}
BAD_FLAGS = {"endfire", "double", "echo"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_pin(path, expected, label):
    got = sha256_file(path)
    if got != expected:
        raise RuntimeError(f"SHA-256 mismatch for {label}: got {got}, expected {expected}")


def voice_unit_vec(s):
    vals = [LETTER_MAP[c] * 0.05 for c in s]
    mean = sum(vals) / len(vals)
    centered = [v - mean for v in vals]
    norm = math.sqrt(sum(v * v for v in centered) + 1e-9)
    return [v / norm for v in centered]


def voice_alike(v1, v2):
    o1, e1 = v1
    o2, e2 = v2
    d1 = sum(a * b for a, b in zip(o1, e2))
    d2 = sum(a * b for a, b in zip(e1, o2))
    return 0.5 * (d1 + d2)


def quantile(vals, q):
    if not vals:
        return float("nan")
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(len(s) - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def pearson_r(xs, ys):
    n = len(xs)
    if n < 3:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    if dx <= 0.0 or dy <= 0.0:
        return float("nan")
    return num / math.sqrt(dx * dy)


def load_s08():
    for rel, sha in PINS.items():
        verify_pin(os.path.join(REPO_ROOT, rel), sha, rel)

    enc_map = {}
    with open(os.path.join(REPO_ROOT, "experiments/hawaii-codas-encounters.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            enc_map[r["encounter"]] = r["field_encounter"]

    noaa_by_enc = defaultdict(list)
    with open(os.path.join(REPO_ROOT, "experiments/hawaii-codas-noaa-times.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            noaa_by_enc[r["encounter"]].append(
                (
                    datetime.fromisoformat(r["start_utc"]),
                    datetime.fromisoformat(r["end_utc"]),
                    r["species"],
                )
            )

    voices = {}
    with open(os.path.join(REPO_ROOT, "experiments/who-calls-next/known-voices.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = (r["encounter"], f"{float(r['start']):.4f}")
            voices[key] = (voice_unit_vec(r["odd"]), voice_unit_vec(r["even"]))

    rows = []
    voice_matched = 0
    with open(os.path.join(REPO_ROOT, "experiments/hawaii-codas.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            enc = r["encounter"]
            start = float(r["start"])
            end = float(r["end"])
            dur = end - start
            flags = set(r["flags"].split())
            key = (enc, f"{start:.4f}")
            v = voices.get(key)
            if v is not None:
                voice_matched += 1

            # NOAA other-species check for development encounters
            sw_only = False
            if enc in DEV_ENCOUNTERS:
                t = datetime.fromisoformat(enc) + timedelta(seconds=start)
                sp_now = {sp for s0, s1, sp in noaa_by_enc[enc] if s0 <= t <= s1}
                sw_only = (sp_now == {"Sperm whale"})

            rows.append(
                {
                    "enc": enc,
                    "fe": enc_map[enc],
                    "start": start,
                    "end": end,
                    "dur": dur,
                    "clicks": int(r["clicks"]),
                    "delay_ms": float(r["delay_ms"]),
                    "sharp_db": float(r["sharp_db"]),
                    "likely": float(r["likely"]),
                    "flags": flags,
                    "sw_only": sw_only,
                    "voice": v,
                }
            )
    if voice_matched != len(voices):
        raise RuntimeError(f"Voice join mismatch: {voice_matched} != {len(voices)}")
    return rows


def load_coda_pairs_second_s19a():
    second = set()
    with open(os.path.join(REPO_ROOT, "tools/coda-pairs.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["table"] != "S19A":
                continue
            # Match tools/coda_pairs.py: keep first unless click_twice marks first only
            l1, l2 = int(r["line"]), int(r["other_line"])
            ct = r.get("click_twice", "").strip()
            if ct == str(l1):
                second.add(l1)
            elif ct == str(l2):
                second.add(l2)
            else:
                second.add(max(l1, l2))
    # Defer to exact tools/coda_pairs.py if importable
    try:
        sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
        import coda_pairs  # noqa: E402
        return set(coda_pairs.second("S19A"))
    except Exception:
        return second


def load_s19a(retag_path):
    verify_pin(retag_path, SHA_RETAG, "S19A retag.csv")
    dup_lines = load_coda_pairs_second_s19a()
    raw_rows = []
    ici_diffs = []
    dropped = 0
    with open(retag_path, encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        for line_no, r in enumerate(rdr, start=2):
            rec = (r.get("REC") or "").strip()
            t_s = (r.get("TsTo") or "").strip()
            d_s = (r.get("Duration") or "").strip()
            wh = (r.get("Whale") or "").strip()
            if not rec or not t_s or not d_s or not wh:
                dropped += 1
                continue
            try:
                start = float(t_s)
                dur = float(d_s)
            except ValueError:
                dropped += 1
                continue
            if dur <= 0.0:
                dropped += 1
                continue
            # Diagnostic check: sum of valid ICI1..ICI40 vs Duration
            ici_sum = 0.0
            n_ici = 0
            for k in range(1, 41):
                val = (r.get(f"ICI{k}") or "").strip()
                if not val or val in ("0", "0.0", "NaN", "nan"):
                    continue
                try:
                    fv = float(val)
                except ValueError:
                    continue
                if 0.0 < fv < 10.0:
                    ici_sum += fv
                    n_ici += 1
            if n_ici > 0:
                ici_diffs.append(abs(dur - ici_sum))
            raw_rows.append(
                {
                    "line": line_no,
                    "is_dup": line_no in dup_lines,
                    "rec": rec,
                    "start": start,
                    "end": start + dur,
                    "dur": dur,
                    "whale": wh,
                    "nclicks": int(float(r["nClicks"])) if r.get("nClicks") else 0,
                }
            )
    dedup_rows = [x for x in raw_rows if not x["is_dup"]]
    diag = {
        "total_kept": len(raw_rows),
        "dedup_kept": len(dedup_rows),
        "dup_dropped": len(raw_rows) - len(dedup_rows),
        "invalid_dropped": dropped,
        "ici_diff_med": quantile(ici_diffs, 0.5),
        "ici_diff_max": max(ici_diffs) if ici_diffs else float("nan"),
    }
    return raw_rows, dedup_rows, diag


def analyze_s08_tier(rows, tier_name, exclude_fe=None, cross_min=1.0):
    """Run exact phi=0.00 and 100-phase clock-degradation audit on one S08 tier."""
    sub = [r for r in rows if (exclude_fe is None or r["fe"] != exclude_fe)]
    by_enc = defaultdict(list)
    for r in sub:
        by_enc[r["enc"]].append(r)
    for enc in by_enc:
        by_enc[enc].sort(key=lambda x: (x["start"], x["end"]))

    # Accumulators indexed by mode ("phi0", "phase100") and bin key
    # Bins: dt0_all, dt0_forced, dt0_nonforced, dt1_all, dt1_forced, dt1_nonforced, dt2, dt3_10
    BIN_KEYS = ["dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"]

    def make_acc():
        return {
            k: {
                "n": 0,
                "ov": 0,
                "same": 0,
                "ambig": 0,
                "cross": 0,
                "fe_same": Counter(),
                "fe_cross": Counter(),
                "fe_ov": Counter(),
                "fe_n": Counter(),
            }
            for k in BIN_KEYS
        }

    acc_phi0 = make_acc()
    acc_p100 = make_acc()
    step_stats = {"phi0": {"tot": 0, "forced": 0, "all_ov": 0, "forced_all_ov": 0},
                  "phase100": {"tot": 0, "forced": 0, "all_ov": 0, "forced_all_ov": 0}}

    # Exact continuous pairs for voice & pause quantiles & S4
    voice_bins = defaultdict(list)
    voice_bins_phi0 = defaultdict(list)
    gaps_same = []
    gaps_cross = []
    cont_leak = {
        "gap_lt_0": [0, 0],  # [same, cross]
    }

    # For S4 caveated coarse duration / same_nclicks check (cross_dir >= cross_min)
    enc_durs = {enc: [x["dur"] for x in arr] for enc, arr in by_enc.items()}
    enc_dur_mean = {enc: (sum(v) / len(v)) for enc, v in enc_durs.items()}
    s4_bins = {"[0,1)": ([], [], 0, 0), "[1,2)": ([], [], 0, 0), "[10,300)": ([], [], 0, 0)}

    for enc, arr in by_enc.items():
        fe = arr[0]["fe"]
        n = len(arr)
        # Pre-collect consecutive-second step dicts for phi=0 and 100 phases
        # Use sparse defaultdict only for pairs with dt < 11 s (fast!)
        steps_p = [defaultdict(lambda: [True, True]) for _ in range(len(PHASES))]
        dm = enc_dur_mean[enc]

        for i in range(n):
            ri = arr[i]
            ti, ei, di = ri["start"], ri["end"], ri["dur"]
            for j in range(i + 1, n):
                rj = arr[j]
                tj, ej, dj = rj["start"], rj["end"], rj["dur"]
                dt = tj - ti
                if dt >= 300.0:
                    break

                dd = abs(rj["delay_ms"] - ri["delay_ms"])
                if dd <= 0.40:
                    cls = "same"
                elif dd >= cross_min:
                    cls = "cross"
                else:
                    cls = "ambig"

                is_ov = tj < ei
                gap = tj - ei
                f0 = min(di, dj) >= 1.0
                f1 = di >= 2.0

                # Continuous S4 on cross_dir (caveated!)
                if cls == "cross":
                    sk = "[0,1)" if dt < 1.0 else ("[1,2)" if dt < 2.0 else ("[10,300)" if dt >= 10.0 else None))
                    if sk is not None:
                        xs, ys, snc, tot = s4_bins[sk]
                        xs.append(di - dm)
                        ys.append(dj - dm)
                        if ri["clicks"] == rj["clicks"]:
                            snc += 1
                        tot += 1
                        s4_bins[sk] = (xs, ys, snc, tot)

                if dt >= 10.0 and ri["voice"] is not None and rj["voice"] is not None and cls in ("same", "cross"):
                    voice_bins[("dt10_300", cls)].append(voice_alike(ri["voice"], rj["voice"]))
                    voice_bins_phi0[("dt10_300", cls)].append(voice_alike(ri["voice"], rj["voice"]))
                if dt >= 11.0:
                    continue

                if dt < 10.0:
                    if cls == "same":
                        gaps_same.append(gap)
                    elif cls == "cross":
                        gaps_cross.append(gap)

                    if is_ov and cls in ("same", "cross"):
                        cont_leak["gap_lt_0"][0 if cls == "same" else 1] += 1

                # Voice at continuous dt < 2 s (record for dt_1s bins below)
                has_v = (ri["voice"] is not None and rj["voice"] is not None and cls in ("same", "cross"))
                al = voice_alike(ri["voice"], rj["voice"]) if has_v else None

                # Exact loop over 100 phases for dt < 10 s (super fast: only ~few thousand pairs!)
                for pk, phi in enumerate(PHASES):
                    si = math.floor(ti + phi)
                    sj = math.floor(tj + phi)
                    ds = sj - si
                    if ds > 10:
                        continue
                    keys = []
                    if ds == 0:
                        keys.append("dt0_all")
                        keys.append("dt0_forced" if f0 else "dt0_nonforced")
                        if has_v and pk == 0:
                            voice_bins_phi0[("dt0", cls)].append(al)
                        if has_v:
                            voice_bins[("dt0", cls)].append(al)
                    elif ds == 1:
                        keys.append("dt1_all")
                        keys.append("dt1_forced" if f1 else "dt1_nonforced")
                        st = steps_p[pk][si]
                        if not f1:
                            st[0] = False
                        if not is_ov:
                            st[1] = False
                        if has_v and pk == 0:
                            voice_bins_phi0[("dt1", cls)].append(al)
                        if has_v:
                            voice_bins[("dt1", cls)].append(al)
                    elif ds == 2:
                        keys.append("dt2")
                    elif 3 <= ds <= 10:
                        keys.append("dt3_10")

                    for k in keys:
                        d = acc_p100[k]
                        d["n"] += 1
                        d["fe_n"][fe] += 1
                        if is_ov:
                            d["ov"] += 1
                            d["fe_ov"][fe] += 1
                        d[cls] += 1
                        if cls == "same":
                            d["fe_same"][fe] += 1
                        elif cls == "cross":
                            d["fe_cross"][fe] += 1

                        if pk == 0:
                            d0 = acc_phi0[k]
                            d0["n"] += 1
                            d0["fe_n"][fe] += 1
                            if is_ov:
                                d0["ov"] += 1
                                d0["fe_ov"][fe] += 1
                            d0[cls] += 1
                            if cls == "same":
                                d0["fe_same"][fe] += 1
                            elif cls == "cross":
                                d0["fe_cross"][fe] += 1

        for pk in range(len(PHASES)):
            for all_f, all_o in steps_p[pk].values():
                step_stats["phase100"]["tot"] += 1
                if all_f:
                    step_stats["phase100"]["forced"] += 1
                if all_o:
                    step_stats["phase100"]["all_ov"] += 1
                if all_f and all_o:
                    step_stats["phase100"]["forced_all_ov"] += 1
                if pk == 0:
                    step_stats["phi0"]["tot"] += 1
                    if all_f:
                        step_stats["phi0"]["forced"] += 1
                    if all_o:
                        step_stats["phi0"]["all_ov"] += 1
                    if all_f and all_o:
                        step_stats["phi0"]["forced_all_ov"] += 1

    # Summarize rows for CSV
    out_rows = []
    for mode, acc in [("phi0", acc_phi0), ("phase100", acc_p100)]:
        div = 1.0 if mode == "phi0" else float(len(PHASES))
        for k in BIN_KEYS:
            d = acc[k]
            res = d["same"] + d["cross"]
            ov_rate = d["ov"] / d["n"] if d["n"] > 0 else float("nan")
            cross_p = d["cross"] / res if res > 0 else float("nan")
            same_p = d["same"] / res if res > 0 else float("nan")
            # Equal-field_encounter mean
            fe_list = sorted(set(d["fe_same"].keys()) | set(d["fe_cross"].keys()))
            eq_cross = (
                sum(d["fe_cross"][fe] / (d["fe_same"][fe] + d["fe_cross"][fe]) for fe in fe_list) / len(fe_list)
                if fe_list
                else float("nan")
            )
            fe_n_list = sorted(d["fe_n"].keys())
            eq_ov = (
                sum(d["fe_ov"][fe] / d["fe_n"][fe] for fe in fe_n_list) / len(fe_n_list)
                if fe_n_list
                else float("nan")
            )
            out_rows.append(
                {
                    "tier": tier_name,
                    "mode": mode,
                    "bin": k,
                    "n_pairs": round(d["n"] / div, 2),
                    "n_overlap": round(d["ov"] / div, 2),
                    "overlap_rate": round(ov_rate, 6) if not math.isnan(ov_rate) else "",
                    "n_same": round(d["same"] / div, 2),
                    "n_ambig": round(d["ambig"] / div, 2),
                    "n_cross": round(d["cross"] / div, 2),
                    "n_resolved": round(res / div, 2),
                    "cross_purity": round(cross_p, 6) if not math.isnan(cross_p) else "",
                    "same_leak": round(same_p, 6) if not math.isnan(same_p) else "",
                    "n_fe_resolved": len(fe_list),
                    "eq_fe_cross_purity": round(eq_cross, 6) if not math.isnan(eq_cross) else "",
                    "eq_fe_overlap_rate": round(eq_ov, 6) if not math.isnan(eq_ov) else "",
                }
            )

    voice_summary = {}
    for b in ["dt0", "dt1", "dt10_300"]:
        for cls in ["same", "cross"]:
            vs = voice_bins[(b, cls)]
            vs0 = voice_bins_phi0[(b, cls)]
            voice_summary[(b, cls)] = {
                "p100_n": len(vs),
                "p100_med": quantile(vs, 0.5),
                "phi0_n": len(vs0),
                "phi0_med": quantile(vs0, 0.5),
            }

    s4_summary = {}
    for sk, (xs, ys, snc, tot) in s4_bins.items():
        s4_summary[sk] = {
            "n": tot,
            "dur_r": pearson_r(xs, ys),
            "same_nc": (snc / tot) if tot > 0 else float("nan"),
        }

    return {
        "rows": out_rows,
        "acc_phi0": acc_phi0,
        "acc_p100": acc_p100,
        "step_stats": step_stats,
        "gaps_same": gaps_same,
        "gaps_cross": gaps_cross,
        "cont_leak": cont_leak,
        "voice": voice_summary,
        "s4": s4_summary,
        "n_input_rows": len(sub),
        "n_fe": len({r["fe"] for r in sub}),
    }


def analyze_s19a(rows, label):
    by_rec = defaultdict(list)
    for r in rows:
        by_rec[r["rec"]].append(r)
    for rec in by_rec:
        by_rec[rec].sort(key=lambda x: (x["start"], x["end"]))

    BIN_KEYS = ["dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"]

    def make_acc():
        return {k: {"n": 0, "ov": 0, "same": 0, "cross": 0, "rec_same": Counter(), "rec_cross": Counter()} for k in BIN_KEYS}

    acc_phi0 = make_acc()
    acc_p100 = make_acc()
    step_stats = {"phi0": {"tot": 0, "forced": 0, "all_ov": 0, "forced_all_ov": 0},
                  "phase100": {"tot": 0, "forced": 0, "all_ov": 0, "forced_all_ov": 0}}
    gaps_same = []
    gaps_cross = []
    cont_leak = {"gap_lt_0": [0, 0]}

    for rec, arr in by_rec.items():
        n = len(arr)
        steps_p = [defaultdict(lambda: [True, True]) for _ in range(len(PHASES))]
        for i in range(n):
            ri = arr[i]
            ti, ei, di = ri["start"], ri["end"], ri["dur"]
            for j in range(i + 1, n):
                rj = arr[j]
                tj, ej, dj = rj["start"], rj["end"], rj["dur"]
                dt = tj - ti
                if dt >= 11.0:
                    break
                cls = "same" if ri["whale"] == rj["whale"] else "cross"
                is_ov = tj < ei
                gap = tj - ei
                f0 = min(di, dj) >= 1.0
                f1 = di >= 2.0
                if dt < 10.0:
                    (gaps_same if cls == "same" else gaps_cross).append(gap)
                    if is_ov:
                        cont_leak["gap_lt_0"][0 if cls == "same" else 1] += 1

                for pk, phi in enumerate(PHASES):
                    si = math.floor(ti + phi)
                    sj = math.floor(tj + phi)
                    ds = sj - si
                    if ds > 10:
                        continue
                    keys = []
                    if ds == 0:
                        keys = ["dt0_all", "dt0_forced" if f0 else "dt0_nonforced"]
                    elif ds == 1:
                        keys = ["dt1_all", "dt1_forced" if f1 else "dt1_nonforced"]
                        st = steps_p[pk][si]
                        if not f1:
                            st[0] = False
                        if not is_ov:
                            st[1] = False
                    elif ds == 2:
                        keys = ["dt2"]
                    elif 3 <= ds <= 10:
                        keys = ["dt3_10"]

                    for k in keys:
                        d = acc_p100[k]
                        d["n"] += 1
                        if is_ov:
                            d["ov"] += 1
                        d[cls] += 1
                        (d["rec_same"] if cls == "same" else d["rec_cross"])[rec] += 1
                        if pk == 0:
                            d0 = acc_phi0[k]
                            d0["n"] += 1
                            if is_ov:
                                d0["ov"] += 1
                            d0[cls] += 1
                            (d0["rec_same"] if cls == "same" else d0["rec_cross"])[rec] += 1

        for pk in range(len(PHASES)):
            for all_f, all_o in steps_p[pk].values():
                step_stats["phase100"]["tot"] += 1
                if all_f:
                    step_stats["phase100"]["forced"] += 1
                if all_o:
                    step_stats["phase100"]["all_ov"] += 1
                if all_f and all_o:
                    step_stats["phase100"]["forced_all_ov"] += 1
                if pk == 0:
                    step_stats["phi0"]["tot"] += 1
                    if all_f:
                        step_stats["phi0"]["forced"] += 1
                    if all_o:
                        step_stats["phi0"]["all_ov"] += 1
                    if all_f and all_o:
                        step_stats["phi0"]["forced_all_ov"] += 1

    out_rows = []
    for mode, acc in [("phi0", acc_phi0), ("phase100", acc_p100)]:
        div = 1.0 if mode == "phi0" else float(len(PHASES))
        for k in BIN_KEYS:
            d = acc[k]
            res = d["same"] + d["cross"]
            ov_rate = d["ov"] / d["n"] if d["n"] > 0 else float("nan")
            cross_p = d["cross"] / res if res > 0 else float("nan")
            same_p = d["same"] / res if res > 0 else float("nan")
            rec_list = sorted(set(d["rec_same"].keys()) | set(d["rec_cross"].keys()))
            eq_cross = (
                sum(d["rec_cross"][rc] / (d["rec_same"][rc] + d["rec_cross"][rc]) for rc in rec_list) / len(rec_list)
                if rec_list
                else float("nan")
            )
            out_rows.append(
                {
                    "variant": label,
                    "mode": mode,
                    "bin": k,
                    "n_pairs": round(d["n"] / div, 2),
                    "n_overlap": round(d["ov"] / div, 2),
                    "overlap_rate": round(ov_rate, 6) if not math.isnan(ov_rate) else "",
                    "n_same": round(d["same"] / div, 2),
                    "n_cross": round(d["cross"] / div, 2),
                    "cross_purity": round(cross_p, 6) if not math.isnan(cross_p) else "",
                    "same_leak": round(same_p, 6) if not math.isnan(same_p) else "",
                    "n_recs": len(rec_list),
                    "eq_rec_cross_purity": round(eq_cross, 6) if not math.isnan(eq_cross) else "",
                }
            )
    return {
        "rows": out_rows,
        "acc_phi0": acc_phi0,
        "acc_p100": acc_p100,
        "step_stats": step_stats,
        "gaps_same": gaps_same,
        "gaps_cross": gaps_cross,
        "cont_leak": cont_leak,
        "n_input_rows": len(rows),
        "n_recs": len(by_rec),
    }


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def fmt(x, nd=4):
    return "nan" if (x is None or (isinstance(x, float) and math.isnan(x))) else f"{x:.{nd}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", default=None, help="Path to S19A retag.csv (SHA-256 verified)")
    ap.add_argument("--offline", action="store_true", help="Run S08-only checks using committed repo tables")
    args = ap.parse_args()

    s08_all = load_s08()
    tiers = [
        ("tier_a_sharp12", [r for r in s08_all if not (r["flags"] & BAD_FLAGS) and r["sharp_db"] >= 12.0], None, 1.0),
        ("tier_a_no_1706_58", [r for r in s08_all if not (r["flags"] & BAD_FLAGS) and r["sharp_db"] >= 12.0], "1706-58", 1.0),
        ("tier_a_echo_proof_3p5", [r for r in s08_all if not (r["flags"] & BAD_FLAGS) and r["sharp_db"] >= 12.0], None, 3.5),
        ("tier_a_sw_only", [r for r in s08_all if not (r["flags"] & BAD_FLAGS) and r["sharp_db"] >= 12.0 and r["sw_only"]], None, 1.0),
        ("tier_b_all_clean", [r for r in s08_all if not (r["flags"] & BAD_FLAGS)], None, 1.0),
        ("tier_b_no_1706_58", [r for r in s08_all if not (r["flags"] & BAD_FLAGS)], "1706-58", 1.0),
        ("tier_b_echo_proof_3p5", [r for r in s08_all if not (r["flags"] & BAD_FLAGS)], None, 3.5),
        ("tier_c_likely05_lookahead", [r for r in s08_all if not (r["flags"] & BAD_FLAGS) and r["likely"] >= 0.5], None, 1.0),
    ]

    s08_results = {}
    s08_csv_rows = []
    pq_rows = []
    for tname, trows, ex_fe, cmin in tiers:
        res = analyze_s08_tier(trows, tname, exclude_fe=ex_fe, cross_min=cmin)
        s08_results[tname] = res
        s08_csv_rows.extend(res["rows"])
        for grp, gvals in [("same_caller", res["gaps_same"]), ("cross_caller", res["gaps_cross"])]:
            pq_rows.append(
                {
                    "dataset": f"S08_{tname}",
                    "group": grp,
                    "n_pairs_lt10s": len(gvals),
                    "min": round(min(gvals), 4) if gvals else "",
                    "p01": round(quantile(gvals, 0.01), 4) if gvals else "",
                    "p05": round(quantile(gvals, 0.05), 4) if gvals else "",
                    "p10": round(quantile(gvals, 0.10), 4) if gvals else "",
                    "p25": round(quantile(gvals, 0.25), 4) if gvals else "",
                    "median": round(quantile(gvals, 0.50), 4) if gvals else "",
                }
            )

    s19a_results = {}
    s19a_csv_rows = []
    s19a_diag = None
    if args.s19a and not args.offline:
        raw_s19, ded_s19, s19a_diag = load_s19a(args.s19a)
        for lbl, rr in [("s19a_raw", raw_s19), ("s19a_dedup", ded_s19)]:
            res = analyze_s19a(rr, lbl)
            s19a_results[lbl] = res
            s19a_csv_rows.extend(res["rows"])
            for grp, gvals in [("same_caller", res["gaps_same"]), ("cross_caller", res["gaps_cross"])]:
                pq_rows.append(
                    {
                        "dataset": lbl,
                        "group": grp,
                        "n_pairs_lt10s": len(gvals),
                        "min": round(min(gvals), 4) if gvals else "",
                        "p01": round(quantile(gvals, 0.01), 4) if gvals else "",
                        "p05": round(quantile(gvals, 0.05), 4) if gvals else "",
                        "p10": round(quantile(gvals, 0.10), 4) if gvals else "",
                        "p25": round(quantile(gvals, 0.25), 4) if gvals else "",
                        "median": round(quantile(gvals, 0.50), 4) if gvals else "",
                    }
                )

    lines = []
    lines.append("SUB-SECOND CLOCK-BOUND AUDIT (T-clock-bound-subsecond)")
    lines.append("All 5 repo SHA-256 pins verified" + (" + S19A retag.csv SHA-256 verified" if s19a_diag else " (offline S08 only)"))
    lines.append("")

    if s19a_diag:
        lines.append(
            f"S19A load: raw_kept={s19a_diag['total_kept']}, dedup_kept={s19a_diag['dedup_kept']}, "
            f"dup_dropped={s19a_diag['dup_dropped']}, invalid_dropped={s19a_diag['invalid_dropped']}, "
            f"|Duration - sum(ICI)| med={fmt(s19a_diag['ici_diff_med'],5)}s max={fmt(s19a_diag['ici_diff_max'],5)}s"
        )
        lines.append("")

    lines.append("=== S08 HAWAII SUMMARY (100-phase avg; exact phi=0.00 in CSV) ===")
    for tname in [t[0] for t in tiers]:
        res = s08_results[tname]
        a = res["acc_p100"]
        lines.append(f"\n[{tname}] rows={res['n_input_rows']}, field_enc={res['n_fe']}")
        for k in ["dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"]:
            d = a[k]
            rr = d["same"] + d["cross"]
            ov_r = d["ov"] / d["n"] if d["n"] else float("nan")
            cp = d["cross"] / rr if rr else float("nan")
            sl = d["same"] / rr if rr else float("nan")
            fe_l = sorted(set(d["fe_same"]) | set(d["fe_cross"]))
            eq_cp = sum(d["fe_cross"][fe] / (d["fe_same"][fe] + d["fe_cross"][fe]) for fe in fe_l) / len(fe_l) if fe_l else float("nan")
            lines.append(
                f"  {k:13s}: n={d['n']/100:6.2f} ov={d['ov']/100:6.2f} ({fmt(ov_r)}) | "
                f"same={d['same']/100:6.2f} amb={d['ambig']/100:5.2f} cross={d['cross']/100:6.2f} | "
                f"cross_pur={fmt(cp)} same_leak={fmt(sl)} eq_fe={fmt(eq_cp)} ({len(fe_l)} fe)"
            )
        # Forced-overlap recall
        d0_all, d0_f = a["dt0_all"], a["dt0_forced"]
        rec0 = d0_f["ov"] / d0_all["ov"] if d0_all["ov"] else float("nan")
        prec0 = d0_f["ov"] / d0_f["n"] if d0_f["n"] else float("nan")
        d1_all, d1_f = a["dt1_all"], a["dt1_forced"]
        rec1 = d1_f["ov"] / d1_all["ov"] if d1_all["ov"] else float("nan")
        prec1 = d1_f["ov"] / d1_f["n"] if d1_f["n"] else float("nan")
        st = res["step_stats"]["phase100"]
        gl = res["cont_leak"]["gap_lt_0"]
        gl_rate = gl[0] / (gl[0] + gl[1]) if (gl[0] + gl[1]) else float("nan")
        lines.append(
            f"  #4493 dt0: prec={fmt(prec0)} rec={fmt(rec0)} | dt1 pair: prec={fmt(prec1)} rec={fmt(rec1)} | "
            f"dt1 step: forced={st['forced']/100:.2f}/{st['tot']/100:.2f} (all_ov={st['forced_all_ov']/100:.2f}) | "
            f"cont gap<0 same_leak={fmt(gl_rate)} ({gl[0]}/{gl[0]+gl[1]})"
        )
        # Voice medians
        v = res["voice"]
        lines.append(
            "  voices(p100 med [n]): "
            + " | ".join(
                f"{b} same={fmt(v[(b,'same')]['p100_med'],3)}[{v[(b,'same')]['p100_n']}] "
                f"cross={fmt(v[(b,'cross')]['p100_med'],3)}[{v[(b,'cross')]['p100_n']}]"
                for b in ["dt0", "dt1", "dt10_300"]
            )
        )
        # Caveated S4
        if tname in ("tier_a_sharp12", "tier_a_echo_proof_3p5", "tier_b_all_clean", "tier_b_echo_proof_3p5"):
            s4 = res["s4"]
            lines.append(
                "  S4(CAVEAT coarse cross_dir): "
                + " | ".join(
                    f"{sk} n={s4[sk]['n']} dur_r={fmt(s4[sk]['dur_r'],3)} same_nc={fmt(s4[sk]['same_nc'],3)}"
                    for sk in ["[0,1)", "[1,2)", "[10,300)"]
                )
            )

    if s19a_results:
        lines.append("\n=== S19A DOMINICA SUMMARY (100-phase avg; exact phi=0.00 in CSV) ===")
        for lbl in ["s19a_raw", "s19a_dedup"]:
            res = s19a_results[lbl]
            a = res["acc_p100"]
            lines.append(f"\n[{lbl}] rows={res['n_input_rows']}, recs={res['n_recs']}")
            for k in ["dt0_all", "dt0_forced", "dt0_nonforced", "dt1_all", "dt1_forced", "dt1_nonforced", "dt2", "dt3_10"]:
                d = a[k]
                rr = d["same"] + d["cross"]
                ov_r = d["ov"] / d["n"] if d["n"] else float("nan")
                cp = d["cross"] / rr if rr else float("nan")
                sl = d["same"] / rr if rr else float("nan")
                lines.append(
                    f"  {k:13s}: n={d['n']/100:6.2f} ov={d['ov']/100:6.2f} ({fmt(ov_r)}) | "
                    f"same={d['same']/100:6.2f} cross={d['cross']/100:6.2f} | cross_pur={fmt(cp)} same_leak={fmt(sl)}"
                )
            d0_all, d0_f = a["dt0_all"], a["dt0_forced"]
            rec0 = d0_f["ov"] / d0_all["ov"] if d0_all["ov"] else float("nan")
            prec0 = d0_f["ov"] / d0_f["n"] if d0_f["n"] else float("nan")
            d1_all, d1_f = a["dt1_all"], a["dt1_forced"]
            rec1 = d1_f["ov"] / d1_all["ov"] if d1_all["ov"] else float("nan")
            prec1 = d1_f["ov"] / d1_f["n"] if d1_f["n"] else float("nan")
            st = res["step_stats"]["phase100"]
            gl = res["cont_leak"]["gap_lt_0"]
            gl_rate = gl[0] / (gl[0] + gl[1]) if (gl[0] + gl[1]) else float("nan")
            lines.append(
                f"  #4493 dt0: prec={fmt(prec0)} rec={fmt(rec0)} | dt1 pair: prec={fmt(prec1)} rec={fmt(rec1)} | "
                f"dt1 step: forced={st['forced']/100:.2f}/{st['tot']/100:.2f} (all_ov={st['forced_all_ov']/100:.2f}) | "
                f"cont gap<0 same_leak={fmt(gl_rate)} ({gl[0]}/{gl[0]+gl[1]})"
            )

    # Pre-registered gate verdicts
    lines.append("\n=== PRE-REGISTERED GATE VERDICTS (plan.md) ===")
    ta = s08_results["tier_a_sharp12"]["acc_p100"]
    ta_prec0 = ta["dt0_forced"]["ov"] / ta["dt0_forced"]["n"] if ta["dt0_forced"]["n"] else float("nan")
    ta_prec1 = ta["dt1_forced"]["ov"] / ta["dt1_forced"]["n"] if ta["dt1_forced"]["n"] else 1.0
    ta_ov0 = ta["dt0_all"]["ov"] / ta["dt0_all"]["n"]
    ta_rec0 = ta["dt0_forced"]["ov"] / ta["dt0_all"]["ov"]
    ta_ov1 = ta["dt1_all"]["ov"] / ta["dt1_all"]["n"]
    p_dt0 = ta["dt0_all"]["cross"] / (ta["dt0_all"]["same"] + ta["dt0_all"]["cross"])
    p_dt1 = ta["dt1_all"]["cross"] / (ta["dt1_all"]["same"] + ta["dt1_all"]["cross"])
    p_dt2 = ta["dt2"]["cross"] / (ta["dt2"]["same"] + ta["dt2"]["cross"])
    p_dt3 = ta["dt3_10"]["cross"] / (ta["dt3_10"]["same"] + ta["dt3_10"]["cross"])
    p_f0 = ta["dt0_forced"]["cross"] / (ta["dt0_forced"]["same"] + ta["dt0_forced"]["cross"])
    leak_nf0 = ta["dt0_nonforced"]["same"] / (ta["dt0_nonforced"]["same"] + ta["dt0_nonforced"]["cross"])
    leak_dt1 = ta["dt1_all"]["same"] / (ta["dt1_all"]["same"] + ta["dt1_all"]["cross"])

    h1_1_s08 = (abs(ta_prec0 - 1.0) < 1e-12) and (abs(ta_prec1 - 1.0) < 1e-12)
    h1_2_s08 = (ta_ov0 >= 0.70) and (ta_rec0 < 0.50)
    h1_3_s08 = ta_ov1 < 0.25
    h2_1 = (p_dt0 > p_dt1 > p_dt2 > p_dt3)
    h2_2 = (p_f0 >= 0.95)
    h2_3 = (leak_nf0 <= 0.10) and (leak_dt1 <= 0.20)

    lines.append(f"H1.1 (S08 Tier A forced precision == 1.000): {'PASS' if h1_1_s08 else 'FAIL'} (dt0={fmt(ta_prec0)}, dt1={fmt(ta_prec1)})")
    lines.append(f"H1.2 (S08 Tier A dt0 ov>=0.70 & rec<0.50): {'PASS' if h1_2_s08 else 'FAIL'} (ov={fmt(ta_ov0)}, rec={fmt(ta_rec0)})")
    lines.append(f"H1.3 (S08 Tier A dt1 ov<0.25): {'PASS' if h1_3_s08 else 'FAIL'} (ov={fmt(ta_ov1)})")
    if s19a_results:
        s19 = s19a_results["s19a_dedup"]["acc_p100"]
        s19_prec0 = s19["dt0_forced"]["ov"] / s19["dt0_forced"]["n"] if s19["dt0_forced"]["n"] else float("nan")
        s19_prec1 = s19["dt1_forced"]["ov"] / s19["dt1_forced"]["n"] if s19["dt1_forced"]["n"] else 1.0
        s19_ov0 = s19["dt0_all"]["ov"] / s19["dt0_all"]["n"]
        s19_rec0 = s19["dt0_forced"]["ov"] / s19["dt0_all"]["ov"]
        s19_ov1 = s19["dt1_all"]["ov"] / s19["dt1_all"]["n"]
        lines.append(f"H1.1 (S19A dedup forced precision == 1.000): {'PASS' if (abs(s19_prec0-1.0)<1e-12 and abs(s19_prec1-1.0)<1e-12) else 'FAIL'} (dt0={fmt(s19_prec0)}, dt1={fmt(s19_prec1)})")
        lines.append(f"H1.2 (S19A dedup dt0 ov>=0.70 & rec<0.50): {'PASS' if (s19_ov0>=0.70 and s19_rec0<0.50) else 'FAIL'} (ov={fmt(s19_ov0)}, rec={fmt(s19_rec0)})")
        lines.append(f"H1.3 (S19A dedup dt1 ov<0.25): {'PASS' if s19_ov1<0.25 else 'FAIL'} (ov={fmt(s19_ov1)})")
    lines.append(f"H2.1 (S08 Tier A monotonic purity dt0>dt1>dt2>dt3_10): {'PASS' if h2_1 else 'FAIL'} ({fmt(p_dt0)} > {fmt(p_dt1)} > {fmt(p_dt2)} > {fmt(p_dt3)})")
    lines.append(f"H2.2 (S08 Tier A forced dt0 purity>=0.95): {'PASS' if h2_2 else 'FAIL'} ({fmt(p_f0)})")
    lines.append(f"H2.3 (#4488 transfer: nf0 leak<=0.10 & dt1 leak<=0.20): {'PASS' if h2_3 else 'FAIL'} (nf0_leak={fmt(leak_nf0)}, dt1_leak={fmt(leak_dt1)})")

    lines.append("\n=== PAUSE QUANTILES (gap = start_j - end_i, dt < 10 s) ===")
    for r in pq_rows:
        lines.append(
            f"  {r['dataset']:30s} {r['group']:12s} n={r['n_pairs_lt10s']:5d} "
            f"min={r['min']} p01={r['p01']} p05={r['p05']} p10={r['p10']} p25={r['p25']} med={r['median']}"
        )

    report = "\n".join(lines) + "\n"
    print(report)

    if not args.offline:
        write_csv(os.path.join(OUT_DIR, "s08_clock_audit.csv"), s08_csv_rows)
        if s19a_csv_rows:
            write_csv(os.path.join(OUT_DIR, "s19a_clock_audit.csv"), s19a_csv_rows)
        write_csv(os.path.join(OUT_DIR, "pause_quantiles.csv"), pq_rows)
        with open(os.path.join(OUT_DIR, "results.txt"), "w", encoding="utf-8") as f:
            f.write(report)


if __name__ == "__main__":
    main()
