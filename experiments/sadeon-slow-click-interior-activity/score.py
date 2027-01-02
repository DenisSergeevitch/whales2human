#!/usr/bin/env python3
"""Stage 4 Listener Test: Unbiased interior-minute (t-2..t+2) test of hunting
click-activity shifts after a male slow-click bout onset across Atlantic sites,
subtracting each recorder's matched non-onset interior baseline.

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010211
N_PERM = 10000
N_BOOT = 5000


class SplitMix64:
    def __init__(self, seed: int):
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def next_u64(self) -> int:
        self.s = (self.s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF

    def below(self, n: int) -> int:
        return self.next_u64() % n

    def sign(self) -> float:
        return 1.0 if (self.next_u64() & 1) else -1.0


def sha256_file(p: Path, normalize_lf: bool = False) -> str:
    data = p.read_bytes()
    if normalize_lf:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def pf(s: str | None) -> float | None:
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def ang_diff(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def rec_site(rec_name: str) -> str:
    s = "".join(c for c in rec_name.split("-")[0] if c.isalpha())
    return s if s else "AEON"


def manifest_sha(wm_dir: Path) -> dict[str, object]:
    days_sha = sha256_file(wm_dir / "days.csv", normalize_lf=True)
    h = hashlib.sha256()
    count = 0
    for sub in ("recordings", "whales", "minutes", "slow"):
        for fp in sorted((wm_dir / sub).glob("*.csv.gz")):
            h.update(f"{sub}/{fp.name}:{sha256_file(fp)}\n".encode("utf-8"))
            count += 1
    assert count == 128, f"Expected 128 .csv.gz files in whale-minutes, got {count}"
    return {"days_csv_sha256_lf": days_sha, "tables_manifest_sha256": h.hexdigest(), "gz_files": count}


def load_pairs(wm_dir: Path) -> list[dict]:
    day_kind = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day_kind[(r["recorder"], r["day"])] = r["kind"]

    pairs = []
    for wf in sorted((wm_dir / "whales").glob("*.csv.gz")):
        rec_name = wf.name[:-7]
        site = rec_site(rec_name)
        fits = {}
        with gzip.open(wm_dir / "recordings" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                fits[r["recording"]] = pf(r["fit"])

        w_rows = []
        with gzip.open(wf, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                day = rec[:8]
                iv = pf(r["interval"])
                low = pf(r["low"])
                dbl = (
                    rec_name in ("VAC2018-510", "VAC2019-510")
                    and iv is not None and iv >= 1.4
                    and low is not None and low >= 0.9
                )
                w_rows.append((
                    rec, day, day_kind.get((rec_name, day), ""), fits.get(rec),
                    r["whale"], pf(r["uneven"]), pf(r["steady"]), pf(r["pulses"]), dbl,
                ))

        by_day_nd = defaultdict(list)
        for rec, day, kind, ft, w, uneven, steady, pulses, dbl in w_rows:
            if not dbl:
                by_day_nd[day].append(pulses is not None)
        low_share_days = {d for d, arr in by_day_nd.items() if arr and (sum(arr) / len(arr)) < 0.15}

        paced = {}
        for rec, day, kind, ft, w, uneven, steady, pulses, dbl in w_rows:
            eff_kind = "" if (kind == "sperm" and day in low_share_days) else kind
            if eff_kind == "other" or ft is None or ft < 70.0 or dbl:
                continue
            if uneven is None or not (0.5 <= uneven < 10.0) or steady is None or steady < 60.0:
                continue
            paced[(rec, w)] = (day, eff_kind)

        mins = defaultdict(dict)
        by_rec = defaultdict(set)
        with gzip.open(wm_dir / "minutes" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in paced:
                    continue
                b = pf(r["bearing"])
                cl = pf(r["clicks"])
                mins[key][int(r["minute"])] = (b, cl)
                by_rec[r["recording"]].add(r["whale"])

        # Collect all slow-click onsets per recording first
        slow_rows = []
        onset_mins = defaultdict(set)
        with gzip.open(wm_dir / "slow" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                sb = pf(r["bearing"])
                beg = pf(r["begin"])
                if sb is None or beg is None:
                    continue
                t = int(beg // 60.0)
                onset_mins[rec].add(t)
                scl = pf(r["clicks"]) or 0.0
                ssc = pf(r["scatter"])
                if ssc is None:
                    ssc = 999.0
                slow_rows.append((rec, t, sb, scl, ssc))

        # Compute recorder-level matched non-onset interior baseline b_rec
        base_vals = []
        for (rec, w), mw in mins.items():
            on = onset_mins.get(rec, set())
            for m in mw:
                if all((m + k) in mw and mw[m + k][1] is not None and mw[m + k][1] >= 0.0 for k in (-2, -1, 0, 1, 2)):
                    if any(abs(m - o) <= 2 for o in on):
                        continue
                    base_vals.append(math.log((mw[m + 1][1] + 1.0) / (mw[m - 1][1] + 1.0)))
        b_rec = (sum(base_vals) / len(base_vals)) if base_vals else 0.0

        for rec, t, sb, scl, ssc in slow_rows:
            if rec not in by_rec:
                continue
            for w in sorted(by_rec[rec]):
                mw = mins[(rec, w)]
                if not all((t + k) in mw and mw[t + k][1] is not None and mw[t + k][1] >= 0.0 for k in (-2, -1, 0, 1, 2)):
                    continue
                bt = mw[t][0]
                if bt is None:
                    continue
                sep = ang_diff(bt, sb)
                if round(sep, 9) < 15.0:
                    continue
                d_raw = math.log((mw[t + 1][1] + 1.0) / (mw[t - 1][1] + 1.0))
                day, eff_kind = paced[(rec, w)]
                pairs.append({
                    "recorder": rec_name,
                    "site": site,
                    "day": day,
                    "cluster": f"{rec_name}|{day}",
                    "kind": eff_kind,
                    "sep": sep,
                    "slow_clicks": scl,
                    "slow_scatter": ssc,
                    "b_rec": b_rec,
                    "d_raw": d_raw,
                    "d_adj": d_raw - b_rec,
                })
    return pairs


def sign_flip_p(sums: list[float], rng: SplitMix64, n_perm: int) -> float:
    if not sums:
        return 1.0
    obs = abs(sum(sums))
    ge = 0
    for _ in range(n_perm):
        s = 0.0
        for v in sums:
            s += v * rng.sign()
        if abs(s) >= obs - 1e-12:
            ge += 1
    return (ge + 1) / (n_perm + 1)


def boot_weighted_ci(sums: list[float], counts: list[int], rng: SplitMix64, n_boot: int) -> list[float]:
    n = len(sums)
    if n == 0:
        return [0.0, 0.0]
    vals = []
    for _ in range(n_boot):
        ss = 0.0
        sc = 0
        for _ in range(n):
            idx = rng.below(n)
            ss += sums[idx]
            sc += counts[idx]
        vals.append(ss / sc if sc > 0 else 0.0)
    vals.sort()
    return [vals[int(0.025 * n_boot)], vals[int(0.975 * n_boot)]]


def evaluate_spec(rows: list[dict], cluster_key: str, seed_offset: int) -> dict:
    by_c = defaultdict(list)
    for r in rows:
        by_c[r[cluster_key]].append(r)
    clusters = sorted(by_c.keys())
    if len(clusters) < 2:
        return {"n_pairs": len(rows), "n_clusters": len(clusters), "insufficient": True}

    c_sums = [sum(r["d_adj"] for r in by_c[c]) for c in clusters]
    c_raw = [sum(r["d_raw"] for r in by_c[c]) for c in clusters]
    c_cnts = [len(by_c[c]) for c in clusters]
    tot_n = sum(c_cnts)

    rng = SplitMix64(SEED + seed_offset)
    p_adj = sign_flip_p(c_sums, rng, N_PERM)
    ci_adj = boot_weighted_ci(c_sums, c_cnts, rng, N_BOOT)
    p_raw = sign_flip_p(c_raw, rng, N_PERM)

    return {
        "n_pairs": len(rows),
        "n_clusters": len(clusters),
        "n_sites": len({r["site"] for r in rows}),
        "d_adj_mean": sum(c_sums) / tot_n,
        "d_adj_ci95": ci_adj,
        "d_adj_p": p_adj,
        "clusters_pos": sum(1 for x in c_sums if x > 0),
        "d_raw_mean": sum(c_raw) / tot_n,
        "d_raw_p": p_raw,
    }


def self_test() -> None:
    rng = SplitMix64(909808707)
    def u_norm() -> float:
        return sum(((rng.next_u64() >> 11) * (1.0 / (1 << 53))) - 0.5 for _ in range(12))

    drop_rows = [
        {"site": f"S{c % 4}", "cluster": f"C{c}", "d_adj": -0.22 + u_norm() * 0.2, "d_raw": -0.22 + u_norm() * 0.2}
        for c in range(40) for _ in range(4)
    ]
    res_d = evaluate_spec(drop_rows, "cluster", 900)
    assert res_d["d_adj_mean"] < -0.15 and res_d["d_adj_p"] < 0.001

    null_rows = [
        {"site": f"S{c % 4}", "cluster": f"C{c}", "d_adj": u_norm() * 0.2, "d_raw": u_norm() * 0.2}
        for c in range(40) for _ in range(4)
    ]
    res_n = evaluate_spec(null_rows, "cluster", 901)
    assert abs(res_n["d_adj_mean"]) < 0.10 and res_n["d_adj_p"] > 0.05
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--whale-minutes", default="experiments/whale-minutes")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    wm_dir = Path(args.whale_minutes)
    manifest = manifest_sha(wm_dir)
    pairs = load_pairs(wm_dir)

    specs = {
        "P1": (pairs, "cluster", 1),
        "G1_sperm_days": ([p for p in pairs if p["kind"] == "sperm"], "cluster", 2),
        "G2_clear_bouts": ([p for p in pairs if p["slow_clicks"] >= 7.0 and p["slow_scatter"] <= 0.15], "cluster", 3),
        "G3_angle_45": ([p for p in pairs if round(p["sep"], 9) >= 45.0], "cluster", 4),
        "G4_by_site": (pairs, "site", 5),
    }

    results = {name: evaluate_spec(rows, ckey, off) for name, (rows, ckey, off) in specs.items()}
    planted = [dict(p, d_adj=p["d_adj"] + math.log(0.80), d_raw=p["d_raw"] + math.log(0.80)) for p in pairs]
    power_check = evaluate_spec(planted, "cluster", 99)

    p1 = results["P1"]
    ci = p1["d_adj_ci95"]
    p1_pass = (
        not p1.get("insufficient")
        and abs(p1["d_adj_mean"]) >= 0.05
        and ((ci[0] > 0.0) or (ci[1] < 0.0))
        and p1["d_adj_p"] < 0.01
    )
    sgn = 1.0 if p1["d_adj_mean"] >= 0 else -1.0
    gates_pass = all(
        (not results[g].get("insufficient"))
        and (results[g]["d_adj_mean"] * sgn >= 0.03)
        for g in ("G1_sperm_days", "G2_clear_bouts", "G3_angle_45", "G4_by_site")
    )
    verdict = "SUPPORTED" if (p1_pass and gates_pass) else "NOT_SUPPORTED"

    out = {
        "experiment": "sadeon-slow-click-interior-activity",
        "seed": SEED,
        "n_perm": N_PERM,
        "n_boot": N_BOOT,
        "manifest": manifest,
        "verdict": verdict,
        "p1_pass": p1_pass,
        "gates_pass": gates_pass,
        "results": results,
        "power_check_minus_20pct": power_check,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict}")
    for name, r in results.items():
        if r.get("insufficient"):
            print(f"  {name}: INSUFFICIENT (n={r['n_pairs']}, clusters={r['n_clusters']})")
        else:
            print(
                f"  {name}: n={r['n_pairs']} pairs, {r['n_clusters']} clusters, {r['n_sites']} sites | "
                f"d_adj={r['d_adj_mean']:+.4f} (CI95 [{r['d_adj_ci95'][0]:+.4f}, {r['d_adj_ci95'][1]:+.4f}], p={r['d_adj_p']:.4f}, pos={r['clusters_pos']}/{r['n_clusters']}) | "
                f"d_raw={r['d_raw_mean']:+.4f} (p={r['d_raw_p']:.4f})"
            )
    print(
        f"  POWER_CHECK (-20% drop): d_adj={power_check['d_adj_mean']:+.4f} "
        f"(CI95 [{power_check['d_adj_ci95'][0]:+.4f}, {power_check['d_adj_ci95'][1]:+.4f}], p={power_check['d_adj_p']:.4f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
