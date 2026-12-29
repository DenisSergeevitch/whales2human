"""Independent recount of the companion-depth-other-pairs plan.

Shares no scoring function with score.py.
Usage: python3 -I experiments/companion-depth-other-pairs/recount.py RETAG_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import s06 as movement  # noqa: E402

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
RNG_SEED = 20261227
DATES = [
    dict(date="2014-04-16", A="sw14_106a", B="sw14_106b", o=12898.0, bound=2.0,
         wearA=(9925.0, 30598.0), wearB=(0.0, 32117.0), tagA="sw106a", tagB="sw106b"),
    dict(date="2014-04-24", A="sw14_114a", B="sw14_114b", o=4286.0, bound=2.0,
         wearA=(3050.0, 27988.0), wearB=(0.0, 23339.0), tagA="sw114a", tagB="sw114b"),
    dict(date="2015-04-10", A="sw15_100a", B="sw15_100b", o=2751.0, bound=5.0,
         wearA=(0.0, 20510.0), wearB=(0.0, 33917.0), tagA="sw100a", tagB="sw100b"),
]


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pins():
    table = {}
    for line in (ROOT / "experiments" / "inputs.sha256").read_text().splitlines():
        bits = line.split()
        if len(bits) == 2:
            table[bits[1]] = bits[0]
    return table


def read_table(path):
    assert file_digest(path) == PIN
    wanted = {d["tagA"]: d["A"] for d in DATES}
    wanted.update({d["tagB"]: d["B"] for d in DATES})
    bag = {name: [] for name in wanted.values()}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            name = wanted.get(row["Tag"])
            if name is None:
                continue
            n = int(float(row["nClicks"]))
            if n < 2:
                continue
            gaps = []
            bad = False
            for k in range(1, n):
                cell = row.get("ICI%d" % k, "")
                if cell in ("", None):
                    bad = True
                    break
                val = float(cell)
                if val <= 0:
                    bad = True
                    break
                gaps.append(val)
            if bad:
                continue
            t0 = float(row["TsTo"])
            try:
                dur = float(row["Duration"])
            except (TypeError, ValueError):
                dur = float("nan")
            t1 = t0 + dur if (dur == dur and dur > 0) else t0 + sum(gaps)
            bag[name].append({
                "t0": t0, "t1": t1, "n": n, "gaps": tuple(gaps),
                "self": str(row["Focal"]).strip() in ("1", "1.0"),
            })
    for name in bag:
        bag[name].sort(key=lambda item: item["t0"])
    return bag


def read_depth(folder):
    pin = pins()
    series = {}
    for spec in DATES:
        for tag in (spec["A"], spec["B"]):
            path = Path(folder) / (tag + "prh10.mat")
            assert file_digest(path) == pin["S06/%sprh10.mat" % tag]
            loaded = movement.loadmat(str(path), variable_names=["p", "fs"])
            depth = np.asarray(loaded["p"], float).ravel()
            rate = float(np.asarray(loaded["fs"]).reshape(-1)[0])
            series[tag] = (depth, rate, (len(depth) - 1) / rate)
    return series


def sample(series, tag, t):
    depth, rate, last = series[tag]
    idx = int(round(t * rate))
    if idx < 0 or idx >= len(depth):
        return float("nan")
    return float(depth[idx])


def wear_ok(window, t):
    return window[0] <= t < window[1]


def window_ok(series, tag, t):
    _depth, _rate, last = series[tag]
    return t - 90.0 >= 0.0 and t + 60.0 <= last


def seconds_ok(series, tag, t):
    k = math.ceil(t - 30.0 - 1e-12)
    end = math.floor(t + 60.0 + 1e-12)
    while k <= end:
        if not math.isfinite(sample(series, tag, k)):
            return False
        k += 1
    return True


def intervals_agree(a, b):
    if a["n"] != b["n"] or len(a["gaps"]) != len(b["gaps"]):
        return False
    for x, y in zip(a["gaps"], b["gaps"]):
        if abs(x - y) > 0.002:
            return False
    return True


def copied(call, mapped, others):
    for other in others:
        if other["self"] and intervals_agree(call, other) and abs(other["t0"] - mapped) <= 2.0:
            return True
    return False


def to_listener(t, from_A, o):
    return t - o if from_A else t + o


def to_caller(t, from_A, o):
    return t + o if from_A else t - o


def span(spec, caller, listener, from_A, o, series):
    wear_c = spec["wearA"] if caller == spec["A"] else spec["wearB"]
    wear_l = spec["wearA"] if listener == spec["A"] else spec["wearB"]
    last_c = series[caller][2]
    last_l = series[listener][2]
    start = max(wear_l[0], 0.0, to_listener(wear_c[0], from_A, o), to_listener(0.0, from_A, o))
    end = min(wear_l[1], last_l, to_listener(wear_c[1], from_A, o), to_listener(last_c, from_A, o))
    return start, end


def ticks(start, end):
    t = math.ceil((start + 90.0) / 10.0) * 10.0
    stop = end - 60.0
    out = []
    while t <= stop + 1e-9:
        out.append(t)
        t += 10.0
    return out


def move_towards(caller_depth, listener_now, listener_later):
    direction = 1.0 if caller_depth > listener_now else -1.0
    if caller_depth == listener_now:
        direction = 0.0
    return direction * (listener_later - listener_now)


def state(series, caller, listener, tc, tl):
    return {
        "dc": sample(series, caller, tc),
        "dl": sample(series, listener, tl),
        "dl60": sample(series, listener, tl + 60.0),
        "dlm60": sample(series, listener, tl - 60.0),
        "dlm20": sample(series, listener, tl - 20.0),
    }


def passes_room(series, caller, listener, wear_c, wear_l, tc, tl):
    if not wear_ok(wear_c, tc) or not wear_ok(wear_l, tl):
        return False
    if not window_ok(series, caller, tc) or not window_ok(series, listener, tl):
        return False
    if not seconds_ok(series, caller, tc) or not seconds_ok(series, listener, tl):
        return False
    dc, dl = sample(series, caller, tc), sample(series, listener, tl)
    if not (math.isfinite(dc) and math.isfinite(dl)):
        return False
    if dc < 5.0 or dl < 5.0 or abs(dc - dl) < 10.0:
        return False
    return True


def has_call(starts, t):
    for s in starts:
        if abs(s - t) <= 60.0:
            return True
    return False


def score_once(table, series, o_adjust=None, shifted=None):
    tally = dict(focal=0, double=0, mapped=0, wear=0, depth=0, deep=0, gap=0, scored=0)
    gap_rows = []
    kept = []
    failed_match = 0
    jobs = []
    for spec in DATES:
        o = spec["o"] + (0.0 if o_adjust is None else o_adjust[spec["date"]])
        for caller, listener, from_A in ((spec["A"], spec["B"], True), (spec["B"], spec["A"], False)):
            wear_c = spec["wearA"] if caller == spec["A"] else spec["wearB"]
            wear_l = spec["wearA"] if listener == spec["A"] else spec["wearB"]
            calls = [c for c in table[caller] if c["self"]]
            if shifted is not None:
                calls = shifted[(spec["date"], caller)]
            others = table[listener]
            other_starts = [c["t0"] for c in others if c["self"]]
            call_starts = [c["t0"] for c in calls]
            last_l = series[listener][2]
            ready = []
            for call in calls:
                tally["focal"] += 1
                mapped = to_listener(call["t0"], from_A, o)
                if copied(call, mapped, others):
                    tally["double"] += 1
                    continue
                mapped_end = to_listener(call["t1"], from_A, o)
                if not (0.0 <= mapped <= last_l and 0.0 <= mapped_end <= last_l):
                    continue
                tally["mapped"] += 1
                tc, tl = call["t1"], mapped_end
                if not wear_ok(wear_c, tc) or not wear_ok(wear_l, tl):
                    continue
                if not window_ok(series, caller, tc) or not window_ok(series, listener, tl):
                    continue
                tally["wear"] += 1
                if not seconds_ok(series, caller, tc) or not seconds_ok(series, listener, tl):
                    continue
                tally["depth"] += 1
                dc, dl = sample(series, caller, tc), sample(series, listener, tl)
                if not (math.isfinite(dc) and math.isfinite(dl) and dc >= 5.0 and dl >= 5.0):
                    continue
                tally["deep"] += 1
                if abs(dc - dl) < 10.0:
                    continue
                tally["gap"] += 1
                gap_rows.append(abs(dc - dl))
                ready.append((call, tc, tl, dc, dl))

            ov0, ov1 = span(spec, caller, listener, from_A, o, series)
            pool = []
            for tl in ticks(ov0, ov1):
                tc = to_caller(tl, from_A, o)
                if not passes_room(series, caller, listener, wear_c, wear_l, tc, tl):
                    continue
                if has_call(call_starts, tc) or has_call(other_starts, tl):
                    continue
                st = state(series, caller, listener, tc, tl)
                pool.append({
                    "tl": tl,
                    "dl": st["dl"],
                    "gap": abs(st["dc"] - st["dl"]),
                    "speed": (st["dl"] - st["dlm20"]) / 20.0,
                    "towards": move_towards(st["dc"], st["dl"], st["dl60"]),
                })

            for call, tc, tl, dc, dl in ready:
                st = state(series, caller, listener, tc, tl)
                speed = (st["dl"] - st["dlm20"]) / 20.0
                gap = abs(dc - dl)
                matches = []
                for item in pool:
                    if abs(item["tl"] - tl) <= 40.0:
                        continue
                    if abs(item["dl"] - dl) > 20.0 or abs(item["gap"] - gap) > 20.0:
                        continue
                    if abs(item["speed"] - speed) > 0.10:
                        continue
                    matches.append(item["towards"])
                if len(matches) < 8:
                    failed_match += 1
                    continue
                towards = move_towards(dc, dl, st["dl60"])
                kept.append({
                    "date": spec["date"],
                    "caller": caller,
                    "start": call["t0"],
                    "gap": gap,
                    "towards": towards,
                    "placebo": move_towards(dc, st["dlm60"], dl),
                    "excess": towards - (sum(matches) / len(matches)),
                    "n_controls": len(matches),
                })
            jobs.append((spec, caller, listener, from_A, o, ov0, ov1))
    tally["scored"] = len(kept)
    return tally, gap_rows, kept, failed_match, jobs


def date_average(rows, field):
    grouped = {}
    for row in rows:
        grouped.setdefault(row["date"], []).append(row[field])
    return {d: sum(vals) / len(vals) for d, vals in grouped.items()}


def statistic(rows):
    means = date_average(rows, "excess")
    if not means:
        return float("nan"), means
    return sum(means.values()) / float(len(means)), means


def decide(rows, stat, p):
    dates = sorted({r["date"] for r in rows})
    if len(rows) < 20 or len(dates) < 3 or sum(1 for r in rows if r["gap"] >= 20.0) < 10:
        return "inconclusive"
    means = date_average(rows, "excess")
    placebo = date_average(rows, "placebo")
    placebo_stat = sum(placebo.values()) / len(placebo)
    dominant = max(dates, key=lambda d: sum(1 for r in rows if r["date"] == d))
    leave, _ = statistic([r for r in rows if r["date"] != dominant])
    lodo = []
    for drop in dates:
        s, _ = statistic([r for r in rows if r["date"] != drop])
        lodo.append(s)
    if stat > 0 and p <= 0.05 and all(means[d] > 0 for d in dates) and leave > 0 and placebo_stat < stat:
        return "exploratory support"
    if stat <= 0 or max(lodo) < 5.0:
        return "failed"
    return "inconclusive"


def circular(calls, lo, hi, rng):
    length = hi - lo
    moved = []
    if length <= 0:
        return [dict(c) for c in calls]
    delta = float(rng.uniform(0.0, length))
    for call in calls:
        item = dict(call)
        if lo <= call["t0"] <= hi:
            t0 = lo + ((call["t0"] - lo + delta) % length)
            item["t0"] = t0
            item["t1"] = t0 + (call["t1"] - call["t0"])
        moved.append(item)
    moved.sort(key=lambda item: item["t0"])
    return moved


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: recount.py RETAG_CSV S06_DIR")
    table = read_table(sys.argv[1])
    series = read_depth(sys.argv[2])
    tally, gaps, kept, failed, jobs = score_once(table, series)
    stat, means = statistic(kept)
    p = float("nan")
    if kept:
        rng = np.random.default_rng(RNG_SEED)
        ge = 0
        for _rep in range(999):
            shifted = {}
            for spec, caller, listener, from_A, o, ov0, ov1 in jobs:
                lo = to_caller(ov0, from_A, o)
                hi = to_caller(ov1, from_A, o)
                if hi < lo:
                    lo, hi = hi, lo
                shifted[(spec["date"], caller)] = circular(
                    [c for c in table[caller] if c["self"]], lo, hi, rng
                )
            _t, _g, rows, _f, _j = score_once(table, series, shifted=shifted)
            s, _ = statistic(rows)
            if math.isfinite(s) and math.isfinite(stat) and s >= stat:
                ge += 1
        p = (1.0 + ge) / 1000.0
    verd = decide(kept, stat, p)
    print("recount")
    print(
        "eligibility",
        "focal", tally["focal"],
        "double_drop", tally["double"],
        "mapped", tally["mapped"],
        "wear", tally["wear"],
        "depth", tally["depth"],
        "deep", tally["deep"],
        "gap", tally["gap"],
        "scored", tally["scored"],
    )
    print("gap_pass", len(gaps), "control_fail", failed)
    if gaps:
        print("gap_pass_min", min(gaps), "gap_pass_max", max(gaps))
    print("dates_with_cues", sorted({r["date"] for r in kept}))
    print("date_means", {d: round(v, 6) for d, v in means.items()})
    print("primary", stat)
    print("shift_p", p)
    print("VERDICT", verd)
    if kept:
        print("placebo_date_means", {d: round(v, 6) for d, v in date_average(kept, "placebo").items()})
        print("n_gap20", sum(1 for r in kept if r["gap"] >= 20.0))

    base = {(r["date"], r["caller"], round(r["start"], 6)) for r in kept}
    changed = False
    for sign in (1.0, -1.0):
        adj = {spec["date"]: sign * spec["bound"] for spec in DATES}
        t2, _g, rows, _f, _j = score_once(table, series, o_adjust=adj)
        ids = {(r["date"], r["caller"], round(r["start"], 6)) for r in rows}
        print("clock", sign, "gap", t2["gap"], "scored", t2["scored"], "same_set", ids == base)
        changed = changed or ids != base
    print("clock_set_changed", changed)


if __name__ == "__main__":
    main()
