#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s299r-buzz-duration-vs-preceding-rc-dur (zero numpy/scipy)."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

SONAR = {"CAS", "HPS", "MPS"}


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_rows(csv_path: Path) -> list[dict]:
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
                "ExposureType": (r.get("ExposureType") or "").strip(), "NS": (r.get("NS") or "").strip(),
                "depth_first": pf(r.get("depth_first")), "depth_last": pf(r.get("depth_last")),
                "pitch_first": pf(r.get("pitch_first")), "pitch_mean": pf(r.get("pitch_mean")),
                "vspeed_mean": pf(r.get("vspeed_mean")), "odba_rms": pf(r.get("odba_rms")),
                "fluken": pf(r.get("fluken")), "ClickN": pf(r.get("ClickN")),
                "ICI_first": pf(r.get("ICI_first")), "ICI_med": pf(r.get("ICI_med")),
                "rms1_25": pf(r.get("rms1_25")), "rms2_25": pf(r.get("rms2_25")),
            })
    rows.sort(key=lambda x: (x["ind"], x["sfromtot"]))
    return rows


def day_id(ind: str) -> str:
    return ind[:-1] if ind and ind[-1].isalpha() else ind


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman(x: list[float], y: list[float], min_n: int = 10) -> float | None:
    if len(x) < min_n:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    denom = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom if denom > 1e-12 else None


def gauss_solve(A: list[list[float]], b: list[float]) -> list[float] | None:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            return None
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def partial_beta1(x: list[float], y: list[float], z1: list[float], z2: list[float], min_n: int = 10) -> float | None:
    n = len(x)
    if n < min_n:
        return None
    mx, my, m1, m2 = sum(x) / n, sum(y) / n, sum(z1) / n, sum(z2) / n
    cols = [[v - mx for v in x], [v - m1 for v in z1], [v - m2 for v in z2]]
    yc = [v - my for v in y]
    A = [[sum(cols[i][k] * cols[j][k] for k in range(n)) for j in range(3)] for i in range(3)]
    b = [sum(cols[i][k] * yc[k] for k in range(n)) for i in range(3)]
    sol = gauss_solve(A, b)
    return sol[0] if sol is not None else None


def day_summary(wvals: dict[str, float], n_items: int) -> tuple[int, int, int, float | None, float | None, int]:
    by_d: dict[str, list[float]] = defaultdict(list)
    for ind, v in wvals.items():
        by_d[day_id(ind)].append(v)
    days = sorted(by_d.keys())
    if not days:
        return 0, 0, 0, None, None, 0
    arr = [sum(by_d[d]) / len(by_d[d]) for d in days]
    n = len(arr)
    obs = sum(arr) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
    return n, len(wvals), n_items, obs, ge / (1 << n), sum(1 for x in arr if x > 0.0)


def cut_times(rows: list[dict]) -> tuple[dict[str, float], dict[str, float]]:
    ts, tn = {}, {}
    for r in rows:
        ind = r["ind"]
        if r["ExposureType"] in SONAR and (ind not in ts or r["sfromtot"] < ts[ind]):
            ts[ind] = r["sfromtot"]
        if (r["NS"] in ("1", "1.0", "TRUE", "True") or r["ExposureType"] == "NS") and (ind not in tn or r["sfromtot"] < tn[ind]):
            tn[ind] = r["sfromtot"]
    return ts, tn


def is_rc(r: dict) -> bool:
    cn, dur = r["ClickN"], r["duration"]
    return r["label"] == "RC" and cn is not None and dur is not None and cn >= 5.0 and dur > 0.0 and (cn / dur) <= 5.0


def is_bz(r: dict) -> bool:
    return r["label"] == "BUZZ" and r["duration"] is not None and r["duration"] > 0.0


def eval_spec(rows: list[dict], spec: str):
    ts, tn = cut_times(rows)
    by_w: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)
    for i in range(len(rows) - 1):
        r0, r1 = rows[i], rows[i + 1]
        if r0["ind"] != r1["ind"] or not is_rc(r0) or not is_bz(r1) or r0["nextLabel"] != "BUZZ":
            continue
        if r0["ExposureType"] != "BP" or r1["ExposureType"] != "BP":
            continue
        ind = r0["ind"]
        if spec != "G4":
            c = ts.get(ind, float("inf"))
            if not (r0["sfromtot"] < c and r1["sfromtot"] < c):
                continue
        if spec == "G2":
            cn = tn.get(ind, float("inf"))
            if not (r0["sfromtot"] < cn and r1["sfromtot"] < cn):
                continue
        if r1["sfromtot"] - (r0["sfromtot"] + r0["duration"]) > 60.0:
            continue
        if spec == "G1" and (r1["depth_first"] is None or r1["depth_first"] < 200.0):
            continue
        dep, odba = r1["depth_first"], r1["odba_rms"]
        if spec == "G3" and (dep is None or odba is None):
            continue
        by_w[ind].append((r0["duration"], r1["duration"], dep or 0.0, odba or 0.0))
    wvals: dict[str, float] = {}
    n_items = 0
    for ind, items in by_w.items():
        if len(items) < 10:
            continue
        if spec == "G3":
            v = partial_beta1([math.log(x[0]) for x in items], [math.log(x[1]) for x in items], [x[2] / 1000.0 for x in items], [x[3] for x in items], min_n=10)
        else:
            v = spearman([x[0] for x in items], [x[1] for x in items], min_n=10)
        if v is not None:
            wvals[ind] = v
            n_items += len(items)
    return day_summary(wvals, n_items)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_rows(args.data_dir / "s299r_supplement.csv")
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, whales, items, ms, pd, pos = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert whales == ref["whales"], (spec, whales, ref["whales"])
        assert items == ref["items"], (spec, items, ref["items"])
        assert pos == ref["pos_days"], (spec, pos, ref["pos_days"])
        if ms is None:
            assert ref["mean_stat"] is None
        else:
            d = max(abs(ms - ref["mean_stat"]), abs(pd - ref["p_day"]))
            max_diff = max(max_diff, d)
            assert d < 1e-9, (spec, ms, ref["mean_stat"], pd, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
