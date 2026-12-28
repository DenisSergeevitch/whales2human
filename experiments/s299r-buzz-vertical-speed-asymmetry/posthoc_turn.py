#!/usr/bin/env python3
"""Post-hoc |vspeed| leveling check (@DenisSergeevitch) and 3-train turn / matched RC->RC control (@sergey-nechaev) for T-3529."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def day_id(ind: str) -> str:
    return ind[:-1] if ind and ind[-1].isalpha() else ind


def exact_day_summary(by_w: dict[str, list[float]], min_n: int = 5) -> dict:
    by_d: dict[str, list[float]] = defaultdict(list)
    n_pairs = 0
    n_whales = 0
    for ind, vals in by_w.items():
        if len(vals) >= min_n:
            by_d[day_id(ind)].append(float(np.mean(vals)))
            n_pairs += len(vals)
            n_whales += 1
    days = sorted(by_d.keys())
    arr = [float(np.mean(by_d[d])) for d in days]
    n = len(arr)
    obs = sum(arr) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
    return {
        "days": n,
        "whales": n_whales,
        "pairs": n_pairs,
        "mean": obs,
        "p_day": ge / (1 << n),
        "pos_days": sum(1 for x in arr if x > 0.0),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    csv_path = args.data_dir / "s299r_supplement.csv"
    if sha256_file(csv_path) != SHA:
        raise ValueError("SHA256 mismatch")

    seen = set()
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pf(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind, "sfromtot": sft, "duration": pf(r.get("duration")),
                "label": (r.get("label") or "").strip(), "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "depth_first": pf(r.get("depth_first")), "depth_last": pf(r.get("depth_last")),
                "vspeed_mean": pf(r.get("vspeed_mean")), "pitch_mean": pf(r.get("pitch_mean")),
                "ClickN": pf(r.get("ClickN")),
            })
    rows.sort(key=lambda x: (x["ind"], x["sfromtot"]))

    t_sonar: dict[str, float] = {}
    for r in rows:
        if r["ExposureType"] in SONAR:
            ind = r["ind"]
            if ind not in t_sonar or r["sfromtot"] < t_sonar[ind]:
                t_sonar[ind] = r["sfromtot"]

    def is_ok(r: dict) -> bool:
        return r["ExposureType"] == "BP" and r["sfromtot"] < t_sonar.get(r["ind"], float("inf"))

    def is_rc(r: dict) -> bool:
        cn, dur = r["ClickN"], r["duration"]
        return is_ok(r) and r["label"] == "RC" and cn is not None and dur is not None and cn >= 5 and dur > 0 and (cn / dur) <= 5.0

    def is_buzz(r: dict) -> bool:
        dur = r["duration"]
        return is_ok(r) and r["label"] == "BUZZ" and dur is not None and dur > 0

    abs_dv_by_w: dict[str, list[float]] = defaultdict(list)
    already_asc_shifted_up = 0
    total_pairs = 0

    # 3-train sequences: RC -> BUZZ -> RC within 60 s
    tri_v0: dict[str, list[float]] = defaultdict(list)
    tri_v1: dict[str, list[float]] = defaultdict(list)
    tri_v2: dict[str, list[float]] = defaultdict(list)
    tri_p0: dict[str, list[float]] = defaultdict(list)
    tri_p1: dict[str, list[float]] = defaultdict(list)
    tri_p2: dict[str, list[float]] = defaultdict(list)
    tri_deep_after_minus_buzz: dict[str, list[float]] = defaultdict(list)
    sink_then_rise = 0
    rise_then_sink = 0
    tri_count = 0

    # Matched RC->RC control
    rc_buzz_list = []
    rc_rc_by_w: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)

    for i in range(len(rows) - 1):
        r0, r1 = rows[i], rows[i + 1]
        if r0["ind"] != r1["ind"] or not is_rc(r0):
            continue
        gap1 = r1["sfromtot"] - (r0["sfromtot"] + (r0["duration"] or 0.0))
        if gap1 > 60.0:
            continue
        v0, v1 = r0["vspeed_mean"], r1["vspeed_mean"]
        p0, p1 = r0["pitch_mean"], r1["pitch_mean"]
        z0 = r0["depth_last"]

        if is_rc(r1) and v0 is not None and v1 is not None and p0 is not None and p1 is not None and z0 is not None:
            rc_rc_by_w[r0["ind"]].append((v0, z0, v1 - v0, math.degrees(p1 - p0)))

        if r0["nextLabel"] == "BUZZ" and is_buzz(r1) and v0 is not None and v1 is not None:
            total_pairs += 1
            abs_dv_by_w[r0["ind"]].append(abs(v1) - abs(v0))
            if v0 < 0.0 and v1 < v0:
                already_asc_shifted_up += 1
            if p0 is not None and p1 is not None and z0 is not None:
                rc_buzz_list.append((r0["ind"], v0, z0, v1 - v0, math.degrees(p1 - p0)))
            if i + 2 < len(rows):
                r2 = rows[i + 2]
                gap2 = r2["sfromtot"] - (r1["sfromtot"] + (r1["duration"] or 0.0))
                v2, p2 = r2["vspeed_mean"], r2["pitch_mean"]
                if r2["ind"] == r0["ind"] and is_rc(r2) and gap2 <= 60.0 and v2 is not None and p0 is not None and p1 is not None and p2 is not None:
                    tri_count += 1
                    tri_v0[r0["ind"]].append(v0)
                    tri_v1[r0["ind"]].append(v1)
                    tri_v2[r0["ind"]].append(v2)
                    tri_p0[r0["ind"]].append(math.degrees(p0))
                    tri_p1[r0["ind"]].append(math.degrees(p1))
                    tri_p2[r0["ind"]].append(math.degrees(p2))
                    if r1["depth_first"] is not None and r1["depth_first"] >= 200.0:
                        tri_deep_after_minus_buzz[r0["ind"]].append(v2 - v1)
                    if v0 > 0.0 and v2 < 0.0:
                        sink_then_rise += 1
                    elif v0 < 0.0 and v2 > 0.0:
                        rise_then_sink += 1

    ctrl_dv: dict[str, list[float]] = defaultdict(list)
    ctrl_dp: dict[str, list[float]] = defaultdict(list)
    for ind, v0, z0, dv, dp in rc_buzz_list:
        matches = [m for m in rc_rc_by_w[ind] if abs(m[0] - v0) < 0.2 and abs(m[1] - z0) < 100.0]
        if matches:
            ctrl_dv[ind].append(dv - float(np.mean([m[2] for m in matches])))
            ctrl_dp[ind].append(dp - float(np.mean([m[3] for m in matches])))

    out = {
        "abs_vspeed_change": exact_day_summary(abs_dv_by_w, min_n=5),
        "already_ascending_shifted_up": already_asc_shifted_up,
        "total_pairs": total_pairs,
        "three_train": {
            "total_triples": tri_count,
            "sink_before_rise_after": sink_then_rise,
            "rise_before_sink_after": rise_then_sink,
            "vspeed_before": exact_day_summary(tri_v0, min_n=5),
            "vspeed_buzz": exact_day_summary(tri_v1, min_n=5),
            "vspeed_after": exact_day_summary(tri_v2, min_n=5),
            "pitch_deg_before": exact_day_summary(tri_p0, min_n=5),
            "pitch_deg_buzz": exact_day_summary(tri_p1, min_n=5),
            "pitch_deg_after": exact_day_summary(tri_p2, min_n=5),
            "deep_after_minus_buzz": exact_day_summary(tri_deep_after_minus_buzz, min_n=5),
        },
        "matched_rc_rc_control": {
            "dv_excess_m_s": exact_day_summary(ctrl_dv, min_n=5),
            "dp_excess_deg": exact_day_summary(ctrl_dp, min_n=5),
        },
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
