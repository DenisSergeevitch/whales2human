"""After a companion Focal coda, does the listener close the depth gap?

Plan: experiments/companion-coda-depth/plan.md (committed before scoring).

  python3 -I experiments/companion-coda-depth/score.py S19A_CSV S06_DIR
"""
from __future__ import annotations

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

PAIRS = [
    ("sw14_119a", "sw14_119b", -1870.161, "2014-04-29"),
    ("sw15_078a", "sw15_078c", -2466.838, "2015-03-19"),
    ("sw15_090a", "sw15_090b", -1449.715, "2015-03-31"),
    ("sw15_091a", "sw15_091b", -2000.202, "2015-04-01"),
]
TAGMAP = {
    "sw119a": "sw14_119a", "sw119b": "sw14_119b",
    "sw078a": "sw15_078a", "sw078c": "sw15_078c",
    "sw090a": "sw15_090a", "sw090b": "sw15_090b",
    "sw091a": "sw15_091a", "sw091b": "sw15_091b",
}
WEAR = {
    "sw14_119a": (697.0, 33363.0), "sw14_119b": (0.0, 31572.0),
    "sw15_078a": (0.0, 35538.0), "sw15_078c": (0.0, 36143.0),
    "sw15_090a": (0.0, 36851.0), "sw15_090b": (0.0, 32423.0),
    "sw15_091a": (0.0, 31504.0), "sw15_091b": (5373.0, 29500.0),
}
SEED = 20261226
NSHIFT = 999
DEPTH_GATE = 5.0
GAP_MIN = 10.0
GAP_WIDE = 20.0
MATCH_DEPTH = 20.0
MATCH_GAP = 20.0
MATCH_V = 0.10
CTRL_AWAY = 40.0
MIN_CTRL = 8
SKIP_091A = (6420.0, 6450.0)
CUT_078C = 16346.0


