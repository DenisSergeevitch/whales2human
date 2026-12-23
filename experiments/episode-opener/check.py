#!/usr/bin/env python3
"""Independent second implementation for T-2334 (episode-opener leadership).

Rebuilt directly from experiments/episode-opener/plan.md without importing run.py.
Uses pure Python standard library (plus xlrd only when --s04 is passed).
Verifies SHA-256 digests of all inputs before parsing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
from pathlib import Path

EXPECTED_S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
EXPECTED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S04_SHA_FILE = Path(__file__).resolve().parent / "s04.sha256"


def check_digest(path: Path, expected: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    if h.hexdigest() != expected:
        raise SystemExit(f"SHA-256 mismatch for {path.name}: got {h.hexdigest()}, want {expected}")


def classify_kind(n_clicks: int, gaps: list[float], ratio: float = 1.5) -> str:
    lo = min(gaps)
    hi = max(gaps)
    if hi / lo < ratio:
        return f"{n_clicks}:R"
    cut = (lo * hi) ** 0.5
    bits = "".join("L" if g > cut else "S" for g in gaps)
    return f"{n_clicks}:{bits}"


def parse_iso_date(raw: str) -> str:
    s = raw.strip()
    parts = s.split("-")
    if len(parts) == 3 and len(parts[0]) == 2 and len(parts[2]) == 4:
        dd, mm, yyyy = parts
        mm = {"מרץ": "03", "מאי": "05"}.get(mm, mm)
        return f"{yyyy}-{mm}-{dd}"
    return s


def remove_duplicates(records: list[dict]) -> list[dict]:
    kept_per_date: dict[str, list[dict]] = {}
    out: list[dict] = []
    for rec in records:
        d = rec["date"]
        bucket = kept_per_date.setdefault(d, [])
        dup = False
        for old in bucket:
            if old["n"] != rec["n"]:
                continue
            if old["tag"] == rec["tag"]:
                if old["ep"] != rec["ep"] or abs(old["t"] - rec["t"]) >= 0.5:
                    continue
            if all(abs(x - y) <= 0.002 for x, y in zip(old["gaps"], rec["gaps"])):
                dup = True
                break
        if not dup:
            bucket.append(rec)
            out.append(rec)
    return out


def read_s19a(path: Path) -> tuple[list[dict], dict[str, str]]:
    check_digest(path, EXPECTED_S19A_SHA)
    rows: list[dict] = []
    tag_date: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            tag = (r.get("Tag") or "").strip()
            dt = parse_iso_date(r.get("Date") or "")
            if tag and dt:
                tag_date[tag] = dt
            try:
                n = int(float(r["nClicks"]))
                t = float(r["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n < 3:
                continue
            caller = (r.get("Whale") or "").strip()
            ep = (r.get("REC") or "").strip()
            if not caller or not ep or not tag or not dt:
                continue
            gaps: list[float] = []
            ok = True
            for j in range(1, n):
                try:
                    g = float(r[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    ok = False
                    break
                if not math.isfinite(g) or g <= 0:
                    ok = False
                    break
                gaps.append(g)
            if not ok:
                continue
            rows.append(
                {
                    "idx": idx,
                    "date": dt,
                    "tag": tag,
                    "ep": ep,
                    "caller": caller,
                    "t": t,
                    "dur": sum(gaps),
                    "n": n,
                    "gaps": gaps,
                    "kind": classify_kind(n, gaps),
                }
            )
    return remove_duplicates(rows), tag_date


def read_s01(path: Path, tag_date: dict[str, str]) -> list[dict]:
    check_digest(path, EXPECTED_S01_SHA)
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            ep = (r.get("REC") or "").strip()
            tag = ep[:6]
            dt = tag_date.get(tag, "")
            if not dt:
                raise SystemExit(f"Unmapped S01 tag: {tag}")
            try:
                n = int(float(r["nClicks"]))
                t = float(r["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n < 3:
                continue
            caller = (r.get("Whale") or "").strip()
            if not caller or not ep:
                continue
            gaps: list[float] = []
            ok = True
            for j in range(1, n):
                try:
                    g = float(r[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    ok = False
                    break
                if not math.isfinite(g) or g <= 0:
                    ok = False
                    break
                gaps.append(g)
            if not ok:
                continue
            rows.append(
                {
                    "idx": idx,
                    "date": dt,
                    "tag": tag,
                    "ep": ep,
                    "caller": caller,
                    "t": t,
                    "dur": sum(gaps),
                    "n": n,
                    "gaps": gaps,
                    "kind": classify_kind(n, gaps),
                }
            )
    return remove_duplicates(rows)


def exact_two_sided_flip(vals: list[float]) -> float:
    d = len(vals)
    if d == 0:
        return float("nan")
    target = abs(sum(vals) / d)
    if target == 0.0:
        return 1.0
    hits = 0
    total = 0
    for signs in itertools.product((-1.0, 1.0), repeat=d):
        total += 1
        m = sum(s * v for s, v in zip(signs, vals)) / d
        if abs(m) >= target - 1e-15:
            hits += 1
    return hits / total


def score_dataset(name: str, rows: list[dict]) -> None:
    eps: dict[str, list[dict]] = {}
    for r in rows:
        eps.setdefault(r["ep"], []).append(r)
    for ep in eps:
        eps[ep].sort(key=lambda x: (x["t"], x["idx"]))

    # Sort episodes within tag
    by_tag: dict[str, list[str]] = {}
    ep_meta: dict[str, tuple[str, str, float, float]] = {}
    for ep, lst in eps.items():
        t0 = lst[0]["t"]
        t1 = max(x["t"] + x["dur"] for x in lst)
        ep_meta[ep] = (lst[0]["date"], lst[0]["tag"], t0, t1)
        by_tag.setdefault(lst[0]["tag"], []).append(ep)

    prev_map: dict[str, tuple[str, float]] = {}
    for tag, elist in by_tag.items():
        elist.sort(key=lambda e: (ep_meta[e][2], e))
        for i in range(1, len(elist)):
            cur, prv = elist[i], elist[i - 1]
            prev_map[cur] = (prv, ep_meta[cur][2] - ep_meta[prv][3])

    t1_by_date: dict[str, list[float]] = {}
    t2a_by_date: dict[str, list[float]] = {}
    t2b_by_date: dict[str, list[float]] = {}
    t1_n = t2a_n = t2b_n = 0

    for ep in sorted(eps):
        lst = eps[ep]
        date = ep_meta[ep][0]
        if len({x["caller"] for x in lst}) < 2:
            continue
        t0 = lst[0]["t"]
        if len({x["caller"] for x in lst if x["t"] == t0}) > 1:
            continue
        a_id = lst[0]["caller"]
        k_first = lst[0]["kind"]
        a_lst = [x for x in lst if x["caller"] == a_id]
        o_lst = [x for x in lst if x["caller"] != a_id]
        if not o_lst:
            continue

        # Test 1
        if ep in prev_map:
            prv, gap = prev_map[ep]
            if gap >= 60.0:
                prv_lst = eps[prv]
                freq: dict[str, int] = {}
                for x in prv_lst:
                    freq[x["kind"]] = freq.get(x["kind"], 0) + 1
                mx = max(freq.values())
                tied = {k for k, v in freq.items() if v == mx}
                k_prev = max(
                    (x for x in prv_lst if x["kind"] in tied),
                    key=lambda x: (x["t"], x["idx"]),
                )["kind"]
                if k_first != k_prev:
                    later_o = [x for x in o_lst if x["t"] > t0]
                    if later_o:
                        mf = sum(x["kind"] == k_first for x in later_o) / len(later_o)
                        mp = sum(x["kind"] == k_prev for x in later_o) / len(later_o)
                        t1_by_date.setdefault(date, []).append(mf - mp)
                        t1_n += 1

        # Test 2a & 2b
        if len(a_lst) >= 2:
            k_last = a_lst[-1]["kind"]
            t_last = a_lst[-1]["t"]
            mf_all = sum(x["kind"] == k_first for x in o_lst) / len(o_lst)
            ml_all = sum(x["kind"] == k_last for x in o_lst) / len(o_lst)
            t2a_by_date.setdefault(date, []).append(mf_all - ml_all)
            t2a_n += 1

            fwd = [x for x in o_lst if x["t"] > t0]
            bwd = [x for x in o_lst if x["t"] < t_last]
            if fwd and bwd:
                mf_f = sum(x["kind"] == k_first for x in fwd) / len(fwd)
                ml_b = sum(x["kind"] == k_last for x in bwd) / len(bwd)
                t2b_by_date.setdefault(date, []).append(mf_f - ml_b)
                t2b_n += 1

    print(f"=== INDEPENDENT RECOUNT: {name} (surviving calls={len(rows)}) ===")
    for label, dmap, n_ep in (
        ("Test 1  (switch)", t1_by_date, t1_n),
        ("Test 2a (first-last)", t2a_by_date, t2a_n),
        ("Test 2b (fwd-bwd)", t2b_by_date, t2b_n),
    ):
        dvals = [sum(dmap[d]) / len(dmap[d]) for d in sorted(dmap)]
        mean_d = sum(dvals) / len(dvals)
        p_val = exact_two_sided_flip(dvals)
        lodos = [(sum(dvals) - v) / (len(dvals) - 1) for v in dvals]
        print(
            f"  {label:20s}: ep={n_ep:3d}, dates={len(dvals):2d}, "
            f"eq_date={mean_d:+.6f}, p_flip={p_val:.6f}, "
            f"LODO=[{min(lodos):+.6f}, {max(lodos):+.6f}]"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent recount for T-2334")
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    args = ap.parse_args()

    s19a_rows, tag_date = read_s19a(args.s19a)
    s01_rows = read_s01(args.s01, tag_date)
    score_dataset("S01", s01_rows)
    score_dataset("S19A", s19a_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
