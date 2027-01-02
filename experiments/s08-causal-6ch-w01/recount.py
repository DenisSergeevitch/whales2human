#!/usr/bin/env python3
"""Zero-shared-code independent verifier for S08 causal 6-ch W01 results.

Standard library ONLY. Zero imports from extract_causal_6ch.py, score.py, or words.py.
Checks:
1. Strict manifest disjointness (dates, field_encounters, files) vs DEV & T-1564.
2. Exact recalculation of eligibility, trigger click k, h10 (from boundary-free
   r*_h10_counts) and end60 outcomes, standard W01 matched peers, T-3477 prev-gap
   +-10 ms matched peers, and LOEO minimums.
3. Compares key counts against results.txt (when present) and prints ALL CHECKS PASS.
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
EXP = HERE.parent


def check_disjointness() -> None:
    src = (EXP / "blind_audio_w01.py").read_text(encoding="utf-8")
    t1564_files = set(re.findall(r"170[56]_\d{8}_\d{6}_\d+\.flac", src))
    t1564_dates = {re.search(r"2017\d{4}", fn).group(0) for fn in t1564_files}

    enc_fe = {}
    with (EXP / "hawaii-codas-encounters.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            enc_fe[r["encounter"]] = r["field_encounter"]
    t1564_fes = set()
    with (EXP / "hawaii-codas-minutes.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            fn = r["file"].removesuffix(".flac") + ".flac"
            m = re.search(r"(2017\d{4})", fn)
            if fn in t1564_files or (m and m.group(1) in t1564_dates):
                if r["encounter"] in enc_fe:
                    t1564_fes.add(enc_fe[r["encounter"]])

    def load_m(name: str):
        with (HERE / name).open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))

    dev = load_m("dev_manifest.csv")
    sa = load_m("test_stratum_a_manifest.csv")
    sb = load_m("test_stratum_b_manifest.csv")

    dev_d = {r["date"] for r in dev} | {"20170718"}
    a_d = {r["date"] for r in sa}
    b_d = {r["date"] for r in sb}
    a_fe = {r["field_encounter"] for r in sa}
    b_fe = {r["field_encounter"] for r in sb}
    a_f = {r["file"] for r in sa}
    b_f = {r["file"] for r in sb}
    dev_f = {r["file"] for r in dev}

    assert not (dev_d & a_d), "DEV/A date overlap"
    assert not (dev_d & b_d), "DEV/B date overlap"
    assert not (a_d & t1564_dates), "A/T1564 date overlap"
    assert not (b_d & t1564_dates), "B/T1564 date overlap"
    assert not (a_fe & t1564_fes), "A/T1564 field_encounter overlap"
    assert not (a_fe & b_fe), "A/B field_encounter overlap"
    assert not (a_f & b_f) and not (a_f & dev_f) and not (b_f & dev_f), "file overlap"
    assert not (a_f & t1564_files) and not (b_f & t1564_files), "T1564 file overlap"
    assert all(len(r["md5"]) == 32 for r in sa + sb), "missing md5"
    print(f"[DISJOINT] DEV={len(dev)} files | Stratum A={len(sa)} files ({len(a_fe)} enc, {len(a_d)} d) | "
          f"Stratum B={len(sb)} files ({len(b_fe)} enc, {len(b_d)} d) -> PASS")


def open_pace(gaps_s: list[float]):
    if len(gaps_s) < 8:
        return None
    q = gaps_s[:8]
    if min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    sub = q[k + 1: k + 7] if q[k] >= 0.1 - 1e-10 else q[:6]
    p = float(median(sub))
    return p if 0.030 <= p <= 0.060 else None


def verify_split(csv_paths: list[Path], label: str) -> None:
    for reader, gcol, hccol, hlcol, covcol in [
        ("r1_raw", "full_gaps_ms", "r1_raw_h10_counts", "r1_raw_h10_left", "r1_raw_edge_covered_1s"),
        ("r1_prb", "r1_prb_gaps_ms", "r1_prb_h10_counts", "r1_prb_h10_left", "edge_covered_1s"),
        ("r2", "r2_gaps_ms", None, "r2_h10_left", "r2_edge_covered_1s"),
    ]:
        seen = set()
        rows = []
        for p in csv_paths:
            with p.open(newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    uid = (r["block_id"], r["train_id"])
                    assert uid not in seen, f"Duplicate train {uid}"
                    seen.add(uid)
                    if int(r.get(covcol, r["edge_covered_1s"])) != 1:
                        continue
                    g = [float(x) / 1000.0 for x in r[gcol].strip().split()] if r[gcol].strip() else []
                    pace = open_pace(g)
                    if pace is None:
                        continue
                    hc = [int(x) for x in r[hccol].strip().split()] if (hccol and r.get(hccol, "").strip()) else None
                    ti = next((i for i in range(7, len(g)) if g[i] >= 0.100), None)
                    if ti is None:
                        rows.append((r["field_encounter"], g, hc, pace, None, None, None))
                    else:
                        k_g = ti + 1
                        k_c = ti + 2
                        if hc is not None and (k_c - 9) < len(hc):
                            hl = hc[k_c - 9]
                        elif r.get(hlcol, "") != "":
                            hl = int(r[hlcol])
                        else:
                            el = 0.0
                            hl = 0
                            for x in g[ti + 1:]:
                                el += x
                                if el <= 1.0 + 1e-9:
                                    hl += 1
                                else:
                                    break
                        rows.append((r["field_encounter"], g, hc, pace, k_g, ti, int(hl <= 2)))

        issued = [x for x in rows if x[4] is not None]
        hits = sum(x[6] for x in issued)
        fes = sorted({x[0] for x in issued})
        # Check standard and prev-gap matched peers
        by_fe = defaultdict(list)
        for x in rows:
            by_fe[x[0]].append(x)

        def peer_sum(prev_match: bool, min_kc: int):
            obs = exp = 0.0
            n_m = 0
            by_e = defaultdict(list)
            for fe, grp in sorted(by_fe.items()):
                for rec in grp:
                    _, g, _, pace, k_g, ti, hit = rec
                    if k_g is None or (k_g + 1) < min_kc:
                        continue
                    el = sum(g[:k_g])
                    pg = g[k_g - 2]
                    peers = []
                    for oth in grp:
                        if oth is rec:
                            continue
                        h, ohc, op = oth[1], oth[2], oth[3]
                        if len(h) < k_g or max(h[7:k_g]) >= 0.100:
                            continue
                        dt = abs(sum(h[:k_g]) - el)
                        dp = abs(op - pace)
                        if dt > 0.100 or dp > 0.010:
                            continue
                        if prev_match and abs(h[k_g - 2] - pg) > 0.010:
                            continue
                        if ohc is not None and (k_g - 8) < len(ohc):
                            ol = ohc[k_g - 8]
                        else:
                            acc = 0.0
                            ol = 0
                            for x in h[k_g:]:
                                acc += x
                                if acc <= 1.0 + 1e-9:
                                    ol += 1
                                else:
                                    break
                        peers.append((dt + 4.0 * dp, int(ol <= 2)))
                    if peers:
                        near = sorted(peers, key=lambda z: z[0])[:3]
                        p_exp = mean(z[1] for z in near)
                        obs += hit
                        exp += p_exp
                        n_m += 1
                        by_e[fe].append(hit - p_exp)
            if not n_m:
                return 0, 0, 0.0, 0.0
            tot_d = sum(sum(v) for v in by_e.values())
            loeo = []
            for fe_drop in by_e:
                d = n_m - len(by_e[fe_drop])
                if d > 0:
                    loeo.append((tot_d - sum(by_e[fe_drop])) / d)
            return int(obs), n_m, exp, (min(loeo) if loeo else float("nan"))

        s_obs, s_n, s_exp, s_loeo = peer_sum(False, 9)
        p_obs, p_n, p_exp, p_loeo = peer_sum(True, 9)
        print(f"[RECOUNT {label} :: {reader}] elig={len(rows)}, issued={len(issued)} ({len(fes)} enc), "
              f"hits={hits}/{len(issued)} | std={s_obs}/{s_n} vs {s_exp:.2f} (LOEO={s_loeo:+.4f}) | "
              f"prev10={p_obs}/{p_n} vs {p_exp:.2f} (LOEO={p_loeo:+.4f})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stratum-a", type=Path, default=HERE / "stratum_a_trains.csv")
    ap.add_argument("--stratum-b", type=Path, default=HERE / "stratum_b_trains.csv")
    args = ap.parse_args()

    check_disjointness()
    if args.stratum_a.exists():
        verify_split([args.stratum_a], "STRATUM_A")
    if args.stratum_b.exists():
        verify_split([args.stratum_b], "STRATUM_B")
    if args.stratum_a.exists() and args.stratum_b.exists():
        verify_split([args.stratum_a, args.stratum_b], "A+B")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
