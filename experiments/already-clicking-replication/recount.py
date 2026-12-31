"""Independent stdlib-only recount of all key metrics from saved CSV/GZ outputs.

Usage (from repository root):
    python3 -I experiments/already-clicking-replication/recount.py experiments/already-clicking-replication/results
"""
import collections
import csv
import datetime
import gzip
import json
import math
import pathlib
import sys


def load_gz(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def hit(r, sk="score", ok="off"):
    return float(r[sk]) >= 3.6 and float(r[ok]) <= 5.0


def check_close(label, a, b, tol=1e-9):
    if (math.isnan(a) and math.isnan(b)) or abs(a - b) <= tol:
        return True
    print(f"MISMATCH {label}: recount={a} vs summary={b} (diff={abs(a-b)})")
    return False


def recount_one(rec_dir, s_rec):
    ok_all = True
    beg_all = load_gz(rec_dir / "beginnings.csv.gz")
    real = [r for r in beg_all if r["turned"] == "0"]
    near = load_gz(rec_dir / "near.csv.gz")
    beside = load_gz(rec_dir / "beside.csv.gz")
    rhy = load_gz(rec_dir / "rhythm.csv.gz")
    planted = load_gz(rec_dir / "planted.csv.gz")
    mask = load_gz(rec_dir / "angular_masking.csv.gz")

    n = len(real)
    ok_all &= check_close(f"{rec_dir.name}.n", n, s_rec["n_beginnings"], 0)
    raw = sum(hit(r) for r in real) / n
    ok_all &= check_close(f"{rec_dir.name}.raw", raw, s_rec["subsets"]["all"]["raw"])

    n1216 = [r for r in near if abs(int(r["degrees"])) in (12, 16)]
    bg = sum(hit(r) for r in n1216) / len(n1216)
    adj = (raw - bg) / (1.0 - bg)
    ok_all &= check_close(f"{rec_dir.name}.bg1216", bg, s_rec["subsets"]["all"]["bg1216"])
    ok_all &= check_close(f"{rec_dir.name}.adj1216", adj, s_rec["subsets"]["all"]["adj1216"])

    # Rhythm same-whale among found
    rx_vals, rs_vals, rl_vals = [], [], []
    for r, h in zip(real, rhy):
        if h["later"] != "":
            rl_vals.append(float(h["later"]))
        if hit(r) and h["rhythm"] != "" and h["swapped"] != "":
            rx_vals.append(float(h["rhythm"]))
            rs_vals.append(float(h["swapped"]))
    rhy_only = (sum(rx_vals) / len(rx_vals) - sum(rs_vals) / len(rs_vals)) / (sum(rl_vals) / len(rl_vals) - sum(rs_vals) / len(rs_vals))
    ok_all &= check_close(f"{rec_dir.name}.rhy_only", rhy_only, s_rec["subsets"]["all"]["rhy_only"])
    ok_all &= check_close(f"{rec_dir.name}.rhy_read", len(rx_vals), s_rec["subsets"]["all"]["rhy_read"], 0)

    # Rule of use
    rule_r = [r for r in real if float(r["loud"]) >= 18.0 and int(r["before60"]) == 0]
    other_r = [r for r in real if not (float(r["loud"]) >= 18.0 and int(r["before60"]) == 0)]
    r_rate = sum(hit(r) for r in rule_r) / len(rule_r)
    o_rate = sum(hit(r) for r in other_r) / len(other_r)
    ok_all &= check_close(f"{rec_dir.name}.rule_raw", r_rate, s_rec["subsets"]["rule_all"]["raw"])
    ok_all &= check_close(f"{rec_dir.name}.rule_gap", o_rate - r_rate, s_rec["p2"]["all_gap"])

    # Noise drops
    noisy_flags = [int(e["noisy_s"]) >= 10 for e in beside]
    ok_all &= check_close(f"{rec_dir.name}.after_noise", sum(noisy_flags), s_rec["p4"]["after_noise_n"], 0)

    # Companion vs solo (no-noise) & loudness standardization
    comp_nn = [(r, e) for r, e, nf in zip(real, beside, noisy_flags) if not nf and int(r["listeners"]) > 0]
    solo_nn = [(r, e) for r, e, nf in zip(real, beside, noisy_flags) if not nf and int(r["listeners"]) == 0]
    c_raw = sum(hit(r) for r, _ in comp_nn) / len(comp_nn)
    s_raw = sum(hit(r) for r, _ in solo_nn) / len(solo_nn)
    ok_all &= check_close(f"{rec_dir.name}.comp_solo_raw_diff", c_raw - s_raw, s_rec["p5b"]["raw_diff"])

    num_w, den_w = 0.0, 0
    for lo, hi in [(0, 14), (14, 16), (16, 18), (18, 22), (22, 99)]:
        b1 = [r for r, _ in comp_nn if lo <= float(r["loud"]) < hi]
        b0 = [r for r, _ in solo_nn if lo <= float(r["loud"]) < hi]
        if b1 and b0:
            d_bin = sum(hit(r) for r in b1) / len(b1) - sum(hit(r) for r in b0) / len(b0)
            num_w += d_bin * len(b1)
            den_w += len(b1)
    ok_all &= check_close(f"{rec_dir.name}.loud_std_diff", num_w / den_w, s_rec["p5b"]["loud_std_diff"])

    # Clean calibration 5.8 dB
    p58 = [r for r in planted if r["level"] == "5.8"]
    ok_all &= check_close(f"{rec_dir.name}.cal_5.8", sum(hit(r) for r in p58) / len(p58), s_rec["calibration"]["5.8"]["rate"])

    # Paired angular masking 15 vs 90 at 5.8 dB
    if mask:
        by_h = collections.defaultdict(dict)
        for r in mask:
            by_h[int(r["host"])][(int(r["delta"]), r["level"])] = int(r["found"])
        for delta in (15, 20, 30, 60):
            diffs = [d[(delta, "5.8")] - d[(90, "5.8")] for d in by_h.values() if (delta, "5.8") in d and (90, "5.8") in d]
            ok_all &= check_close(f"{rec_dir.name}.mask_{delta}_vs_90_5.8", sum(diffs) / len(diffs), s_rec["p5a"]["paired"]["5.8"][f"{delta}_vs_90"]["diff"])
            ok_all &= check_close(f"{rec_dir.name}.mask_{delta}_vs_90_n", len(diffs), s_rec["p5a"]["paired"]["5.8"][f"{delta}_vs_90"]["n_pairs"], 0)

    return ok_all


def main():
    res_root = pathlib.Path(sys.argv[1])
    summary = json.loads((res_root / "summary.json").read_text())
    passed = True
    for name, s_rec in summary.items():
        ok = recount_one(res_root / name, s_rec)
        print(f"Recount {name}: {'PASS' if ok else 'FAIL'}")
        passed &= ok
    if not passed:
        sys.exit(1)
    print("ALL RECOUNTS PASSED EXACTLY (tol=1e-9)")


if __name__ == "__main__":
    main()
