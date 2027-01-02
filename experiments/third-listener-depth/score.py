"""Third tagged whale after a companion Focal coda. Plan: plan.md.

    python3 -I experiments/third-listener-depth/score.py S19A_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
S06_HASH = {
    "sw15_061a": "bab1873b7679ae30a1693cae9baa18fa00ce1b7078c7308b2c9b7c402bc7741d",
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_090c": "a28ceb5e6a74977a6224539609979a07b6601ec4ddf6204dbc74b00ec0311da0",
}
S19A_TAG = {
    "sw15_061a": "sw061a", "sw15_061b": "sw061b", "sw15_061c": "sw061c",
    "sw15_078a": "sw078a", "sw15_078b": "sw078b", "sw15_078c": "sw078c",
    "sw15_090a": "sw090a", "sw15_090b": "sw090b", "sw15_090c": "sw090c",
}
DAY_TAGS = {
    "2015-03-02": ["sw15_061a", "sw15_061b", "sw15_061c"],
    "2015-03-19": ["sw15_078a", "sw15_078b", "sw15_078c"],
    "2015-03-31": ["sw15_090a", "sw15_090b", "sw15_090c"],
}
# t_listener = t_caller + add
DIRECTIONS = [
    ("2015-03-02", "sw15_061b", "sw15_061a", 4986.0, 5.0),
    ("2015-03-02", "sw15_061b", "sw15_061c", -3833.84, 2.0),
    ("2015-03-19", "sw15_078a", "sw15_078b", -1224.22, 5.0),
    ("2015-03-19", "sw15_078c", "sw15_078b", 1242.6144, 1.0),
    ("2015-03-31", "sw15_090a", "sw15_090c", -4789.0, 5.0),
    ("2015-03-31", "sw15_090b", "sw15_090c", -3340.0, 5.0),
]
SEED = 20261227
N_SHIFT = 999
SKIP_078C = 16346.0


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_focal(value):
    return str(value).strip() in {"1", "1.0"}


def load_wear():
    path = ROOT / "experiments" / "behaviour-labels" / "deployments.csv"
    assert sha256(path) == DEPLOY_HASH, path
    wear = {}
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            wear[row["tag"]] = (float(row["on_whale_s"]), float(row["off_whale_s"]))
    return wear


def load_codas(path):
    assert sha256(path) == S19A_HASH, path
    rows = defaultdict(list)
    want = {v: k for k, v in S19A_TAG.items()}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = want.get(row["Tag"])
            if tag is None:
                continue
            n = int(float(row["nClicks"]))
            n_ici = min(max(n - 1, 0), 40)
            ici = [float(row[f"ICI{k}"]) for k in range(1, n_ici + 1)]
            if n < 2 or not ici or min(ici) <= 0:
                continue
            start = float(row["TsTo"])
            duration = row.get("Duration", "")
            try:
                dur = float(duration)
            except ValueError:
                dur = float("nan")
            end = start + dur if math.isfinite(dur) and dur > 0 else start + sum(ici)
            rows[tag].append({
                "start": start, "end": end, "dur": end - start,
                "n": n, "ici": ici, "focal": is_focal(row["Focal"]),
            })
    for tag in rows:
        rows[tag].sort(key=lambda c: c["start"])
    return rows


def load_depth(folder):
    out = {}
    for tag, digest in S06_HASH.items():
        path = Path(folder) / f"{tag}prh10.mat"
        assert sha256(path) == digest, path
        mat = s06.loadmat(str(path), variable_names=["p", "fs"])
        p = np.asarray(mat["p"], float).ravel()
        fs = float(np.ravel(mat["fs"])[0])
        out[tag] = {"p": p, "fs": fs, "last": (len(p) - 1) / fs}
    return out


def at(rec, t):
    i = int(round(t * rec["fs"]))
    if 0 <= i < len(rec["p"]):
        return float(rec["p"][i])
    return float("nan")


def map_add(caller, listener, add):
    return add


def to_listener(t, add):
    return t + add


def to_caller(t, add):
    return t - add


def pair_add(a, b, adds):
    """Seconds to add to a time on a to get a time on b."""
    if a == b:
        return 0.0
    key = (a, b)
    if key in adds:
        return adds[key]
    if (b, a) in adds:
        return -adds[(b, a)]
    # chain through the day's first available bridge
    for (x, y), add in list(adds.items()):
        if x == a and (y, b) in adds:
            return add + adds[(y, b)]
        if x == a and (b, y) in adds:
            return add - adds[(b, y)]
        if y == a and (x, b) in adds:
            return -add + adds[(x, b)]
        if y == a and (b, x) in adds:
            return -add - adds[(b, x)]
    raise KeyError((a, b))


def build_adds(delta=None):
    adds = {}
    for date, caller, listener, add, bound in DIRECTIONS:
        use = add if delta is None else add + delta.get((caller, listener), 0.0)
        adds[(caller, listener)] = use
    # helper clocks for double credit, both directions stored by pair_add
    adds[("sw15_078c", "sw15_078a")] = 2466.838
    adds[("sw15_090b", "sw15_090a")] = 1449.715
    return adds


def same_call(a, b):
    return a["n"] == b["n"] and len(a["ici"]) == len(b["ici"]) and max(
        abs(x - y) for x, y in zip(a["ici"], b["ici"])
    ) <= 0.002


def double_credit(coda, caller, date, add_map, codas):
    for other in DAY_TAGS[date]:
        if other == caller or other not in S19A_TAG:
            continue
        mapped = coda["start"] + pair_add(caller, other, add_map)
        for row in codas.get(other, []):
            if row["focal"] and same_call(coda, row) and abs(row["start"] - mapped) <= 2.0:
                return True
    return False


def finite_window(rec, t0, t1):
    k0 = math.ceil(t0 - 1e-12)
    k1 = math.floor(t1 + 1e-12)
    for k in range(k0, k1 + 1):
        if not math.isfinite(at(rec, float(k))):
            return False
    return True


def covers(rec, t0, t1):
    return t0 >= 0.0 and t1 <= rec["last"]


def worn(wear, tag, t):
    on, off = wear[tag]
    return on <= t < off


def skip_078c(tag, t0, t1):
    return tag == "sw15_078c" and t1 > SKIP_078C


def overlap_listener(caller, listener, add, wear, depth):
    c, l = depth[caller], depth[listener]
    on_c, off_c = wear[caller]
    on_l, off_l = wear[listener]
    start = max(on_l, 0.0, to_listener(on_c, add), to_listener(0.0, add))
    end = min(off_l, l["last"], to_listener(off_c, add), to_listener(c["last"], add))
    if listener == "sw15_078c":
        end = min(end, SKIP_078C)
    if caller == "sw15_078c":
        end = min(end, to_listener(SKIP_078C, add))
    return start, end


def eligible_cue(coda, date, caller, listener, add, wear, depth, adds, codas, counts, tally):
    if tally:
        counts["focal"] += 1
    if double_credit(coda, caller, date, adds, codas):
        if tally:
            counts["double"] += 1
        return None
    t_start = to_listener(coda["start"], add)
    t_end = to_listener(coda["end"], add)
    rec_l = depth[listener]
    if not (0.0 <= t_start <= rec_l["last"] and 0.0 <= t_end <= rec_l["last"]):
        if tally:
            counts["unmapped"] += 1
        return None
    if tally:
        counts["mapped"] += 1
    t_c = coda["end"]
    t_l = t_end
    if not (worn(wear, caller, t_c) and worn(wear, listener, t_l)):
        if tally:
            counts["wear"] += 1
        return None
    if not (covers(depth[caller], t_c - 90.0, t_c + 60.0) and covers(rec_l, t_l - 90.0, t_l + 60.0)):
        if tally:
            counts["cover"] += 1
        return None
    if skip_078c(caller, t_c - 90.0, t_c + 60.0) or skip_078c(listener, t_l - 90.0, t_l + 60.0):
        if tally:
            counts["skip"] += 1
        return None
    if tally:
        counts["worn"] += 1
    if not (finite_window(depth[caller], t_c - 30.0, t_c + 60.0) and finite_window(rec_l, t_l - 30.0, t_l + 60.0)):
        if tally:
            counts["depth"] += 1
        return None
    d_c = at(depth[caller], t_c)
    d_l = at(rec_l, t_l)
    if not (math.isfinite(d_c) and math.isfinite(d_l)):
        if tally:
            counts["depth"] += 1
        return None
    if d_c < 5.0 or d_l < 5.0:
        if tally:
            counts["shallow"] += 1
        return None
    if tally:
        counts["deep"] += 1
    gap = abs(d_c - d_l)
    if gap < 10.0:
        if tally:
            counts["gap"] += 1
        return None
    if tally:
        counts["gap_pass"] += 1
    d_l_after = at(rec_l, t_l + 60.0)
    d_l_before = at(rec_l, t_l - 60.0)
    if not (math.isfinite(d_l_after) and math.isfinite(d_l_before)):
        if tally:
            counts["follow"] += 1
        return None
    towards = math.copysign(1.0, d_c - d_l) * (d_l_after - d_l)
    placebo = math.copysign(1.0, d_c - d_l_before) * (d_l - d_l_before)
    return {
        "date": date, "caller": caller, "listener": listener,
        "t_c": t_c, "t_l": t_l, "gap": gap,
        "towards": towards, "placebo": placebo, "excess": towards - placebo,
    }


def score_direction(date, caller, listener, add, wear, depth, adds, codas, starts=None, tally=False):
    counts = defaultdict(int)
    scored = []
    rows = [c for c in codas.get(caller, []) if c["focal"]]
    if starts is None:
        use = rows
    else:
        use = []
        for coda, start in zip(rows, starts):
            moved = dict(coda)
            moved["start"] = start
            moved["end"] = start + coda["dur"]
            use.append(moved)
    ov_l0, ov_l1 = overlap_listener(caller, listener, add, wear, depth)
    ov_c0, ov_c1 = to_caller(ov_l0, add), to_caller(ov_l1, add)
    if ov_c1 < ov_c0:
        ov_c0, ov_c1 = ov_c1, ov_c0
    for coda in use:
        if starts is not None and not (ov_c0 <= coda["start"] <= ov_c1):
            continue
        hit = eligible_cue(coda, date, caller, listener, add, wear, depth, adds, codas, counts, tally)
        if hit:
            scored.append(hit)
    return scored, counts, (ov_c0, ov_c1), rows


def date_means(scored):
    by = defaultdict(list)
    for row in scored:
        by[row["date"]].append(row)
    means = {}
    placebos = {}
    toward = {}
    for date, rows in by.items():
        means[date] = float(np.mean([r["excess"] for r in rows]))
        placebos[date] = float(np.mean([r["placebo"] for r in rows]))
        toward[date] = float(np.mean([r["towards"] for r in rows]))
    return means, toward, placebos


def primary_of(scored):
    if not scored:
        return None
    means, _, _ = date_means(scored)
    return float(np.mean(list(means.values())))


def verdict_of(scored, primary, p):
    n = len(scored)
    dates = sorted({r["date"] for r in scored})
    listeners = sorted({r["listener"] for r in scored})
    if n < 20 or len(dates) < 3 or len(listeners) < 3:
        return "inconclusive"
    means, toward, placebos = date_means(scored)
    loo = []
    for drop in dates:
        kept = [means[d] for d in dates if d != drop]
        loo.append(float(np.mean(kept)) if kept else float("nan"))
    all_pos = all(means[d] > 0 for d in dates)
    dominant = max(dates, key=lambda d: sum(1 for r in scored if r["date"] == d))
    without = float(np.mean([means[d] for d in dates if d != dominant]))
    placebo_mean = float(np.mean(list(placebos.values())))
    towards_mean = float(np.mean(list(toward.values())))
    if primary > 0 and p <= 0.05 and all_pos and without > 0 and placebo_mean < towards_mean:
        return "exploratory support"
    if primary <= 0 or (loo and max(loo) < 5.0):
        return "failed"
    return "inconclusive"


def run(csv_path, s06_dir, delta=None, do_shift=True):
    wear = load_wear()
    depth = load_depth(s06_dir)
    codas = load_codas(csv_path)
    adds = build_adds(delta)
    scored = []
    totals = defaultdict(int)
    direction_rows = []
    for date, caller, listener, add0, bound in DIRECTIONS:
        add = adds[(caller, listener)]
        rows, counts, overlap, focal_rows = score_direction(
            date, caller, listener, add, wear, depth, adds, codas, tally=True
        )
        scored.extend(rows)
        for k, v in counts.items():
            totals[k] += v
        direction_rows.append((date, caller, listener, add, bound, overlap, focal_rows, rows, counts))
        print(
            f"{date} {caller}->{listener}: Focal {counts['focal']}, double {counts['double']}, "
            f"mapped {counts['mapped']}, worn {counts['worn']}, deep {counts['deep']}, "
            f"gap-pass {counts['gap_pass']}, scored {len(rows)}"
        )
    print(
        f"total Focal {totals['focal']}, double {totals['double']}, mapped {totals['mapped']}, "
        f"worn {totals['worn']}, deep {totals['deep']}, gap-pass {totals['gap_pass']}, scored {len(scored)}"
    )
    if not scored:
        print("primary undefined")
        print("shift p undefined")
        print("VERDICT inconclusive")
        return scored, None, None, "inconclusive"
    means, toward, placebos = date_means(scored)
    primary = float(np.mean(list(means.values())))
    print("date means excess", {d: round(means[d], 4) for d in sorted(means)})
    print("date means towards", {d: round(toward[d], 4) for d in sorted(toward)})
    print("date means placebo", {d: round(placebos[d], 4) for d in sorted(placebos)})
    print(f"primary {primary:.6f}")
    p = None
    empty_shifts = 0
    if do_shift:
        rng = np.random.default_rng(SEED)
        beat = 0
        for i in range(N_SHIFT):
            shifted = []
            for date, caller, listener, add0, bound in DIRECTIONS:
                add = adds[(caller, listener)]
                _, _, overlap, focal_rows = score_direction(
                    date, caller, listener, add, wear, depth, adds, codas, tally=False
                )
                ov_c0, ov_c1 = overlap
                length = ov_c1 - ov_c0
                u = float(rng.uniform(0.0, length)) if length > 0 else 0.0
                starts = []
                for coda in focal_rows:
                    if length <= 0 or not (ov_c0 <= coda["start"] <= ov_c1):
                        starts.append(coda["start"])
                        continue
                    starts.append(ov_c0 + ((coda["start"] - ov_c0 + u) % length))
                rows, _, _, _ = score_direction(
                    date, caller, listener, add, wear, depth, adds, codas, starts=starts, tally=False
                )
                shifted.extend(rows)
            stat = primary_of(shifted)
            if stat is None:
                empty_shifts += 1
                continue
            if stat >= primary:
                beat += 1
        p = (1 + beat) / (N_SHIFT + 1)
        print(f"shift p {p:.4f} empty_shifts {empty_shifts}")
    verdict = verdict_of(scored, primary, p if p is not None else 1.0)
    print(f"VERDICT {verdict}")
    return scored, primary, p, verdict


def clock_check(csv_path, s06_dir):
    wear = load_wear()
    depth = load_depth(s06_dir)
    codas = load_codas(csv_path)
    for sign in (-1.0, 1.0):
        delta = {(caller, listener): sign * bound for _, caller, listener, _, bound in DIRECTIONS}
        adds = build_adds(delta)
        n = 0
        for date, caller, listener, add0, bound in DIRECTIONS:
            rows, _, _, _ = score_direction(
                date, caller, listener, adds[(caller, listener)], wear, depth, adds, codas, tally=False
            )
            n += len(rows)
        print(f"clock move {sign:+.0f} bound: scored {n}")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: score.py S19A_CSV S06_DIR")
    run(sys.argv[1], sys.argv[2])
    clock_check(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
