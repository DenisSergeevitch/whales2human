"""Re-pick all 44 close cases under the fixed guided rule, and check the 20 without controls."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys
import math

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import soundfile as sf
from scipy import signal

from raw import verified, HERE
from measure import RATE, RECS, angle, design, pick
from frame import fit, flags, transform, META
from challenge import shared, new_pick
from align import verdict, witness
from verify import directed

BAND = signal.butter(4, [2000, 7600], fs=RATE, btype="bandpass", output="sos")


def detect(folder, row, shift=0):
    d = row["R"]
    stamp = row[f"file{d}"]
    x, y = [v + shift for v in row["predicted"]]
    centre = (x + y) // 2
    path = folder / f"AMAR{d}.{stamp}.flac"
    assert centre >= 6400 and sf.info(path).frames >= centre + 6400
    raw, _ = sf.read(path, start=centre - 6400, frames=12800)
    filtered = signal.sosfiltfilt(BAND, raw, axis=0)
    energy = np.convolve((filtered**2).mean(axis=1), np.ones(8) / 8, "same")
    noise = np.median(energy[2400:10400:8])
    before = np.arange(2400, 10400)
    maxima = before[
        (energy[before] >= energy[before - 1])
        & (energy[before] > energy[before + 1])
        & (energy[before] > 15 * noise)
    ]
    taken = []
    for t in sorted(maxima, key=lambda j: (-energy[j], j)):
        if all(abs(q - t) >= 32 for q in taken):
            taken.append(int(t))
    candidates = [[], []]
    for clock in taken:
        when = centre - 6400 + clock
        if min(abs(when - x), abs(when - y)) > 32:
            continue
        v = pick(folder, d, stamp, when, design(META[RECS[d]]))[0]
        if v is None:
            continue
        a, b, _ = transform(d, stamp) @ v
        bearing = math.degrees(math.atan2(b, a))
        for k, predicted in enumerate([x, y]):
            delta = abs((bearing - row["target_angles"][k] + 180) % 360 - 180)
            if abs(when - predicted) <= 32 and delta <= 6:
                candidates[k].append(when)
    if all(len(z) == 1 for z in candidates) and candidates[0] != candidates[1]:
        return [u[0] for u in candidates]


def check(folder, case, orientation, checkmask):
    target = detect(folder, case)
    row = dict(
        old=case["old"],
        day=case["day"],
        unique=bool(target),
        plus=bool(detect(folder, case, 1920)),
        minus=bool(detect(folder, case, -1920)),
    )
    if not target:
        return row
    ticks = target + case["witness"] if case["R"] == 384 else case["witness"] + target
    gap = [(ticks[i + 1] - ticks[i]) / RATE for i in (0, 2)]
    row.update(ticks=ticks, gap=gap, **checkmask(case["file384"], case["file705"]))
    row["robust"] = min(gap) > 0.004
    row["echo_out"] = max(map(abs, gap)) - 0.004 > 2 * (min(map(abs, gap)) + 0.004)
    epoch = case["file384"] < "20191105"
    rays, center, alt, at, pool, repeat = [], [], [], [], [], []
    for i, t in enumerate(ticks):
        dev = 384 if i < 2 else 705
        stamp = case["file" + str(dev)]
        M = design(META[RECS[dev]])
        v, w = pick(folder, dev, stamp, t, M)
        if v is None or w is None or angle(v, w) > 5:
            return row
        head = orientation(row["day"], dev, epoch)
        if head is None:
            return row
        R = transform(dev, stamp, head["angle"])
        rays.append((R @ v).tolist())
        center.append((R @ w).tolist())
        o = transform(dev, stamp, orientation("pooled", dev, epoch)["angle"])
        pool.append(o @ v)
        repeat.append(o @ w)
        new, ray = new_pick(folder / f"AMAR{dev}.{stamp}.flac", t, M)
        if ray is not None:
            at.append(new)
            alt.append((R @ ray).tolist())
    row["main"] = rays
    row["center"] = center
    row["geometry"] = witness(gap, rays)
    both = [verdict(gap, y, total=15) for y in (rays, center)]
    pair = [directed(ticks, y, j) for j in (1, 0) for y in (rays, center)]
    row["extra"] = all(t.get("new") for t in both)
    row["passes"] = row["extra"] and bool(row["geometry"]) and row["robust"]
    if row["passes"]:
        assert min(x[1] for x in pair) > 0
        row["floor"] = math.floor(15 + min(x[1] for x in pair) * 1000 / 1570)
    if len(alt) == 4:
        dg = [(at[i + 1] - at[i]) / RATE for i in (0, 2)]
        row["new_ticks"] = at
        row["new_gap"] = dg
        row["alternate"] = alt
        row["confirmed"] = (
            max(angle(a, b) for a, b in zip(alt, rays, strict=True)) <= 5
            and min(dg) > 0.004
            and bool(verdict(dg, alt, total=15).get("new"))
            and min(directed(at, alt, j)[1] for j in (0, 1)) > 0
        )
    row["joint"] = shared(
        gap, np.array(pool).reshape(2, 2, 3), np.array(repeat).reshape(2, 2, 3)
    )
    swapped = rays[:2] + list(reversed(rays[2:]))
    row["swapped"] = bool(witness([gap[0], -gap[1]], swapped))
    return row


def report(args):
    cases = json.loads(args.slots.read_text())
    assert len(cases) == 44 and sum(not q["old"] for q in cases) == 20
    folder = verified(args.data, args.fetch, cases)
    model = json.loads(args.contrasts.read_text())

    @lru_cache(None)
    def orientation(day, d, epoch):
        return fit(model, day, d, epoch)

    exclude = flags(args.mask)
    rows = [check(folder, q, orientation, exclude) for q in cases]
    previous = {q["file384"] for q in cases if q["old"]}
    days = {q["day"] for q in cases if q["old"]}
    for key in [True, False]:
        group = [r for r in rows if bool(r["old"]) == key]
        print("Prior control", key, "cases", len(group))
        print(
            {
                k: sum(bool(r.get(k)) for r in group)
                for k in [
                    "unique",
                    "plus",
                    "minus",
                    "main",
                    "geometry",
                    "extra",
                    "passes",
                    "confirmed",
                    "joint",
                    "swapped",
                ]
            }
        )
        for i, (q, r) in enumerate(zip(cases, rows, strict=True), 1):
            if bool(r["old"]) == key and r.get("passes"):
                print(
                    "Passed",
                    i,
                    "old",
                    r["old"],
                    r["day"],
                    "new file",
                    q["file384"] not in previous,
                    "new date",
                    q["day"] not in days,
                    "floor",
                    r["floor"],
                    "alt",
                    r.get("confirmed"),
                    "joint",
                    bool(r["joint"]),
                    "swap",
                    r["swapped"],
                    "mirror out",
                    r["echo_out"],
                )
    with args.out.open("x") as out:
        json.dump(rows, out, allow_nan=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("data", "slots", "contrasts", "mask", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    if args.out.resolve().is_relative_to(HERE.parents[1]):
        p.error("External output required")
    report(args)
