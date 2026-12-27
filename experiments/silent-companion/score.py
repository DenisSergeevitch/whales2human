"""Score the frozen silent-companion plan.

Usage:
  python3 -I experiments/silent-companion/score.py S19A.csv S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_SHA = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
TAG_MAP = {
    "sw119a": "sw14_119a",
    "sw119b": "sw14_119b",
    "sw078a": "sw15_078a",
    "sw078c": "sw15_078c",
    "sw090a": "sw15_090a",
    "sw090b": "sw15_090b",
    "sw091a": "sw15_091a",
    "sw091b": "sw15_091b",
}
PAIRS = (
    ("2014-04-29", "sw14_119a", "sw14_119b", -1870.161),
    ("2015-03-19", "sw15_078a", "sw15_078c", -2466.838),
    ("2015-03-31", "sw15_090a", "sw15_090b", -1449.715),
    ("2015-04-01", "sw15_091a", "sw15_091b", -2000.202),
)
ON = {
    "sw14_119a": (697.0, 33363.0),
    "sw14_119b": (0.0, 31572.0),
    "sw15_078a": (0.0, 35538.0),
    "sw15_078c": (0.0, 36143.0),
    "sw15_090a": (0.0, 36851.0),
    "sw15_090b": (0.0, 32423.0),
    "sw15_091a": (0.0, 31504.0),
    "sw15_091b": (5373.0, 29500.0),
}
FLAGS = {"sw15_078a": 35600.0, "sw15_090b": 32485.0, "sw14_119a": 33470.0, "sw14_119b": 31620.0}
SEED = 20261223
N_SHIFT = 999


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cuts(tag):
    lo, hi = ON[tag]
    if tag in FLAGS:
        hi = min(hi, FLAGS[tag] - 30.0)
    if tag == "sw15_078c":
        hi = min(hi, 16346.0)
    return lo, hi


def load_depth(folder, tag):
    path = Path(folder) / f"{tag}prh10.mat"
    if digest(path) != S06_SHA[tag]:
        raise SystemExit(f"hash mismatch {path.name}")
    raw = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    fs = float(np.asarray(raw["fs"]).reshape(-1)[0])
    if fs != 10.0:
        raise SystemExit(f"{tag}: expected 10 Hz")
    depth = np.maximum(np.asarray(raw["p"], dtype=float).reshape(-1), 0.0)
    if not np.isfinite(depth).all():
        raise SystemExit(f"{tag}: non-finite pressure")
    return depth


def depth_at(depth, t):
    i = math.floor(t * 10.0)
    if i < 0 or i >= len(depth):
        return None
    return float(depth[i])


def as_float(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def load_codas(path):
    if digest(path) != S19A_SHA:
        raise SystemExit("S19A hash mismatch")
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for n, row in enumerate(csv.DictReader(fh), start=2):
            tag = TAG_MAP.get(row["Tag"].strip())
            if tag is None:
                continue
            n_clicks = as_float(row["nClicks"])
            start = as_float(row["TsTo"])
            if n_clicks is None or start is None or n_clicks < 3:
                continue
            n_clicks = int(n_clicks)
            icis = []
            missing = False
            for k in range(1, n_clicks):
                gap = as_float(row.get(f"ICI{k}", ""))
                if gap is None:
                    missing = True
                    break
                icis.append(gap)
            if missing:
                continue
            rows.append(
                {
                    "row": n,
                    "tag": tag,
                    "start": start,
                    "end": start + sum(icis),
                    "n": n_clicks,
                    "ici": tuple(icis),
                    "focal": row["Focal"].strip(),
                }
            )
    return rows


def map_time(t, src, dst, pair):
    _date, x, y, offset = pair
    if src == x and dst == y:
        return t + offset
    if src == y and dst == x:
        return t - offset
    raise ValueError(f"{src} and {dst} are not the pair")


def mark_disputed(codas, pair):
    _date, x, y, _offset = pair
    left = [c for c in codas if c["tag"] == x and c["focal"] in ("1", "1.0")]
    right = [c for c in codas if c["tag"] == y and c["focal"] in ("1", "1.0")]
    disputed = set()
    for a in left:
        for b in right:
            if a["n"] != b["n"]:
                continue
            if any(abs(u - v) > 0.002 for u, v in zip(a["ici"], b["ici"])):
                continue
            if abs(a["start"] - map_time(b["start"], y, x, pair)) <= 1.0:
                disputed.add(a["row"])
                disputed.add(b["row"])
    for c in codas:
        c["disputed"] = c["row"] in disputed
    return disputed


def covered(tag, t0, t1):
    lo, hi = cuts(tag)
    return t0 >= lo - 1e-9 and t1 <= hi + 1e-9


def silent(listener_codas, t):
    for c in listener_codas:
        if t - 300.0 < c["end"] <= t and (c["focal"] in ("1", "1.0") or c["focal"] == ""):
            return False
    return True


def shallow_coverage(depth, t):
    k = 0
    while True:
        ts = t - 300.0 + k
        if ts > t + 1e-9:
            return True
        z = depth_at(depth, ts)
        if z is None or z < 2.0:
            return False
        k += 1


def state_ok(depth, tag, t, listener_codas):
    if not covered(tag, t - 300.0, t + 60.0):
        return False
    z = depth_at(depth, t)
    z_prev = depth_at(depth, t - 10.0)
    z_end = depth_at(depth, t + 60.0)
    if z is None or z_prev is None or z_end is None:
        return False
    if not (2.0 <= z <= 10.0):
        return False
    if not shallow_coverage(depth, t):
        return False
    if z - z_prev >= 3.0:
        return False
    return silent(listener_codas, t)


def reached_30(depth, t):
    i0 = math.floor(t * 10.0) + 1
    i1 = math.floor((t + 60.0) * 10.0)
    if i0 < 1 or i1 >= len(depth):
        return None
    return bool(np.any(depth[i0 : i1 + 1] >= 30.0))


def since_deep(depth, tag, t):
    lo, _hi = cuts(tag)
    i = math.floor(t * 10.0)
    stop = max(0, math.ceil(lo * 10.0))
    while i >= stop:
        if depth[i] >= 10.0:
            return min(3600.0, t - i / 10.0)
        i -= 1
    return min(3600.0, max(0.0, t - lo))


def shifted_end(end, tag, shift):
    if not shift:
        return end
    lo, hi = cuts(tag)
    span = hi - lo
    if span <= 600.0:
        return None
    return lo + ((end - lo + shift) % span)


def companion_ends(codas, companion, listener, pair, shift):
    ends = []
    for c in codas:
        if c["tag"] != companion or c["focal"] not in ("1", "1.0") or c["disputed"]:
            continue
        end = shifted_end(c["end"], companion, shift)
        if end is None:
            continue
        ends.append(map_time(end, companion, listener, pair))
    ends.sort()
    return ends


def cue_in_window(ends, t, window):
    i = int(np.searchsorted(ends, t - window, side="right"))
    return i < len(ends) and ends[i] <= t + 1e-9


def companion_covered(pair, listener, companion, t):
    tc = map_time(t, listener, companion, pair)
    return covered(companion, tc - 300.0, tc + 60.0)


def collect_pair(codas, depths, pair, shifts=None):
    date, x, y, _offset = pair
    by_tag = {tag: [c for c in codas if c["tag"] == tag] for tag in (x, y)}
    cues = []
    excl = {"focal_rows": 0, "disputed": 0, "spacing": 0, "ineligible": 0, "unmatched": 0}
    for listener, companion in ((x, y), (y, x)):
        shift = 0.0 if not shifts else shifts.get(companion, 0.0)
        ends = companion_ends(codas, companion, listener, pair, shift)
        raw = []
        for c in by_tag[companion]:
            if c["focal"] not in ("1", "1.0"):
                continue
            excl["focal_rows"] += 1
            if c["disputed"]:
                excl["disputed"] += 1
                continue
            end = shifted_end(c["end"], companion, shift)
            if end is None:
                continue
            raw.append((map_time(end, companion, listener, pair), c["row"]))
        raw.sort()
        last = -1e18
        for t, row in raw:
            if not companion_covered(pair, listener, companion, t):
                excl["ineligible"] += 1
                continue
            if not state_ok(depths[listener], listener, t, by_tag[listener]):
                excl["ineligible"] += 1
                continue
            outcome = reached_30(depths[listener], t)
            if outcome is None:
                excl["ineligible"] += 1
                continue
            if t - last < 60.0:
                excl["spacing"] += 1
                continue
            last = t
            cues.append(
                {
                    "date": date,
                    "listener": listener,
                    "companion": companion,
                    "t": t,
                    "row": row,
                    "depth": depth_at(depths[listener], t),
                    "since": since_deep(depths[listener], listener, t),
                    "y": int(outcome),
                    "ends": ends,
                    "comp_depth": depth_at(depths[companion], map_time(t, listener, companion, pair)),
                }
            )
    matched, controls = [], []
    cue_times = {}
    for cue in cues:
        cue_times.setdefault(cue["listener"], []).append(cue["t"])
    for cue in cues:
        listener = cue["listener"]
        companion = cue["companion"]
        lo, hi = cuts(listener)
        cands = []
        t = math.ceil((lo + 300.0) / 10.0) * 10.0
        while t + 60.0 <= hi + 1e-9:
            near_cue = any(abs(t - ct) < 120.0 for ct in cue_times[listener])
            if (
                not near_cue
                and not cue_in_window(cue["ends"], t, 60.0)
                and companion_covered(pair, listener, companion, t)
                and state_ok(depths[listener], listener, t, by_tag[listener])
            ):
                z = depth_at(depths[listener], t)
                since = since_deep(depths[listener], listener, t)
                if abs(z - cue["depth"]) <= 1.0 and abs(since - cue["since"]) <= 60.0:
                    outcome = reached_30(depths[listener], t)
                    if outcome is not None:
                        cands.append((abs(t - cue["t"]), t, int(outcome)))
            t += 10.0
        cands.sort()
        chosen = cands[:5]
        if not chosen:
            excl["unmatched"] += 1
            continue
        matched.append(cue)
        for _dt, tc, outcome in chosen:
            controls.append({"date": date, "listener": listener, "t": tc, "y": outcome, "cue_t": cue["t"]})
    return cues, matched, controls, excl


def score_dates(matched, controls):
    detail = []
    parts = []
    for date in sorted({c["date"] for c in matched} | {c["date"] for c in controls}):
        mc = [c for c in matched if c["date"] == date]
        cc = [c for c in controls if c["date"] == date]
        if not mc or not cc:
            continue
        cue_rate = sum(c["y"] for c in mc) / len(mc)
        ctl_rate = sum(c["y"] for c in cc) / len(cc)
        parts.append(ctl_rate - cue_rate)
        detail.append((date, len(mc), sum(c["y"] for c in mc), len(cc), sum(c["y"] for c in cc), ctl_rate - cue_rate))
    d = float(sum(parts) / len(parts)) if parts else 0.0
    return d, detail


def run(s19a, s06_dir, do_shifts=True):
    base = load_codas(s19a)
    depths = {tag: load_depth(s06_dir, tag) for tag in S06_SHA}
    marked = []
    disputed_n = 0
    for pair in PAIRS:
        pair_codas = [dict(c) for c in base if c["tag"] in (pair[1], pair[2])]
        disputed_n += len(mark_disputed(pair_codas, pair))
        marked.extend(pair_codas)
    cues, matched, controls, exclusions = [], [], [], []
    for pair in PAIRS:
        pair_codas = [c for c in marked if c["tag"] in (pair[1], pair[2])]
        c, m, k, ex = collect_pair(pair_codas, depths, pair)
        cues.extend(c)
        matched.extend(m)
        controls.extend(k)
        exclusions.append((pair[0], ex, len(c), len(m)))
    d, detail = score_dates(matched, controls)
    counts = {}
    for c in matched:
        counts[c["date"]] = counts.get(c["date"], 0) + 1
    largest = max(counts, key=lambda key: (counts[key], key)) if counts else None
    d_drop, _ = score_dates(
        [c for c in matched if c["date"] != largest],
        [c for c in controls if c["date"] != largest],
    )
    lower = sum(1 for row in detail if (row[2] / row[1]) < (row[4] / row[3]))
    p = None
    if do_shifts:
        rng = np.random.default_rng(SEED)
        tags = sorted({tag for pair in PAIRS for tag in pair[1:3]})
        beat = 0
        for _ in range(N_SHIFT):
            shifts = {}
            for tag in tags:
                lo, hi = cuts(tag)
                span = hi - lo
                shifts[tag] = float(rng.uniform(300.0, span - 300.0)) if span > 600.0 else 0.0
            m2, c2 = [], []
            for pair in PAIRS:
                pair_codas = [c for c in marked if c["tag"] in (pair[1], pair[2])]
                _c, mm, kk, _ex = collect_pair(pair_codas, depths, pair, shifts)
                m2.extend(mm)
                c2.extend(kk)
            d_shift, detail_shift = score_dates(m2, c2)
            if len(m2) < 20 or len(detail_shift) < 3:
                d_shift = 0.0
            if d_shift >= d:
                beat += 1
        p = (1 + beat) / 1000.0
    support = len(matched) >= 20 and len(detail) >= 3 and len(controls) >= 30
    if not support:
        label = "inconclusive"
    elif d >= 0.05 and p is not None and p <= 0.05 and d_drop > 0 and lower >= 3:
        label = "stay supported"
    else:
        label = "failed"
    return {
        "eligible": len(cues),
        "matched": matched,
        "controls": controls,
        "D": d,
        "detail": detail,
        "largest": largest,
        "D_drop": d_drop,
        "lower": lower,
        "p": p,
        "verdict": label,
        "exclusions": exclusions,
        "disputed_rows": disputed_n,
        "depths": depths,
        "marked": marked,
    }


def movement_baseline(result):
    depths = result["depths"]
    rows = []
    for kind, items in (("cue", result["matched"]), ("control", result["controls"])):
        for item in items:
            z = depth_at(depths[item["listener"]], item["t"])
            z0 = depth_at(depths[item["listener"]], item["t"] - 10.0)
            moving = z is not None and z0 is not None and (z - z0) >= 1.0
            rows.append((kind, moving, item["y"]))
    def rate(kind, moving):
        sel = [y for k, m, y in rows if k == kind and m == moving]
        return (sum(sel), len(sel))
    return {f"{kind}_{'moving' if moving else 'still'}": rate(kind, moving) for kind in ("cue", "control") for moving in (False, True)}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: score.py S19A.csv S06_DIR")
    result = run(sys.argv[1], sys.argv[2], do_shifts=True)
    matched, controls = result["matched"], result["controls"]
    print(f"eligible cues {result['eligible']}")
    print(f"matched cues {len(matched)} departures {sum(c['y'] for c in matched)}")
    print(f"control uses {len(controls)} departures {sum(c['y'] for c in controls)}")
    print(f"disputed focal rows {result['disputed_rows']}")
    print(f"D {result['D']:.6f}")
    for date, n_c, y_c, n_k, y_k, diff in result["detail"]:
        print(f"  {date}: cues {y_c}/{n_c} controls {y_k}/{n_k} D {diff:.6f}")
    print(f"largest date {result['largest']} D without it {result['D_drop']:.6f}")
    print(f"dates with lower cue rate {result['lower']}")
    print(f"p {result['p']:.4f}")
    print(f"verdict {result['verdict']}")
    base = movement_baseline(result)
    for key, (yes, n) in base.items():
        print(f"movement {key}: {yes}/{n}")
    for date, ex, n_cues, n_matched in result["exclusions"]:
        print(f"exclusions {date}: {ex} eligible {n_cues} matched {n_matched}")
    print("matched cue list")
    for c in matched:
        print(f"  {c['date']} {c['listener']} t={c['t']:.3f} row={c['row']} depth={c['depth']:.2f} y={c['y']}")


if __name__ == "__main__":
    main()
