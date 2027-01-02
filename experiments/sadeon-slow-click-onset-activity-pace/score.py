#!/usr/bin/env python3
"""Stage 4 Listener Test: Do hunting sperm whales change click rate (t+1 vs t-1)
or click pace after a male slow-click bout onset across 6 Atlantic seafloor sites?

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
Uses pair-weighted cluster sign-flip permutation, cluster-bootstrap 95% CIs,
LF-normalized text checksums, and a built-in planted -20% drop power check.
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010210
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
                iv = pf(r["interval"])
                mins[key][int(r["minute"])] = (b, cl, iv if (iv is not None and iv > 0.0) else None)
                by_rec[r["recording"]].add(r["whale"])

        with gzip.open(wm_dir / "slow" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                if rec not in by_rec:
                    continue
                sb = pf(r["bearing"])
                beg = pf(r["begin"])
                if sb is None or beg is None:
                    continue
                t = int(beg // 60.0)
                scl = pf(r["clicks"]) or 0.0
                ssc = pf(r["scatter"])
                if ssc is None:
                    ssc = 999.0
                for w in sorted(by_rec[rec]):
                    mw = mins[(rec, w)]
                    if (t - 1) not in mw or t not in mw or (t + 1) not in mw:
                        continue
                    bt = mw[t][0]
                    c_pre, c_post = mw[t - 1][1], mw[t + 1][1]
                    if bt is None or c_pre is None or c_post is None or c_pre < 0.0 or c_post < 0.0:
                        continue
                    sep = ang_diff(bt, sb)
                    if round(sep, 9) < 15.0:
                        continue
                    iv_pre, iv_post = mw[t - 1][2], mw[t + 1][2]
                    d_pace = math.log(iv_post / iv_pre) if (iv_pre is not None and iv_post is not None) else None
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
                        "d_clicks": math.log((c_post + 1.0) / (c_pre + 1.0)),
                        "d_pace": d_pace,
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

    c_sums = [sum(r["d_clicks"] for r in by_c[c]) for c in clusters]
    c_cnts = [len(by_c[c]) for c in clusters]
    wmean = sum(c_sums) / sum(c_cnts)

    rng = SplitMix64(SEED + seed_offset)
    p_clicks = sign_flip_p(c_sums, rng, N_PERM)
    ci_clicks = boot_weighted_ci(c_sums, c_cnts, rng, N_BOOT)

    # Secondary diagnostic: d_pace on subset with valid intervals
    p_by_c = defaultdict(list)
    for r in rows:
        if r["d_pace"] is not None:
            p_by_c[r[cluster_key]].append(r["d_pace"])
    p_cids = sorted(p_by_c.keys())
    if len(p_cids) >= 2:
        psums = [sum(p_by_c[c]) for c in p_cids]
        pcnts = [len(p_by_c[c]) for c in p_cids]
        pace_mean = sum(psums) / sum(pcnts)
        pace_p = sign_flip_p(psums, rng, N_PERM)
        pace_n = sum(pcnts)
    else:
        pace_mean, pace_p, pace_n = 0.0, 1.0, 0

    return {
        "n_pairs": len(rows),
        "n_clusters": len(clusters),
        "n_sites": len({r["site"] for r in rows}),
        "d_clicks_mean": wmean,
        "d_clicks_ci95": ci_clicks,
        "d_clicks_p": p_clicks,
        "clusters_pos": sum(1 for x in c_sums if x > 0),
        "d_pace_n": pace_n,
        "d_pace_mean": pace_mean,
        "d_pace_p": pace_p,
    }


def self_test() -> None:
    rng = SplitMix64(666777888)
    def u_norm() -> float:
        return sum(((rng.next_u64() >> 11) * (1.0 / (1 << 53))) - 0.5 for _ in range(12))

    drop_rows = []
    for c in range(40):
        for _ in range(4):
            drop_rows.append({
                "site": f"S{c % 4}", "cluster": f"C{c}",
                "d_clicks": -0.25 + u_norm() * 0.25, "d_pace": 0.05 + u_norm() * 0.1,
            })
    res_d = evaluate_spec(drop_rows, "cluster", 900)
    assert res_d["d_clicks_mean"] < -0.15 and res_d["d_clicks_p"] < 0.001

    null_rows = []
    for c in range(40):
        for _ in range(4):
            null_rows.append({
                "site": f"S{c % 4}", "cluster": f"C{c}",
                "d_clicks": u_norm() * 0.25, "d_pace": u_norm() * 0.1,
            })
    res_n = evaluate_spec(null_rows, "cluster", 901)
    assert abs(res_n["d_clicks_mean"]) < 0.10 and res_n["d_clicks_p"] > 0.05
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
    planted = [dict(p, d_clicks=p["d_clicks"] + math.log(0.80)) for p in pairs]
    power_check = evaluate_spec(planted, "cluster", 99)

    p1 = results["P1"]
    ci = p1["d_clicks_ci95"]
    p1_pass = (
        not p1.get("insufficient")
        and abs(p1["d_clicks_mean"]) >= 0.05
        and ((ci[0] > 0.0) or (ci[1] < 0.0))
        and p1["d_clicks_p"] < 0.01
    )
    sgn = 1.0 if p1["d_clicks_mean"] >= 0 else -1.0
    gates_pass = all(
        (not results[g].get("insufficient"))
        and (results[g]["d_clicks_mean"] * sgn >= 0.03)
        for g in ("G1_sperm_days", "G2_clear_bouts", "G3_angle_45", "G4_by_site")
    )
    verdict = "SUPPORTED" if (p1_pass and gates_pass) else "NOT_SUPPORTED"

    out = {
        "experiment": "sadeon-slow-click-onset-activity-pace",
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
        print(
            f"  {name}: n={r['n_pairs']} pairs, {r['n_clusters']} clusters, {r['n_sites']} sites | "
            f"d_clicks={r['d_clicks_mean']:+.4f} (CI95 [{r['d_clicks_ci95'][0]:+.4f}, {r['d_clicks_ci95'][1]:+.4f}], p={r['d_clicks_p']:.4f}, pos={r['clusters_pos']}/{r['n_clusters']}) | "
            f"d_pace={r['d_pace_mean']:+.4f} (n={r['d_pace_n']}, p={r['d_pace_p']:.4f})"
        )
    print(
        f"  POWER_CHECK (-20% drop): d_clicks={power_check['d_clicks_mean']:+.4f} "
        f"(CI95 [{power_check['d_clicks_ci95'][0]:+.4f}, {power_check['d_clicks_ci95'][1]:+.4f}], p={power_check['d_clicks_p']:.4f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
