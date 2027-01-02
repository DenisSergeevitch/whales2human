#!/usr/bin/env python3
"""Score Interior interval-to-interval step drift in regular (even) codas across three oceans across S02, S782M clean, S01, and overlapping S19A."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "med.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
SEED = 202612289
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def parse_dmy(s: str) -> str | None:
    s = (s or "").strip()
    if not s:
        return None
    sep = "/" if "/" in s else ("-" if "-" in s else None)
    if not sep:
        return None
    p = s.split(sep)
    if len(p) != 3:
        return None
    try:
        a, b, c = int(p[0]), int(p[1]), int(p[2])
    except ValueError:
        return None
    return f"{a:04d}-{b:02d}-{c:02d}" if len(p[0]) == 4 else f"{c:04d}-{b:02d}-{a:02d}"


def get_icis(row: dict, m: int, prefix: str = "ICI") -> list[float] | None:
    out = []
    for k in range(1, m + 1):
        v = (row.get(f"{prefix}{k}") or "").strip()
        if not v or v in ("NA", "#N/A"):
            return None
        try:
            x = float(v)
        except ValueError:
            return None
        if not math.isfinite(x) or x <= 0.0:
            return None
        out.append(x)
    return out


def load_tables(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, list[float]]]]:
    out: dict[str, list[tuple[str, str, str, int, list[float]]]] = {"S02": [], "S782M": [], "S01": [], "S19A": []}
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("date", "")) or (r.get("date") or "").strip()
            grp = (r.get("clan_name") or "").strip()
            if not grp or grp in ("NA", "#N/A"):
                grp = (r.get("loc") or "").strip() or "UNK"
            ct = (r.get("coda_type") or "").strip()
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1, prefix="ICI")
            if ic:
                out["S02"].append((dt, grp, ct, nc - 1, ic))

    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt = parse_dmy(r.get("date", "")) or (r.get("date") or "").strip()
            grp = (r.get("loc") or "").strip() or "MED"
            ct = (r.get("codatype") or "").strip()
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1, prefix="ICI")
            if ic:
                out["S782M"].append((dt, grp, ct, nc - 1, ic))

    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cn = (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
            grp = (r.get("Unit") or "").strip() or "DOM"
            ct = (r.get("CodaType") or "").strip()
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1)
            if ic:
                out["S01"].append((dt, grp, ct, nc - 1, ic))
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 lookup")

    raw19, td = [], defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag, ct, cn = (r.get("Tag") or "").strip(), (r.get("guy_coda_type") or "").strip(), (r.get("codaNUM2018") or "").strip()
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not tag or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw19.append((tag, ct, nc - 1, ic, dt))
    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res19 = [(dt or modal.get(tag), tag, ct, m, ic) for tag, ct, m, ic, dt in raw19 if (dt or modal.get(tag))]
    by_dm = defaultdict(list)
    for idx, row in enumerate(res19):
        by_dm[(row[0], row[3])].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if res19[i][1] != res19[j][1] and max(abs(x - y) for x, y in zip(res19[i][4], res19[j][4])) <= 0.002:
                    dup.add(i)
                    dup.add(j)
    out["S19A"] = [row for idx, row in enumerate(res19) if idx not in dup]
    for k in ("S02", "S782M", "S01", "S19A"):
        if not out[k]:
            raise ValueError(f"Empty table loaded for {k}")
    return out


def day_stats(day_vals: dict[str, list[float]], n_codas: int, seed: int) -> dict:
    days = sorted(day_vals.keys())
    if not days:
        return {"days": 0, "codas": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.asarray([float(np.mean(day_vals[d])) for d in days], dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    if n <= 16:
        ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
        p_day = float(ge / (1 << n))
    else:
        rng_p = np.random.default_rng(seed)
        signs = rng_p.choice([-1.0, 1.0], size=(N_PERM, n))
        p_day = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    rng_b = np.random.default_rng(seed)
    idx = rng_b.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[idx], axis=1), [2.5, 97.5])
    return {"days": n, "codas": n_codas, "mean_stat": obs, "p_day": p_day, "pos_days": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def evaluate_table(rows, spec: str, seed: int) -> dict:
    rc = 1.3 if spec == "G2" else 1.5
    cells = defaultdict(list)
    for dt, grp, ct, m, ic in rows:
        if m < 4 or (spec == "G1" and min(ic) <= 0.050):
            continue
        cells[(dt, grp, ct, m)].append(ic)
    dv = defaultdict(list)
    nc = 0
    for (dt, grp, ct, m), ics in cells.items():
        if len(ics) < 10:
            continue
        mat = np.asarray(ics, dtype=float)
        means = np.mean(mat, axis=0)
        if float(np.max(means) / np.min(means)) > rc:
            continue
        vals = [sum(math.log(ic[k + 1] / ic[k]) for k in range(1, m - 2)) / (m - 3) for ic in ics]
        dv[dt].append(float(np.mean(vals)))
        nc += len(ics)
    return day_stats(dv, nc, seed)


def self_test() -> None:
    rows = [(f"2015-03-{d:02d}", "G", "6R", 5, [0.20, 0.20, 0.22, 0.242, 0.242]) for d in range(1, 13) for _ in range(15)]
    res = evaluate_table(rows, "P1", SEED)
    assert res["days"] == 12 and abs(res["mean_stat"] - math.log(1.1)) < 1e-9 and res["p_day"] < 0.001, res
    print("SELF_TEST_PASS")



def load_s01_single_view(data_dir: Path) -> list[tuple[str, str, str, int, list[float]]]:
    pairs_path = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    dup_pairs: list[tuple[int, int]] = []
    if pairs_path.exists():
        with pairs_path.open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("table") == "DominicaCodas":
                    dup_pairs.append((int(r["line"]), int(r["other_line"])))
    s01_ln: list[tuple[int, tuple[str, str, str, int, list[float]]]] = []
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for ln, r in enumerate(csv.DictReader(f), start=2):
            dt = parse_dmy(r.get("Date", ""))
            grp = (r.get("Unit") or "").strip() or "DOM"
            ct = (r.get("CodaType") or "").strip()
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1)
            if ic:
                s01_ln.append((ln, (dt, grp, ct, nc - 1, ic)))
    eligible = {ln for ln, _ in s01_ln}
    adj: dict[int, set[int]] = defaultdict(set)
    for a, b in dup_pairs:
        if a in eligible and b in eligible:
            adj[a].add(b)
            adj[b].add(a)
    seen: set[int] = set()
    drop: set[int] = set()
    for node in sorted(adj):
        if node in seen:
            continue
        comp, q = [], [node]
        seen.add(node)
        while q:
            u = q.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        comp.sort()
        for x in comp[1:]:
            drop.add(x)
    return [row for ln, row in s01_ln if ln not in drop]

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    for fn, exp in SHAS.items():
        if sha256_file(args.data_dir / fn) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    tables = load_tables(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for ti, tname in enumerate(["S02", "S782M", "S01", "S19A"]):
        out["results"][tname] = {}
        for si, spec in enumerate(["P1", "G1", "G2"]):
            out["results"][tname][spec] = evaluate_table(tables[tname], spec, SEED + ti * 100 + si * 10)
    # SUPPORTED iff all 3 independent oceans (S02, S782M, S01) pass p_day < 0.01 with same sign on P1, G1, G2
    indep = [out["results"][o] for o in ("S02", "S782M", "S01")]
    ref_s = indep[0]["P1"]["mean_stat"]
    ok = (
        ref_s is not None
        and all(
            o[s]["mean_stat"] is not None
            and o[s]["p_day"] is not None
            and o[s]["p_day"] < 0.01
            and (o[s]["mean_stat"] * ref_s > 0.0)
            for o in indep
            for s in ("P1", "G1", "G2")
        )
    )
    out["verdict"] = "SUPPORTED" if ok else "NOT_SUPPORTED"
    s01_sv = load_s01_single_view(args.data_dir)
    out["s01_single_view"] = {
        spec: evaluate_table(s01_sv, spec, SEED + 200 + s_idx * 10)
        for s_idx, spec in enumerate(["P1", "G1", "G2"])
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
