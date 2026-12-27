"""Independent recount of the silent-companion primary counts.

Written from plan.md. Does not import score.py.
Usage: python3 -I experiments/silent-companion/recount.py S19A.csv S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXPECT_CSV = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FILES = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
SHORT = {
    "sw119a": "sw14_119a",
    "sw119b": "sw14_119b",
    "sw078a": "sw15_078a",
    "sw078c": "sw15_078c",
    "sw090a": "sw15_090a",
    "sw090b": "sw15_090b",
    "sw091a": "sw15_091a",
    "sw091b": "sw15_091b",
}
# listener clock = companion clock + add, when companion is the second tag of the pair
PAIRS = [
    ("2014-04-29", "sw14_119a", "sw14_119b", -1870.161),
    ("2015-03-19", "sw15_078a", "sw15_078c", -2466.838),
    ("2015-03-31", "sw15_090a", "sw15_090b", -1449.715),
    ("2015-04-01", "sw15_091a", "sw15_091b", -2000.202),
]
LIMITS = {
    "sw14_119a": (697.0, min(33363.0, 33470.0 - 30.0)),
    "sw14_119b": (0.0, min(31572.0, 31620.0 - 30.0)),
    "sw15_078a": (0.0, min(35538.0, 35600.0 - 30.0)),
    "sw15_078c": (0.0, min(36143.0, 16346.0)),
    "sw15_090a": (0.0, 36851.0),
    "sw15_090b": (0.0, min(32423.0, 32485.0 - 30.0)),
    "sw15_091a": (0.0, 31504.0),
    "sw15_091b": (5373.0, 29500.0),
}


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def depths_of(folder):
    out = {}
    for tag, known in FILES.items():
        path = Path(folder) / f"{tag}prh10.mat"
        if file_hash(path) != known:
            raise SystemExit("hash mismatch " + tag)
        mat = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        if float(mat["fs"]) != 10:
            raise SystemExit("fs")
        out[tag] = np.maximum(np.asarray(mat["p"], float).reshape(-1), 0.0)
    return out


def z_at(z, t):
    i = math.floor(t * 10)
    if i < 0 or i >= len(z):
        return None
    return float(z[i])


def read_calls(path):
    if file_hash(path) != EXPECT_CSV:
        raise SystemExit("csv hash")
    calls = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for n, row in enumerate(csv.DictReader(fh), start=2):
            tag = SHORT.get(row["Tag"].strip())
            if not tag:
                continue
            try:
                n_clicks = int(float(row["nClicks"]))
                start = float(row["TsTo"])
            except ValueError:
                continue
            if n_clicks < 3 or not math.isfinite(start):
                continue
            gaps = []
            bad = False
            for k in range(1, n_clicks):
                try:
                    g = float(row[f"ICI{k}"])
                except ValueError:
                    bad = True
                    break
                if not math.isfinite(g):
                    bad = True
                    break
                gaps.append(g)
            if bad:
                continue
            calls.append(
                dict(row=n, tag=tag, start=start, end=start + sum(gaps), n=n_clicks, gaps=gaps, focal=row["Focal"].strip(), disputed=False)
            )
    return calls


def to_other(t, src, dst, x, y, offset):
    # offset = Y - X
    if src == x and dst == y:
        return t + offset
    if src == y and dst == x:
        return t - offset
    raise SystemExit("pair")


def flag_disputed(calls, x, y, offset):
    a = [c for c in calls if c["tag"] == x and c["focal"] in ("1", "1.0")]
    b = [c for c in calls if c["tag"] == y and c["focal"] in ("1", "1.0")]
    for left in a:
        for right in b:
            if left["n"] != right["n"]:
                continue
            if any(abs(p - q) > 0.002 for p, q in zip(left["gaps"], right["gaps"])):
                continue
            if abs(left["start"] - (right["start"] - offset)) <= 1.0:
                left["disputed"] = True
                right["disputed"] = True


def inside(tag, t0, t1):
    lo, hi = LIMITS[tag]
    return t0 >= lo and t1 <= hi


def no_listed_call(calls, tag, t):
    for c in calls:
        if c["tag"] != tag:
            continue
        if t - 300 < c["end"] <= t and c["focal"] in ("", "1", "1.0"):
            return False
    return True


def quiet_state(z, tag, calls, t):
    if not inside(tag, t - 300, t + 60):
        return False
    now, before, later = z_at(z, t), z_at(z, t - 10), z_at(z, t + 60)
    if None in (now, before, later):
        return False
    if now < 2 or now > 10:
        return False
    sec = t - 300
    while sec <= t + 1e-9:
        zz = z_at(z, sec)
        if zz is None or zz < 2:
            return False
        sec += 1
    if now - before >= 3:
        return False
    return no_listed_call(calls, tag, t)


def dive30(z, t):
    i0 = math.floor(t * 10) + 1
    i1 = math.floor((t + 60) * 10)
    if i1 >= len(z):
        return None
    return int(np.any(z[i0 : i1 + 1] >= 30))


def age(z, tag, t):
    lo, _ = LIMITS[tag]
    i = math.floor(t * 10)
    while i >= math.ceil(lo * 10) and i >= 0:
        if z[i] >= 10:
            return min(3600.0, t - i / 10)
        i -= 1
    return min(3600.0, max(0.0, t - lo))


def wrap(end, tag, shift):
    if shift == 0:
        return end
    lo, hi = LIMITS[tag]
    span = hi - lo
    return lo + ((end - lo + shift) % span)


def pair_counts(calls, depth, date, x, y, offset, shifts):
    flag_disputed(calls, x, y, offset)
    cues = []
    for listener, companion in ((x, y), (y, x)):
        ends = []
        raw = []
        shift = shifts.get(companion, 0.0)
        for c in calls:
            if c["tag"] != companion or c["focal"] not in ("1", "1.0") or c["disputed"]:
                continue
            end = wrap(c["end"], companion, shift)
            t = to_other(end, companion, listener, x, y, offset)
            ends.append(t)
            raw.append((t, c["row"]))
        ends.sort()
        raw.sort()
        kept_t = []
        for t, row in raw:
            tc = to_other(t, listener, companion, x, y, offset)
            if not inside(companion, tc - 300, tc + 60):
                continue
            if not quiet_state(depth[listener], listener, calls, t):
                continue
            outcome = dive30(depth[listener], t)
            if outcome is None:
                continue
            if kept_t and t - kept_t[-1] < 60:
                continue
            kept_t.append(t)
            cues.append(dict(date=date, listener=listener, companion=companion, t=t, depth=z_at(depth[listener], t), age=age(depth[listener], listener, t), y=outcome, ends=ends))
    matched = []
    n_control = 0
    y_control = 0
    by_listener = {}
    for cue in cues:
        by_listener.setdefault(cue["listener"], []).append(cue["t"])
    for cue in cues:
        listener = cue["listener"]
        companion = cue["companion"]
        lo, hi = LIMITS[listener]
        options = []
        t = math.ceil((lo + 300) / 10) * 10
        while t + 60 <= hi:
            if any(abs(t - u) < 120 for u in by_listener[listener]):
                t += 10
                continue
            recent = any(t - 60 < e <= t for e in cue["ends"])
            tc = to_other(t, listener, companion, x, y, offset)
            if recent or not inside(companion, tc - 300, tc + 60) or not quiet_state(depth[listener], listener, calls, t):
                t += 10
                continue
            zz = z_at(depth[listener], t)
            aa = age(depth[listener], listener, t)
            if abs(zz - cue["depth"]) <= 1 and abs(aa - cue["age"]) <= 60:
                outcome = dive30(depth[listener], t)
                if outcome is not None:
                    options.append((abs(t - cue["t"]), t, outcome))
            t += 10
        options.sort()
        take = options[:5]
        if not take:
            continue
        matched.append(cue)
        n_control += len(take)
        y_control += sum(item[2] for item in take)
    return matched, n_control, y_control


def main():
    calls = read_calls(sys.argv[1])
    depth = depths_of(sys.argv[2])
    matched = []
    controls = 0
    control_yes = 0
    for date, x, y, offset in PAIRS:
        pair_calls = [dict(c) for c in calls if c["tag"] in (x, y)]
        m, n_c, y_c = pair_counts(pair_calls, depth, date, x, y, offset, {})
        matched.extend(m)
        controls += n_c
        control_yes += y_c
    print(f"recount matched {len(matched)} departures {sum(c['y'] for c in matched)}")
    print(f"recount controls {controls} departures {control_yes}")
    parts = []
    for date in sorted({c["date"] for c in matched}):
        mc = [c for c in matched if c["date"] == date]
        # date D needs control counts by date; recompute
        pair = next(p for p in PAIRS if p[0] == date)
        pair_calls = [dict(c) for c in calls if c["tag"] in (pair[1], pair[2])]
        _m, n_c, y_c = pair_counts(pair_calls, depth, date, pair[1], pair[2], pair[3], {})
        if mc and n_c:
            cue_rate = sum(c["y"] for c in mc) / len(mc)
            ctl_rate = y_c / n_c
            parts.append(ctl_rate - cue_rate)
            print(f"recount {date}: cues {sum(c['y'] for c in mc)}/{len(mc)} controls {y_c}/{n_c} D {ctl_rate - cue_rate:.6f}")
    d = sum(parts) / len(parts) if parts else 0.0
    print(f"recount D {d:.6f}")


if __name__ == "__main__":
    main()