def check_hash(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    listed = (ROOT / "experiments" / "inputs.sha256").read_text().split()
    assert digest in listed, f"{path}: hash not listed"
    return digest


def focal_one(value):
    return str(value).strip() in {"1", "1.0"}


def load_codas(path):
    rows = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = TAGMAP.get(r["Tag"])
            if tag is None:
                continue
            n = int(float(r["nClicks"]))
            ici = tuple(float(r[f"ICI{k}"]) for k in range(1, max(n, 1)))
            ok = n >= 2 and len(ici) == n - 1 and min(ici) > 0
            if not ok:
                continue
            start = float(r["TsTo"])
            try:
                dur = float(r["Duration"])
            except (TypeError, ValueError):
                dur = float("nan")
            end = start + dur if math.isfinite(dur) and dur > 0 else start + sum(ici)
            rows[tag].append(dict(s=start, e=end, ici=ici, n=n, focal=focal_one(r["Focal"])))
    for tag in rows:
        rows[tag].sort(key=lambda c: c["s"])
    return rows


def same_call(c, d, tol=0.002):
    return c["n"] == d["n"] and max(abs(x - y) for x, y in zip(c["ici"], d["ici"])) <= tol


def estimate_offset(ca, cb):
    index = defaultdict(list)
    for d in cb:
        if d["n"] >= 3:
            index[d["n"]].append(d)
    diffs = []
    for c in ca:
        if c["n"] < 3:
            continue
        for d in index[c["n"]]:
            if same_call(c, d):
                diffs.append(d["s"] - c["s"])
    diffs = np.asarray(diffs, float)
    bins = np.round(diffs)
    vals, counts = np.unique(bins, return_counts=True)
    mode = vals[np.argmax(counts)]
    near = diffs[np.abs(diffs - mode) <= 2]
    return float(np.median(near)), int(near.size)


def load_depth(s06dir, tag):
    path = Path(s06dir) / f"{tag}prh10.mat"
    check_hash(path)
    m = s06.loadmat(str(path), variable_names=["p", "fs"])
    fs = int(np.ravel(m["fs"])[0])
    assert fs == 10, tag
    return np.asarray(m["p"], float).ravel(), fs


def at(p, fs, t):
    i = int(round(t * fs))
    if 0 <= i < len(p):
        return float(p[i])
    return float("nan")


def on_whale(tag, t):
    a, b = WEAR[tag]
    return a <= t < b


def record_ok(tag, t0, t1, n, fs):
    if t0 < 0 or int(round(t1 * fs)) >= n:
        return False
    if tag == "sw15_091a" and not (t1 < SKIP_091A[0] or t0 > SKIP_091A[1]):
        return False
    if tag == "sw15_078c" and t1 > CUT_078C:
        return False
    return True


def depths_finite(p, fs, t0, t1):
    if not (math.isfinite(at(p, fs, t0)) and math.isfinite(at(p, fs, t1))):
        return False
    t = math.ceil(t0)
    last = math.floor(t1)
    while t <= last:
        if not math.isfinite(at(p, fs, float(t))):
            return False
        t += 1
    return True


def vspeed(p, fs, t):
    d1 = at(p, fs, t)
    d0 = at(p, fs, t - 20.0)
    if not (math.isfinite(d1) and math.isfinite(d0)):
        return float("nan")
    return (d1 - d0) / 20.0


def towards_at(pL, fsL, tL, dC, horizon):
    d0 = at(pL, fsL, tL)
    d1 = at(pL, fsL, tL + horizon)
    if not all(math.isfinite(x) for x in (d0, d1, dC)):
        return float("nan")
    gap = dC - d0
    if gap == 0:
        return 0.0
    return math.copysign(1.0, gap) * (d1 - d0)


def placebo_at(pL, fsL, tL, dC):
    d_before = at(pL, fsL, tL - 60.0)
    d0 = at(pL, fsL, tL)
    if not all(math.isfinite(x) for x in (d_before, d0, dC)):
        return float("nan")
    gap = dC - d_before
    if gap == 0:
        return 0.0
    return math.copysign(1.0, gap) * (d0 - d_before)


def overlap_window(tagC, tagL, nC, nL, fsC, fsL, shift):
    wearC = WEAR[tagC]
    wearL = WEAR[tagL]
    startC = max(wearC[0], 0.0, wearL[0] - shift)
    endC = min(wearC[1], (nC - 1) / fsC, wearL[1] - shift, (nL - 1) / fsL - shift)
    if tagC == "sw15_078c":
        endC = min(endC, CUT_078C)
    if tagL == "sw15_078c":
        endC = min(endC, CUT_078C - shift)
    return startC, endC


def near_starts(starts, t0, t1):
    if starts.size == 0:
        return False
    i = np.searchsorted(starts, t0, side="left")
    return i < starts.size and starts[i] <= t1


def near_mask(starts, t, half=60.0):
    if starts.size == 0:
        return np.zeros(t.shape, bool)
    left = np.searchsorted(starts, t - half, side="left")
    right = np.searchsorted(starts, t + half, side="right")
    return right > left


def build_grid(pC, pL, fsC, fsL, nC, nL, tagC, tagL, shift, ov0, ov1, startsL):
    grid0 = math.ceil((ov0 + 90.0) / 10.0) * 10.0
    times = []
    t = grid0
    while t <= ov1 - 60.0 + 1e-9:
        times.append(t)
        t += 10.0
    n = len(times)
    tC = np.asarray(times, float)
    tL = tC + shift
    ok = np.zeros(n, bool)
    dC = np.full(n, np.nan)
    dL = np.full(n, np.nan)
    gap = np.full(n, np.nan)
    vel = np.full(n, np.nan)
    tw = np.full(n, np.nan)
    nearL = np.zeros(n, bool)
    for i in range(n):
        tc = float(tC[i])
        tl = float(tL[i])
        if not (on_whale(tagC, tc) and on_whale(tagL, tl)):
            continue
        if not (record_ok(tagC, tc - 90.0, tc + 60.0, nC, fsC) and
                record_ok(tagL, tl - 90.0, tl + 60.0, nL, fsL)):
            continue
        if not (depths_finite(pC, fsC, tc - 30.0, tc + 60.0) and
                depths_finite(pL, fsL, tl - 30.0, tl + 60.0)):
            continue
        dc = at(pC, fsC, tc)
        dl = at(pL, fsL, tl)
        if dc < DEPTH_GATE or dl < DEPTH_GATE or abs(dl - dc) < GAP_MIN:
            continue
        v = vspeed(pL, fsL, tl)
        y = towards_at(pL, fsL, tl, dc, 60.0)
        if not (math.isfinite(v) and math.isfinite(y)):
            continue
        ok[i] = True
        dC[i] = dc
        dL[i] = dl
        gap[i] = abs(dl - dc)
        vel[i] = v
        tw[i] = y
        nearL[i] = near_starts(startsL, tl - 60.0, tl + 60.0)
    return dict(tC=tC, tL=tL, ok=ok, dC=dC, dL=dL, gap=gap, vel=vel, tw=tw, nearL=nearL)


def cue_features(pC, pL, fsC, fsL, nC, nL, tagC, tagL, tC, tL):
    if not (on_whale(tagC, tC) and on_whale(tagL, tL)):
        return None, "wear"
    if not (record_ok(tagC, tC - 90.0, tC + 60.0, nC, fsC) and
            record_ok(tagL, tL - 90.0, tL + 60.0, nL, fsL)):
        return None, "cover"
    if not (depths_finite(pC, fsC, tC - 30.0, tC + 60.0) and
            depths_finite(pL, fsL, tL - 30.0, tL + 60.0)):
        return None, "depthnan"
    dC = at(pC, fsC, tC)
    dL = at(pL, fsL, tL)
    if dC < DEPTH_GATE or dL < DEPTH_GATE:
        return None, "shallow"
    gap = abs(dL - dC)
    if gap < GAP_MIN:
        return None, "gap"
    v0 = vspeed(pL, fsL, tL)
    tw = towards_at(pL, fsL, tL, dC, 60.0)
    pb = placebo_at(pL, fsL, tL, dC)
    if not all(math.isfinite(x) for x in (v0, tw, pb)):
        return None, "depthnan"
    return dict(dC=dC, dL=dL, gap=gap, v0=v0, tw=tw, pb=pb), "ok"


def match_vals(grid, startsC, tL, dL0, v0, gap0):
    mask = grid["ok"] & ~grid["nearL"]
    mask &= np.abs(grid["tL"] - tL) > CTRL_AWAY
    mask &= np.abs(grid["dL"] - dL0) <= MATCH_DEPTH
    mask &= np.abs(grid["gap"] - gap0) <= MATCH_GAP
    mask &= np.abs(grid["vel"] - v0) <= MATCH_V
    mask &= ~near_mask(startsC, grid["tC"])
    return grid["tw"][mask]


def double_credit(coda, listener_focals, mapped_start):
    for d in listener_focals:
        if same_call(coda, d) and abs(d["s"] - mapped_start) <= 2.0:
            return True
    return False


def score_direction(codas, depth, grids, caller, listener, shift, date, events=None):
    pC, fsC = depth[caller]
    pL, fsL = depth[listener]
    nC, nL = len(pC), len(pL)
    focC = [c for c in codas[caller] if c["focal"]]
    focL = [c for c in codas[listener] if c["focal"]]
    startsC = np.asarray([c["s"] for c in focC], float)
    if events is None:
        events = focC
        apply_double = True
    else:
        apply_double = True
        startsC = np.asarray([c["s"] for c in events], float)
    startsC.sort()
    grid = grids[(caller, listener)]
    stats = defaultdict(int)
    scored = []
    for c in events:
        stats["focal"] += 1
        mapped_s = c["s"] + shift
        tC = c["e"]
        tL = tC + shift
        if apply_double and double_credit(c, focL, mapped_s):
            stats["double"] += 1
            continue
        feat, why = cue_features(pC, pL, fsC, fsL, nC, nL, caller, listener, tC, tL)
        if feat is None:
            stats[why] += 1
            continue
        ctrls = match_vals(grid, startsC, tL, feat["dL"], feat["v0"], feat["gap"])
        if ctrls.size < MIN_CTRL:
            stats["controls"] += 1
            continue
        stats["scored"] += 1
        mean_c = float(np.mean(ctrls))
        scored.append(dict(
            date=date, caller=caller, listener=listener, tC=tC, tL=tL,
            dC=feat["dC"], dL=feat["dL"], gap=feat["gap"], towards=feat["tw"],
            ctrl=mean_c, nctrl=int(ctrls.size), excess=feat["tw"] - mean_c,
            placebo=feat["pb"], placebo_excess=feat["pb"] - mean_c,
            wide=feat["gap"] >= GAP_WIDE,
        ))
    return scored, stats


def date_means(scored, key="excess"):
    by = defaultdict(list)
    for r in scored:
        by[r["date"]].append(r[key])
    return {d: float(np.mean(v)) for d, v in sorted(by.items())}


def primary(scored, key="excess"):
    means = date_means(scored, key)
    if not means:
        return float("nan"), means
    return float(np.mean(list(means.values()))), means


def shift_events(foc, ov0, ov1, rng):
    length = ov1 - ov0
    if length <= 0:
        return [dict(c) for c in foc]
    delta = float(rng.uniform(0.0, length))
    out = []
    for c in foc:
        dur = c["e"] - c["s"]
        s = ov0 + ((c["s"] - ov0 + delta) % length)
        out.append(dict(s=s, e=s + dur, ici=c["ici"], n=c["n"], focal=True))
    return out


def decide(scored, p, floor_ok):
    if not floor_ok:
        return "inconclusive"
    stat, means = primary(scored)
    dates_pos = sum(1 for v in means.values() if v > 0)
    counts = defaultdict(int)
    for r in scored:
        counts[r["date"]] += 1
    top = max(counts, key=counts.get)
    stat_wo, _ = primary([r for r in scored if r["date"] != top])
    plac, _ = primary(scored, "placebo_excess")
    loo = []
    for d in means:
        s, _ = primary([r for r in scored if r["date"] != d])
        loo.append(s)
    if stat > 0 and p <= 0.05 and dates_pos >= 3 and stat_wo > 0 and plac < stat:
        return "exploratory support"
    if stat <= 0 or (loo and max(loo) < 5.0):
        return "failed"
    return "inconclusive"


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: score.py S19A_CSV S06_DIR")
    csv_path, s06dir = sys.argv[1], sys.argv[2]
    check_hash(csv_path)
    print("loading", flush=True)
    codas = load_codas(csv_path)
    depth = {}
    for a, b, _, _ in PAIRS:
        for tag in (a, b):
            depth[tag] = load_depth(s06dir, tag)

    offsets = {}
    print("clocks", flush=True)
    for a, b, pub, date in PAIRS:
        est, n = estimate_offset(codas[a], codas[b])
        print(f"  {date} {a}->{b}: estimated {est:+.3f} from {n} matches, published {pub:+.3f}", flush=True)
        assert abs(est - pub) <= 0.1, "offset disagrees: stop"
        offsets[(a, b)] = est

    grids = {}
    for a, b, _, date in PAIRS:
        off = offsets[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            pC, fsC = depth[caller]
            pL, fsL = depth[listener]
            ov0, ov1 = overlap_window(caller, listener, len(pC), len(pL), fsC, fsL, shift)
            startsL = np.asarray([c["s"] for c in codas[listener] if c["focal"]], float)
            grids[(caller, listener)] = build_grid(
                pC, pL, fsC, fsL, len(pC), len(pL), caller, listener, shift, ov0, ov1, startsL
            )

    all_scored = []
    print("eligibility", flush=True)
    for a, b, _, date in PAIRS:
        off = offsets[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            scored, stats = score_direction(codas, depth, grids, caller, listener, shift, date)
            all_scored.extend(scored)
            print("  {date} {caller}->{listener}: ".format(date=date, caller=caller, listener=listener) +
                  " ".join(f"{k}={stats[k]}" for k in
                           ("focal", "double", "wear", "cover", "depthnan", "shallow",
                            "gap", "controls", "scored")), flush=True)

    stat, means = primary(all_scored)
    n = len(all_scored)
    dates = len(means)
    wide = sum(1 for r in all_scored if r["wide"])
    floor_ok = n >= 20 and dates >= 3 and wide >= 10
    print(f"scored cues {n} dates {dates} gap>=20 {wide} floor {'met' if floor_ok else 'missed'}", flush=True)
    for d, v in means.items():
        nd = sum(1 for r in all_scored if r["date"] == d)
        print(f"  date {d}: n={nd} mean excess {v:+.3f} m", flush=True)
    print(f"primary {stat:+.3f} m", flush=True)
    if all_scored:
        plac, _ = primary(all_scored, "placebo_excess")
        print(f"placebo date-mean excess {plac:+.3f} m", flush=True)
        print("cues", flush=True)
        for r in all_scored:
            print(f"  {r['date']} {r['caller']}->{r['listener']} tC={r['tC']:.3f} "
                  f"gap={r['gap']:.2f} towards={r['towards']:+.2f} excess={r['excess']:+.2f} "
                  f"nctrl={r['nctrl']}", flush=True)

    rng = np.random.default_rng(SEED)
    obs = stat if math.isfinite(stat) else -1e99
    ge = 0
    for i in range(NSHIFT):
        shifted = []
        for a, b, _, date in PAIRS:
            off = offsets[(a, b)]
            for caller, listener, shift in ((a, b, off), (b, a, -off)):
                pC, fsC = depth[caller]
                pL, fsL = depth[listener]
                ov0, ov1 = overlap_window(caller, listener, len(pC), len(pL), fsC, fsL, shift)
                foc = [c for c in codas[caller] if c["focal"]]
                events = shift_events(foc, ov0, ov1, rng)
                scored, _ = score_direction(
                    codas, depth, grids, caller, listener, shift, date, events=events
                )
                shifted.extend(scored)
        s, _ = primary(shifted)
        val = s if math.isfinite(s) else -1e99
        if val >= obs:
            ge += 1
        if (i + 1) % 50 == 0:
            print(f"  shifts {i+1}/{NSHIFT}", flush=True)
    p = (1 + ge) / (NSHIFT + 1)
    print(f"shift p {p:.4f} ({ge} of {NSHIFT} at least as large)", flush=True)
    print(f"VERDICT: {decide(all_scored, p, floor_ok)}", flush=True)


if __name__ == "__main__":
    main()
