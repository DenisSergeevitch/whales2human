"""Independent recount of the calf-listener depth test. Shares no function with score.py.

    python3 -I experiments/calf-listener-depth/recount.py S19A_CSV S06_DIR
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
    "sw16_133a": ("sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw16_133b": ("sw16_133bprh13.mat", "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}
ADULT = "sw16_133a"
CALF = "sw16_133b"
OFFSET = -109.238
SLACK = 0.2


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
    bag = {ADULT: [], CALF: []}
    names = {"sw133a": ADULT, "sw133b": CALF}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = names.get(row["Tag"])
            if tag is None:
                continue
            n = int(float(row["nClicks"]))
            gaps = [float(row["ICI%d" % k]) for k in range(1, min(n - 1, 40) + 1)]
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
    for tag, (name, want) in FILES.items():
        path = Path(folder) / name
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
    last = series[tag][2]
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


def copied(coda, add, other):
    start, end, n, gaps, focal = coda
    mapped = start + add
    for row in other:
        if row[2] != n or len(row[3]) != len(gaps):
            continue
        if max(abs(x - y) for x, y in zip(gaps, row[3])) > 0.002:
            continue
        if abs(row[0] - mapped) <= 2.0:
            return True
    return False


def judge(coda, add, wear, series, other, tally, counts):
    start, end, n, gaps, focal = coda
    if tally:
        counts["focal"] += 1
    if copied(coda, add, other):
        if tally:
            counts["double"] += 1
        return None
    t0 = start + add
    t1 = end + add
    last = series[CALF][2]
    if not (0 <= t0 <= last and 0 <= t1 <= last):
        if tally:
            counts["unmapped"] += 1
        return None
    if tally:
        counts["mapped"] += 1
    tc, tl = end, t1
    if not (on_whale(wear, ADULT, tc) and on_whale(wear, CALF, tl)):
        if tally:
            counts["wear"] += 1
        return None
    if not (window_ok(series, ADULT, tc - 90, tc + 60) and window_ok(series, CALF, tl - 90, tl + 60)):
        if tally:
            counts["cover"] += 1
        return None
    if tally:
        counts["worn"] += 1
    if not (window_ok(series, ADULT, tc - 30, tc + 60) and window_ok(series, CALF, tl - 30, tl + 60)):
        if tally:
            counts["depth"] += 1
        return None
    dc = depth_at(series, ADULT, tc)
    dl = depth_at(series, CALF, tl)
    if not (math.isfinite(dc) and math.isfinite(dl)):
        if tally:
            counts["depth"] += 1
        return None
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
    after = depth_at(series, CALF, tl + 60)
    before = depth_at(series, CALF, tl - 60)
    if not (math.isfinite(after) and math.isfinite(before)):
        if tally:
            counts["follow"] += 1
        return None
    towards = (1.0 if dc > dl else -1.0) * (after - dl)
    placebo = (1.0 if dc > before else -1.0) * (dl - before)
    return dict(excess=towards - placebo, towards=towards, placebo=placebo, t_l=tl, gap=abs(dc - dl))


def collect(bag, add, wear, series, moved=None, tally=False):
    scored = []
    counts = {k: 0 for k in (
        "focal", "double", "unmapped", "mapped", "wear", "cover",
        "worn", "depth", "shallow", "deep", "gap", "gap_pass", "follow",
    )}
    rows = [r for r in bag[ADULT] if r[4]]
    use = rows if moved is None else moved
    on_c, off_c = wear[ADULT]
    on_l, off_l = wear[CALF]
    last_c, last_l = series[ADULT][2], series[CALF][2]
    start_l = max(on_l, 0.0, on_c + add, add)
    end_l = min(off_l, last_l, off_c + add, last_c + add)
    c0, c1 = start_l - add, end_l - add
    if c1 < c0:
        c0, c1 = c1, c0
    for coda in use:
        if moved is not None and not (c0 <= coda[0] <= c1):
            continue
        hit = judge(coda, add, wear, series, bag[CALF], tally, counts)
        if hit:
            scored.append(hit)
    return scored, counts, (c0, c1), rows


def verdict(scored, primary):
    if len(scored) < 20:
        return "inconclusive"
    if primary <= 0:
        return "failed"
    return "inconclusive"


def main():
    csv_path, s06_dir = sys.argv[1], sys.argv[2]
    wear = read_wear()
    series = read_depth(s06_dir)
    bag = read_codas(csv_path)
    scored, counts, overlap, rows = collect(bag, OFFSET, wear, series, tally=True)
    print(
        "2016-05-12 %s->%s: Focal %d, double %d, mapped %d, worn %d, deep %d, gap-pass %d, scored %d"
        % (ADULT, CALF, counts["focal"], counts["double"], counts["mapped"],
           counts["worn"], counts["deep"], counts["gap_pass"], len(scored))
    )
    if not scored:
        print("primary undefined")
        print("shift p undefined")
        print("VERDICT inconclusive")
    else:
        primary = sum(r["excess"] for r in scored) / len(scored)
        towards = sum(r["towards"] for r in scored) / len(scored)
        placebo = sum(r["placebo"] for r in scored) / len(scored)
        print("mean excess %.6f" % primary)
        print("mean towards %.6f" % towards)
        print("mean placebo %.6f" % placebo)
        print("primary %.6f" % primary)
        rng = np.random.default_rng(20261227)
        beat = 0
        empty = 0
        c0, c1 = overlap
        length = c1 - c0
        for _ in range(999):
            u = float(rng.uniform(0.0, length)) if length > 0 else 0.0
            rebuilt = []
            for start, end, n, gaps, focal in rows:
                dur = end - start
                if length > 0 and c0 <= start <= c1:
                    start = c0 + ((start - c0 + u) % length)
                rebuilt.append((start, start + dur, n, gaps, focal))
            shifted, _, _, _ = collect(bag, OFFSET, wear, series, moved=rebuilt, tally=False)
            if not shifted:
                empty += 1
                continue
            stat = sum(r["excess"] for r in shifted) / len(shifted)
            if stat >= primary:
                beat += 1
        p = (1 + beat) / 1000
        print("shift p %.4f empty_shifts %d" % (p, empty))
        print("VERDICT", verdict(scored, primary))
    for sign in (-1.0, 1.0):
        moved, _, _, _ = collect(bag, OFFSET + sign * SLACK, wear, series, tally=False)
        print("clock move %+0.0f bound: scored %d" % (sign, len(moved)))


if __name__ == "__main__":
    main()
