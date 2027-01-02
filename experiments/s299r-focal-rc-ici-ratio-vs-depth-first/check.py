#!/usr/bin/env python3
"""Independent pure-stdlib verification for s299r-focal-rc-ici-ratio-vs-depth-first (S299R)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
LABEL_KIND = "RC"
DUR_MIN = 10.0

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pfloat(s):
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None

def avg_ranks_py(vals):
    n = len(vals)
    idx = sorted(range(n), key=lambda k: vals[k])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for t in range(i, j + 1):
            ranks[idx[t]] = r
        i = j + 1
    return ranks

def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx * dy > 1e-12 else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "s299r_supplement.csv"
    assert sha256_file(p) == EXPECTED_SHA
    seen = set()
    raw = []
    first_sonar = {}
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pfloat(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            exp = (r.get("ExposureType") or "").strip().upper()
            if exp in ("CAS", "HPS", "MPS"):
                if ind not in first_sonar or sft < first_sonar[ind]:
                    first_sonar[ind] = sft
            raw.append((ind, sft, exp, r))
    rows = []
    for ind, sft, exp, r in raw:
        if exp != "BP" or (ind in first_sonar and sft >= first_sonar[ind]):
            continue
        if (r.get("label") or "").strip().upper() != LABEL_KIND:
            continue
        rows.append({
            "date": ind[:-1], "focal": (r.get("Focal") or "").strip().upper() == "TRUE",
            "dur": pfloat(r.get("duration")), "pausedur": pfloat(r.get("pausedur")),
            "depth_first": pfloat(r.get("depth_first")), "pitch_first": pfloat(r.get("pitch_first")),
            "pitch_mean": pfloat(r.get("pitch_mean")), "vspeed": pfloat(r.get("vspeed_mean")),
            "odba": pfloat(r.get("odba_rms")), "clickn": pfloat(r.get("ClickN")),
            "ici_first": pfloat(r.get("ICI_first")), "ici_med": pfloat(r.get("ICI_med")),
            "rms1": pfloat(r.get("rms1_25")), "rms2": pfloat(r.get("rms2_25")),
        })
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        by_d = defaultdict(list)
        for r in rows:
            if spec != "G1" and not r["focal"]:
                continue
            if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 300.0):
                continue
            if spec == "G3" and (r["depth_first"] is None or r["depth_first"] >= 300.0):
                continue
            if spec == "G4" and (r["dur"] is None or r["dur"] < DUR_MIN):
                continue
            x = r['depth_first']
            y = math.log(r['ici_first'] / r['ici_med']) if (r['ici_first'] is not None and r['ici_med'] is not None and r['ici_first'] > 0 and r['ici_med'] > 0) else None
            if x is None or y is None or not (x > 0) or not (True):
                continue
            by_d[r["date"]].append((x, y))
        dvals = {}
        n_items = 0
        for d, arr in by_d.items():
            if len(arr) < 6:
                continue
            rho = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if rho is not None:
                dvals[d] = rho
                n_items += len(arr)
        rs = ref["specs"][spec]
        assert len(dvals) == rs["units"] and n_items == rs["items"], f"Mismatch in {spec}"
        if dvals:
            mu = sum(dvals.values()) / len(dvals)
            max_diff = max(max_diff, abs(mu - rs["mean_stat"]))
    assert max_diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
