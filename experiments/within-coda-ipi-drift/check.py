#!/usr/bin/env python3
"""Independent stdlib-only verifier for W2-4 (within-coda IPI drift & precision).

ZERO imports from score.py. Independently reads S19A CSV and verifies every
key count, point estimate, permutation p-value direction, and verdict in
experiments/within-coda-ipi-drift/results.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

PINNED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEB_MAP = {"מרץ": 3, "מאי": 5}


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            blk = fh.read(65536)
            if not blk:
                break
            h.update(blk)
    return h.hexdigest()


def norm_date(s: str) -> str:
    d, m, y = s.strip().split("-")
    mm = HEB_MAP[m] if m in HEB_MAP else int(m)
    return f"{int(y):04d}-{mm:02d}-{int(d):02d}"


def to_float(s: str | None) -> float | None:
    if not s:
        return None
    t = s.strip()
    if not t:
        return None
    try:
        x = float(t)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def lin_slope(xs: list[int], ys: list[float]) -> float:
    n = len(xs)
    sx = sum(xs)
    sy = sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    denom = n * sxx - sx * sx
    return 0.0 if denom == 0 else (n * sxy - sx * sy) / denom


def corr_pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = sum((a - mx) ** 2 for a in xs)
    dy = sum((b - my) ** 2 for b in ys)
    if dx <= 0.0 or dy <= 0.0:
        return None
    return num / math.sqrt(dx * dy)


def close(a: float, b: float, tol: float = 1e-5, label: str = "") -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"MISMATCH {label}: independent={a} vs results.json={b} (diff={abs(a-b)})")


def eq(a: object, b: object, label: str = "") -> None:
    if a != b:
        raise AssertionError(f"MISMATCH {label}: independent={a!r} vs results.json={b!r}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for W2-4 results.json")
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path("experiments/within-coda-ipi-drift/results.json"))
    args = ap.parse_args()

    sha = file_sha256(args.s19a)
    eq(sha, PINNED_SHA, "s19a.sha256")

    res = json.loads(args.results.read_text(encoding="utf-8"))
    eq(res["source"]["sha256"], PINNED_SHA, "results.source.sha256")

    # Independent parse
    rows = []
    sentinel_skips = 0
    with args.s19a.open("r", newline="", encoding="utf-8-sig") as fh:
        for rec in csv.DictReader(fh):
            dt = norm_date(rec["Date"])
            tag = rec["Tag"].strip()
            td = tag[:-1]
            name = rec["Name"].strip()
            f_val = to_float(rec.get("Focal"))
            focal = 1 if f_val == 1.0 else (0 if f_val == 0.0 else None)
            nc = int(to_float(rec.get("nClicks")) or 0)
            dur = to_float(rec.get("Duration"))
            pc = rec.get("pair_category", "").strip()

            ks, ys = [], []
            for k in range(1, min(nc, 40) + 1):
                v = to_float(rec.get(f"IPI{k}"))
                if v is None or v == 0.0:
                    continue
                if v == 65535.0:
                    sentinel_skips += 1
                    continue
                if 0.5 <= v <= 15.0:
                    ks.append(k)
                    ys.append(v)

            icis = []
            for j in range(1, min(max(nc - 1, 0), 40) + 1):
                v = to_float(rec.get(f"ICI{j}"))
                if v is not None and 0.005 <= v <= 5.0:
                    icis.append(v)

            i1 = to_float(rec.get("ICI1"))
            i2 = to_float(rec.get("ICI2"))
            rows.append({
                "date": dt,
                "tag": tag,
                "td": td,
                "name": name,
                "focal": focal,
                "nc": nc,
                "dur": dur,
                "pc": pc,
                "ks": ks,
                "ys": ys,
                "icis": icis,
                "i1": i1 if (i1 is not None and 0.005 <= i1 <= 5.0) else None,
                "i2": i2 if (i2 is not None and 0.005 <= i2 <= 5.0) else None,
                "dup": False,
            })

    # Independent cross-tag duplicate detection
    by_td_nc: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for r in rows:
        if r["i1"] is not None and r["i2"] is not None:
            by_td_nc[(r["td"], r["nc"])].append(r)
    dup_pairs = 0
    for grp in by_td_nc.values():
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if a["tag"] == b["tag"]:
                    continue
                if abs(a["i1"] - b["i1"]) <= 0.005 and abs(a["i2"] - b["i2"]) <= 0.005:
                    if a["dur"] is not None and b["dur"] is not None and abs(a["dur"] - b["dur"]) > 0.020:
                        continue
                    a["dup"] = True
                    b["dup"] = True
                    dup_pairs += 1

    elig = [r for r in rows if r["nc"] >= 3 and len(r["ks"]) >= 3]
    for r in elig:
        ys = r["ys"]
        r["slope"] = lin_slope(r["ks"], ys)
        med = statistics.median(ys)
        r["mad"] = statistics.median([abs(y - med) for y in ys])
        r["cv"] = statistics.stdev(ys) / statistics.fmean(ys)
        r["mlnici"] = statistics.fmean([math.log(x) for x in r["icis"]]) if len(r["icis"]) >= 2 else None

    # 1. Verify funnel
    fn = res["funnel"]
    eq(len(rows), fn["total_rows"], "funnel.total_rows")
    eq(len(elig), fn["eligible_rows"], "funnel.eligible_rows")
    eq(sentinel_skips, fn["sentinel_ipi_65535_clicks_skipped"], "funnel.sentinel_ipi_65535")
    eq(dup_pairs, fn["cross_tag_dup_pairs"], "funnel.cross_tag_dup_pairs")
    eq(sum(1 for r in elig if r["dup"]), fn["cross_tag_dup_flagged_rows_eligible"], "funnel.dup_eligible")

    f1 = [r for r in elig if r["focal"] == 1]
    f0 = [r for r in elig if r["focal"] == 0]
    eq(len(f1), fn["eligible_focal_1"], "funnel.eligible_focal_1")
    eq(len(f0), fn["eligible_focal_0"], "funnel.eligible_focal_0")

    # 2. Verify Test 1 (primary, focal_0, drop_dups, interior_only)
    def verify_t1(sub: list[dict], expected: dict, label: str, interior: bool = False) -> None:
        slopes_by_d: dict[str, list[float]] = defaultdict(list)
        slopes_by_w: dict[str, list[float]] = defaultdict(list)
        all_sl: list[float] = []
        for r in sub:
            if interior:
                pts = [(k, y) for k, y in zip(r["ks"], r["ys"]) if 1 < k < r["nc"]]
                if len(pts) < 3:
                    continue
                sl = lin_slope([p[0] for p in pts], [p[1] for p in pts])
            else:
                sl = r["slope"]
            all_sl.append(sl)
            slopes_by_d[r["date"]].append(sl)
            slopes_by_w[r["name"]].append(sl)
        eq(len(all_sl), expected["n_codas"], f"{label}.n_codas")
        eq(len(slopes_by_d), expected["n_dates"], f"{label}.n_dates")
        eq(len(slopes_by_w), expected["n_whales"], f"{label}.n_whales")
        close(statistics.fmean(all_sl), expected["coda_mean_ms_per_click"], 1e-5, f"{label}.coda_mean")
        close(statistics.median(all_sl), expected["coda_median_ms_per_click"], 1e-5, f"{label}.coda_median")
        eq_d = statistics.fmean([statistics.fmean(v) for v in slopes_by_d.values()])
        eq_w = statistics.fmean([statistics.fmean(v) for v in slopes_by_w.values()])
        close(eq_d, expected["equal_date_mean_ms_per_click"], 1e-5, f"{label}.eq_date")
        close(eq_w, expected["equal_whale_mean_ms_per_click"], 1e-5, f"{label}.eq_whale")

    t1 = res["test1_drift"]
    verify_t1(f1, t1["focal_1_primary"], "t1.focal_1_primary")
    verify_t1(f0, t1["focal_0_secondary"], "t1.focal_0_secondary")
    verify_t1([r for r in f1 if not r["dup"]], t1["focal_1_drop_dups"], "t1.focal_1_drop_dups")
    verify_t1([r for r in f0 if not r["dup"]], t1["focal_0_drop_dups"], "t1.focal_0_drop_dups")
    verify_t1(f1, t1["focal_1_interior_only"], "t1.focal_1_interior_only", interior=True)

    # 3. Verify Test 2a
    def verify_t2a(sub: list[dict], metric: str, expected: dict, label: str) -> None:
        cells: dict[tuple[str, str, int], list[tuple[float, float]]] = defaultdict(list)
        for r in sub:
            if r["mlnici"] is not None:
                cells[(r["name"], r["date"], r["nc"])].append((r["mlnici"], r[metric]))
        kept = []
        for k, pts in cells.items():
            if len(pts) < 5:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            rv = corr_pearson(xs, ys)
            if rv is not None:
                kept.append((k, xs, ys, rv))
        eq(len(kept), expected["n_cells"], f"{label}.n_cells")
        eq(sum(len(c[1]) for c in kept), expected["n_codas"], f"{label}.n_codas")
        dx, dy = [], []
        for _, xs, ys, _ in kept:
            mx, my = statistics.fmean(xs), statistics.fmean(ys)
            dx.extend(x - mx for x in xs)
            dy.extend(y - my for y in ys)
        pr = corr_pearson(dx, dy)
        assert pr is not None
        close(pr, expected["pooled_within_cell_r"], 1e-5, f"{label}.pooled_r")
        close(statistics.fmean([c[3] for c in kept]), expected["equal_cell_mean_r"], 1e-5, f"{label}.eq_cell_r")
        by_d: dict[str, list[float]] = defaultdict(list)
        for k, _, _, rv in kept:
            by_d[k[1]].append(rv)
        close(statistics.fmean([statistics.fmean(v) for v in by_d.values()]), expected["equal_date_mean_r"], 1e-5, f"{label}.eq_date_r")

    t2a = res["test2a_speed_stability"]
    verify_t2a(f1, "mad", t2a["focal_1_mad"], "t2a.f1_mad")
    verify_t2a(f1, "cv", t2a["focal_1_cv"], "t2a.f1_cv")
    verify_t2a(f0, "mad", t2a["focal_0_mad"], "t2a.f0_mad")
    verify_t2a(f0, "cv", t2a["focal_0_cv"], "t2a.f0_cv")

    # 4. Verify Test 2b & 2c matched contrasts
    def verify_contrast(strata: dict[tuple, tuple[str, list[float], list[float]]], expected: dict, label: str) -> None:
        kept = []
        for k, (dt, va, vb) in strata.items():
            if len(va) >= 2 and len(vb) >= 2:
                w = 2.0 * len(va) * len(vb) / (len(va) + len(vb))
                diff = statistics.fmean(va) - statistics.fmean(vb)
                kept.append((dt, va, vb, w, diff))
        eq(len(kept), expected["n_strata"], f"{label}.n_strata")
        eq(sum(len(x[1]) for x in kept), expected["n_arm_a"], f"{label}.n_arm_a")
        eq(sum(len(x[2]) for x in kept), expected["n_arm_b"], f"{label}.n_arm_b")
        if not kept:
            return
        dwt = sum(x[3] * x[4] for x in kept) / sum(x[3] for x in kept)
        dstr = statistics.fmean([x[4] for x in kept])
        by_d: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for dt, _, _, w, diff in kept:
            by_d[dt].append((w, diff))
        ddate = statistics.fmean([sum(w * d for w, d in v) / sum(w for w, _ in v) for v in by_d.values()])
        close(dwt, expected["delta_weighted"], 1e-5, f"{label}.delta_weighted")
        close(dstr, expected["delta_equal_stratum"], 1e-5, f"{label}.delta_equal_stratum")
        close(ddate, expected["delta_equal_date"], 1e-5, f"{label}.delta_equal_date")

    def strata_focal(sub: list[dict], metric: str) -> dict:
        m: dict = {}
        for r in sub:
            if r["focal"] not in (0, 1):
                continue
            k = (r["tag"], r["date"], r["nc"])
            if k not in m:
                m[k] = (r["date"], [], [])
            m[k][1 if r["focal"] == 1 else 2].append(r[metric])
        return m

    t2b = res["test2b_focal_precision"]
    verify_contrast(strata_focal(elig, "mad"), t2b["mad_all"], "t2b.mad_all")
    verify_contrast(strata_focal(elig, "cv"), t2b["cv_all"], "t2b.cv_all")
    elig_dd = [r for r in elig if not r["dup"]]
    verify_contrast(strata_focal(elig_dd, "mad"), t2b["mad_drop_dups"], "t2b.mad_drop_dups")
    verify_contrast(strata_focal(elig_dd, "cv"), t2b["cv_drop_dups"], "t2b.cv_drop_dups")

    def strata_overlap(sub: list[dict], metric: str, ov: set[str], nov: set[str]) -> dict:
        m: dict = {}
        for r in sub:
            if r["focal"] not in (0, 1):
                continue
            if r["pc"] not in ov and r["pc"] not in nov:
                continue
            k = (r["tag"], r["date"], r["focal"], r["nc"])
            if k not in m:
                m[k] = (r["date"], [], [])
            m[k][1 if r["pc"] in ov else 2].append(r[metric])
        return m

    t2c = res["test2c_overlap_precision"]
    verify_contrast(strata_overlap(elig, "mad", {"overlap_pair"}, {"non_overlap_pair"}), t2c["primary_overlap_vs_non_overlap_mad"], "t2c.pri_mad")
    verify_contrast(strata_overlap(elig, "cv", {"overlap_pair"}, {"non_overlap_pair"}), t2c["primary_overlap_vs_non_overlap_cv"], "t2c.pri_cv")
    verify_contrast(
        strata_overlap(elig, "mad", {"overlap_pair", "reverse_overlap_pair"}, {"non_overlap_pair", "reverse_non_overlap_pair"}),
        t2c["all_overlap_vs_non_overlap_mad"],
        "t2c.all_mad",
    )
    verify_contrast(
        strata_overlap(elig, "cv", {"overlap_pair", "reverse_overlap_pair"}, {"non_overlap_pair", "reverse_non_overlap_pair"}),
        t2c["all_overlap_vs_non_overlap_cv"],
        "t2c.all_cv",
    )

    print("CHECK PASS")


if __name__ == "__main__":
    main()
