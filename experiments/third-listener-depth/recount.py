"""Independent recount of the third-listener depth test. Shares no function with score.py.

    python3 -I experiments/third-listener-depth/recount.py S19A_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

HASH_CSV = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HASH_WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FILES = {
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
MAP = {
    "sw061a": "sw15_061a", "sw061b": "sw15_061b", "sw061c": "sw15_061c",
    "sw078a": "sw15_078a", "sw078b": "sw15_078b", "sw078c": "sw15_078c",
    "sw090a": "sw15_090a", "sw090b": "sw15_090b", "sw090c": "sw15_090c",
}
DAYS = {
    "2015-03-02": ("sw15_061a", "sw15_061b", "sw15_061c"),
    "2015-03-19": ("sw15_078a", "sw15_078b", "sw15_078c"),
    "2015-03-31": ("sw15_090a", "sw15_090b", "sw15_090c"),
}
# listener_time = caller_time + offset
JOBS = (
    ("2015-03-02", "sw15_061b", "sw15_061a", 4986.0, 5.0),
    ("2015-03-02", "sw15_061b", "sw15_061c", -3833.84, 2.0),
    ("2015-03-19", "sw15_078a", "sw15_078b", -1224.22, 5.0),
    ("2015-03-19", "sw15_078c", "sw15_078b", 1242.6144, 1.0),
    ("2015-03-31", "sw15_090a", "sw15_090c", -4789.0, 5.0),
    ("2015-03-31", "sw15_090b", "sw15_090c", -3340.0, 5.0),
)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clocks(delta_sign=0.0):
    table = {}
    for date, caller, listener, offset, bound in JOBS:
        table[(caller, listener)] = offset + delta_sign * bound
        table[(listener, caller)] = -(offset + delta_sign * bound)
    table[("sw15_078c", "sw15_078a")] = 2466.838
    table[("sw15_078a", "sw15_078c")] = -2466.838
    table[("sw15_090b", "sw15_090a")] = 1449.715
    table[("sw15_090a", "sw15_090b")] = -1449.715
    # 078a/b and 078b/c imply 078a/c; keep published 078a/c for credit checks
    table[("sw15_078a", "sw15_078b")] = -1224.22 + delta_sign * 5.0
    table[("sw15_078b", "sw15_078a")] = 1224.22 - delta_sign * 5.0
    table[("sw15_078c", "sw15_078b")] = 1242.6144 + delta_sign * 1.0
    table[("sw15_078b", "sw15_078c")] = -(1242.6144 + delta_sign * 1.0)
    return table


def convert(t, src, dst, table):
    if src == dst:
        return t
    if (src, dst) in table:
        return t + table[(src, dst)]
    day = next(tags for tags in DAYS.values() if src in tags and dst in tags)
    for mid in day:
        if mid != src and mid != dst and (src, mid) in table and (mid, dst) in table:
            return t + table[(src, mid)] + table[(mid, dst)]
    raise RuntimeError((src, dst))


def read_wear():
    path = ROOT / "experiments" / "behaviour-labels" / "deployments.csv"
    assert digest(path) == HASH_WEAR
    out = {}
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            out[row["tag"]] = (float(row["on_whale_s"]), float(row["off_whale_s"]))
    return out


def read_codas(path):
    assert digest(path) == HASH_CSV
    bag = {tag: [] for tag in FILES}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = MAP.get(row["Tag"])
            if tag is None:
                continue
            n = int(float(row["nClicks"]))
            gaps = []
            for k in range(1, min(n - 1, 40) + 1):
                gaps.append(float(row["ICI%d" % k]))
            if n < 2 or not gaps or min(gaps) <= 0:
                continue
            start = float(row["TsTo"])
            try:
                dur = float(row["Duration"])
            except (TypeError, ValueError):
                dur = float("nan")
            end = start + dur if dur == dur and dur > 0 else start + sum(gaps)
            focal = str(row["Focal"]).strip() in ("1", "1.0")
            bag[tag].append((start, end, n, tuple(gaps), focal))
    for tag in bag:
        bag[tag].sort()
    return bag


def read_depth(folder):
    series = {}
    for tag, want in FILES.items():
        path = Path(folder) / (tag + "prh10.mat")
        assert digest(path) == want
        mat = s06.loadmat(str(path), variable_names=["p", "fs"])
        p = np.array(mat["p"], float).reshape(-1)
        fs = float(np.array(mat["fs"]).reshape(-1)[0])
        series[tag] = (p, fs, (len(p) - 1) / fs)
    return series


def depth_at(series, tag, t):
    p, fs, last = series[tag]
    i = int(round(t * fs))
    if i < 0 or i >= len(p):
        return float("nan")
    return float(p[i])


def window_ok(series, tag, t0, t1):
    p, fs, last = series[tag]
    if t0 < 0 or t1 > last:
        return False
    k = math.ceil(t0 - 1e-12)
    last_k = math.floor(t1 + 1e-12)
    while k <= last_k:
        if not math.isfinite(depth_at(series, tag, float(k))):
            return False
        k += 1
    return True


def on_whale(wear, tag, t):
    a, b = wear[tag]
    return a <= t < b


def copied(coda, caller, date, table, bag):
    start, end, n, gaps, focal = coda
    for other in DAYS[date]:
        if other == caller:
            continue
        mapped = convert(start, caller, other, table)
        for row in bag[other]:
            if not row[4] or row[2] != n or len(row[3]) != len(gaps):
                continue
            if max(abs(x - y) for x, y in zip(gaps, row[3])) > 0.002:
                continue
            if abs(row[0] - mapped) <= 2.0:
                return True
    return False


def judge(coda, date, caller, listener, table, wear, series, bag, tally, counts):
    start, end, n, gaps, focal = coda
    if tally:
        counts["focal"] += 1
    if copied(coda, caller, date, table, bag):
        if tally:
            counts["double"] += 1
        return None
    t0 = convert(start, caller, listener, table)
    t1 = convert(end, caller, listener, table)
    last = series[listener][2]
    if not (0 <= t0 <= last and 0 <= t1 <= last):
        if tally:
            counts["unmapped"] += 1
        return None
    if tally:
        counts["mapped"] += 1
    tc, tl = end, t1
    if not (on_whale(wear, caller, tc) and on_whale(wear, listener, tl)):
        if tally:
            counts["wear"] += 1
        return None
    if not (window_ok(series, caller, tc - 90, tc + 60) and window_ok(series, listener, tl - 90, tl + 60)):
        if tally:
            counts["cover"] += 1
        return None
    if caller == "sw15_078c" and tc + 60 > 16346:
        if tally:
            counts["skip"] += 1
        return None
    if listener == "sw15_078c" and tl + 60 > 16346:
        if tally:
            counts["skip"] += 1
        return None
    if tally:
        counts["worn"] += 1
    if not (window_ok(series, caller, tc - 30, tc + 60) and window_ok(series, listener, tl - 30, tl + 60)):
        if tally:
            counts["depth"] += 1
        return None
    dc = depth_at(series, caller, tc)
    dl = depth_at(series, listener, tl)
    if dc < 5 or dl < 5:
        if tally:
            counts["shallow"] += 1
        return None
    if tally:
        counts["deep"] += 1
    if abs(dc - dl) < 10:
        if tally:
            counts["gap"] += 1
        return None
    if tally:
        counts["gap_pass"] += 1
    after = depth_at(series, listener, tl + 60)
    before = depth_at(series, listener, tl - 60)
    if not (math.isfinite(after) and math.isfinite(before) and math.isfinite(dc) and math.isfinite(dl)):
        if tally:
            counts["follow"] += 1
        return None
    towards = (1.0 if dc > dl else -1.0) * (after - dl)
    placebo = (1.0 if dc > before else -1.0) * (dl - before)
    return dict(date=date, listener=listener, excess=towards - placebo, towards=towards, placebo=placebo)


def collect(csv_path, s06_dir, table, moved=None, tally=False, cache=None):
    if cache is None:
        wear = read_wear()
        series = read_depth(s06_dir)
        bag = read_codas(csv_path)
    else:
        wear, series, bag = cache
    scored = []
    counts = {k: 0 for k in ("focal", "double", "unmapped", "mapped", "wear", "cover", "skip", "worn", "depth", "shallow", "deep", "gap", "gap_pass", "follow")}
    for date, caller, listener, offset, bound in JOBS:
        local = {k: 0 for k in counts}
        local_scored = []
        rows = [r for r in bag[caller] if r[4]]
        use = rows
        if moved is not None:
            use = moved[(caller, listener)]
        for coda in use:
            hit = judge(coda, date, caller, listener, table, wear, series, bag, tally, local if tally else counts)
            if hit:
                local_scored.append(hit)
        if tally:
            print(
                "%s %s->%s: Focal %d, double %d, mapped %d, worn %d, deep %d, gap-pass %d, scored %d"
                % (date, caller, listener, local["focal"], local["double"], local["mapped"],
                   local["worn"], local["deep"], local["gap_pass"], len(local_scored))
            )
            for k in counts:
                counts[k] += local[k]
        scored.extend(local_scored)
    return scored, counts, wear, series, bag


def overlap_caller(caller, listener, table, wear, series):
    add = table[(caller, listener)]
    on_c, off_c = wear[caller]
    on_l, off_l = wear[listener]
    last_c, last_l = series[caller][2], series[listener][2]
    start_l = max(on_l, 0.0, on_c + add, add)
    end_l = min(off_l, last_l, off_c + add, last_c + add)
    if caller == "sw15_078c":
        end_l = min(end_l, 16346.0 + add)
    return start_l - add, end_l - add


def mean_dates(scored, key):
    groups = {}
    for row in scored:
        groups.setdefault(row["date"], []).append(row[key])
    return {d: sum(v) / len(v) for d, v in groups.items()}


def verdict(scored, primary, p):
    dates = sorted(set(r["date"] for r in scored))
    listeners = sorted(set(r["listener"] for r in scored))
    if len(scored) < 20 or len(dates) < 3 or len(listeners) < 3:
        return "inconclusive"
    excess = mean_dates(scored, "excess")
    towards = mean_dates(scored, "towards")
    placebo = mean_dates(scored, "placebo")
    loo = []
    for drop in dates:
        kept = [excess[d] for d in dates if d != drop]
        loo.append(sum(kept) / len(kept))
    dominant = max(dates, key=lambda d: sum(1 for r in scored if r["date"] == d))
    without = sum(excess[d] for d in dates if d != dominant) / (len(dates) - 1)
    if (primary > 0 and p <= 0.05 and all(excess[d] > 0 for d in dates) and without > 0
            and (sum(placebo.values()) / len(placebo)) < (sum(towards.values()) / len(towards))):
        return "exploratory support"
    if primary <= 0 or max(loo) < 5.0:
        return "failed"
    return "inconclusive"


def main():
    csv_path, s06_dir = sys.argv[1], sys.argv[2]
    table = clocks(0.0)
    scored, counts, wear, series, bag = collect(csv_path, s06_dir, table, tally=True)
    cache = (wear, series, bag)
    print(
        "total Focal %d, double %d, mapped %d, worn %d, deep %d, gap-pass %d, scored %d"
        % (counts["focal"], counts["double"], counts["mapped"], counts["worn"],
           counts["deep"], counts["gap_pass"], len(scored))
    )
    if not scored:
        print("primary undefined")
        print("shift p undefined")
        print("VERDICT inconclusive")
    else:
        excess = mean_dates(scored, "excess")
        towards = mean_dates(scored, "towards")
        placebo = mean_dates(scored, "placebo")
        primary = sum(excess.values()) / len(excess)
        print("date means excess", {d: round(excess[d], 4) for d in sorted(excess)})
        print("date means towards", {d: round(towards[d], 4) for d in sorted(towards)})
        print("date means placebo", {d: round(placebo[d], 4) for d in sorted(placebo)})
        print("primary %.6f" % primary)
        rng = np.random.default_rng(20261227)
        beat = 0
        empty = 0
        for _ in range(999):
            moved = {}
            for date, caller, listener, offset, bound in JOBS:
                rows = [r for r in bag[caller] if r[4]]
                c0, c1 = overlap_caller(caller, listener, table, wear, series)
                length = c1 - c0
                u = float(rng.uniform(0.0, length)) if length > 0 else 0.0
                rebuilt = []
                for start, end, n, gaps, focal in rows:
                    dur = end - start
                    if length > 0 and c0 <= start <= c1:
                        start = c0 + ((start - c0 + u) % length)
                    rebuilt.append((start, start + dur, n, gaps, focal))
                moved[(caller, listener)] = rebuilt
            shifted_scored, _, _, _, _ = collect(
                csv_path, s06_dir, table, moved=moved, tally=False, cache=cache
            )
            if not shifted_scored:
                empty += 1
                continue
            stat = sum(mean_dates(shifted_scored, "excess").values()) / len(mean_dates(shifted_scored, "excess"))
            if stat >= primary:
                beat += 1
        p = (1 + beat) / 1000
        print("shift p %.4f empty_shifts %d" % (p, empty))
        print("VERDICT", verdict(scored, primary, p))
    for sign in (-1.0, 1.0):
        moved_table = clocks(sign)
        n = 0
        dummy = {k: 0 for k in ("focal", "double", "unmapped", "mapped", "wear", "cover", "skip", "worn", "depth", "shallow", "deep", "gap", "gap_pass", "follow")}
        for date, caller, listener, offset, bound in JOBS:
            for coda in [r for r in bag[caller] if r[4]]:
                if judge(coda, date, caller, listener, moved_table, wear, series, bag, False, dummy):
                    n += 1
        print("clock move %+0.0f bound: scored %d" % (sign, n))


if __name__ == "__main__":
    main()
