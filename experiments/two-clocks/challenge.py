"""Checks defined in challenge.md. The input directories must stay outside the repository."""

import argparse
import json
import math
from pathlib import Path
import sys
from functools import lru_cache

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import signal, interpolate
from scipy.optimize import least_squares
import soundfile as sf

from align import witness, verdict, physical
from frame import fit, contrasts, transform, flags, unit, META
from measure import samples, RATE, angle, design, RECS
from raw import HERE, verified

ALT = signal.butter(4, [3200, 7200], fs=RATE, btype="bandpass", output="sos")
CLOCK = 1 / 16000


def new_pick(path, tick, matrix):
    x, _ = sf.read(path, start=tick - 3200, frames=6400)
    # First difference energy at Ch3 in [-4,3] around each trial sample.
    trial = np.arange(3168, 3233)
    energy = np.r_[0.0, np.diff(x[:, 2]) ** 2]
    pick = int(trial[np.argmax(energy[trial[:, None] + np.arange(-4, 4)].sum(axis=1))])
    pulse = signal.sosfiltfilt(ALT, x, axis=0)[pick - 32 : pick + 32]
    pulse = np.hanning(64)[:, None] * pulse
    delay = []
    strength = []
    for i in range(4):
        for j in range(i + 1, 4):
            c = np.correlate(pulse[:, i], pulse[:, j], "full")
            offsets = np.linspace(-9, 9, 289)
            z = interpolate.CubicSpline(np.arange(-63, 64), c)(offsets)
            strength.append(
                max(z) / max(1e-24, np.linalg.norm(pulse[:, i]) * np.linalg.norm(pulse[:, j]))
            )
            delay.append(offsets[z.argmax()])
    vec = np.linalg.solve(matrix.T @ matrix, matrix.T @ delay)
    error = np.linalg.norm(matrix @ vec - delay) / np.sqrt(6.0)
    valid = (
        min(strength) >= 0.4
        and abs(np.linalg.norm(vec) - 1) < 0.12
        and error <= 0.5
        and abs(x[pick - 32 : pick + 32]).max() < 1 - 2**-23
    )
    return tick + pick - 3200, unit(vec) if valid else None


def local_rays(r, stamps, which, headings):
    result = []
    for j, dev in enumerate([384, 384, 705, 705]):
        stamp = stamps[j // 2]
        former = transform(dev, stamp, r["cal"][j // 2]["angle"])
        result.append(transform(dev, stamp, headings[j // 2]) @ former.T @ r[which][j])
    return np.array(result).reshape(2, 2, 3)


def shared(gaps, Y, Z):
    """One common, level 281 m geometry. The observations may constrain the same ray twice."""

    def residual(pos):
        L, r = physical(np.r_[281, pos])
        q = gaps - (L[:, 1] - L[:, 0]) / 1500
        return np.r_[
            ((r - Y) / 0.05).ravel(), ((r - Z) / 0.05).ravel(), (q[0] - q[1]) / 0.00075
        ]

    for start in (1800, 500, 3800, 7500):
        vec = np.array([unit(Y[0, j] + Y[1, j] + Z[0, j] + Z[1, j]) for j in range(2)])
        init = np.array([140.5, 0.0, 0.0]) + start * vec
        init[:, 2] = np.clip(init[:, 2], 1.0, 867.0)
        opt = least_squares(
            residual,
            init.ravel(),
            x_scale="jac",
            max_nfev=100,
            bounds=([-20000, -20000, 0.1] * 2, [20000, 20000, 867.9] * 2),
        )
        L, r = physical(np.r_[281, opt.x])
        q = gaps - (L[:, 1] - L[:, 0]) / 1500
        worst = max(angle(r[i, j], v[i, j]) for i in range(2) for j in range(2) for v in (Y, Z))
        if np.ptp(q) < 0.008 and worst < 5 and L.min() > 20:
            return dict(
                xyz=opt.x.tolist(),
                emission=float(q.mean()),
                worst=worst,
                nearest=float(L.min()),
            )


def catalog(folder, stamps):
    import duckdb

    listed = {}
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "memory_limit": "120MB",
            "autoload_known_extensions": False,
            "autoinstall_known_extensions": False,
        },
    ) as db:
        for d in (384, 705):
            path = folder / (RECS[d] + ".parquet")
            q = db.execute(
                "SELECT recording,second,x,y,up FROM read_parquet(?) "
                "WHERE recording IN (SELECT unnest(?))",
                [str(path), sorted(stamps[d])],
            )
            for s, t, x, y, z in q.fetchall():
                key = d, s, round(RATE * t)
                if (
                    all(math.isfinite(a) for a in (x, y, z))
                    and abs(math.hypot(x, y, z) - 1) < 0.12
                ):
                    assert key not in listed
                    listed[key] = unit(np.array([x, y, z]))
    return listed


def late_margin(q):
    return min(max(s["margin"]) for s in q["geometry"]) if "geometry" in q else -math.inf


def checks(args):
    folder = verified(args.data)
    rec = json.loads(args.inference.read_text())
    cases = {(group, i): (row, t) for group, i, _, row, t in samples()}
    model = (
        json.loads(args.cal.read_text())
        if args.cal
        else list(contrasts(args.clicks, flags(args.mask)))
    )
    pooling = {}
    for d in (384, 705):
        pooling[d] = [fit(model, "pooled", d, epoch)["angle"] for epoch in [False, True]]
    print("Pooled axis, late then early", pooling)

    # Calculate axes once per fold. Compare the three specified close cases, not new discoveries.
    @lru_cache(None)
    def jack(day, extra, d, epoch):
        return fit([s for s in model if s["day"] != extra], day, d, epoch)

    stamps = {d: {row["file" + str(d)] for row, t in cases.values()} for d in (384, 705)}
    listed = catalog(args.clicks, stamps)
    result = []
    for r in rec:
        group, index, day = r["group"], r["index"], r["day"]
        row, ticks = cases[group, index]
        stamps = [row[k] for k in ("file384", "file705")]
        epoch = stamps[0] < "20191105"
        pooled = [pooling[d][epoch] for d in (384, 705)]
        z = dict(group=group, index=index, day=day)
        result.append(z)
        Y = local_rays(r, stamps, "rays", pooled)
        Z = local_rays(r, stamps, "second", pooled) if r["stable"] else None
        z["shift"] = max(
            abs((a - b["angle"] + 180) % 360 - 180)
            for a, b in zip(pooled, r["cal"], strict=True)
        )
        if r["stable"]:
            z["world"] = shared(r["gap"], Y, Z)
        cubic = []
        peak = []
        agreement = []
        for j, t in enumerate(ticks):
            d = (384, 705)[j // 2]
            stamp = stamps[j // 2]
            p = transform(d, stamp, r["cal"][j // 2]["angle"])
            if (d, stamp, t) in listed:
                agreement.append(angle(r["rays"][j], p @ listed[d, stamp, t]))
            time, u = new_pick(folder / f"AMAR{d}.{stamp}.flac", t, design(META[RECS[d]]))
            peak.append(time)
            if u is not None:
                cubic.append(p @ u)
        z["listed"] = agreement
        z["ticks"] = peak
        z["newgap"] = [(peak[j + 1] - peak[j]) * CLOCK for j in (0, 2)]
        if len(cubic) == 4:
            z["alt"] = [x.tolist() for x in cubic]
            z["difference"] = max(angle(r["rays"][j], v) for j, v in enumerate(cubic))
            z["altpass"] = verdict(z["newgap"], cubic, total=15).get("new", False)
        if group != "close":
            continue
        if r["stable"]:
            bounds = [late_margin(v) for v in [r["tests"]["line15"], r["center15"]]]
            # Convert a strictly positive spare length to extra time at worst sound speed.
            z["extra_ms"] = max(0.0, min(bounds)) / (1.55 + 0.020)
            z["trigger_loss_ms"] = max(0.0, min(bounds)) / 1.55
            z["jack"] = {}
            for extra in sorted({x["day"] for x in model} - {day}):
                heads = [jack(day, extra, d, epoch) for d in (384, 705)]
                if not all(heads):
                    z["jack"][extra] = None
                    continue
                aa = [x["angle"] for x in heads]
                z["jack"][extra] = min(
                    late_margin(verdict(r["gap"], local_rays(r, stamps, k, aa), total=15))
                    for k in ["rays", "second"]
                )
            yy = np.asarray(r["rays"]).reshape(2, 2, 3)
            wrong = yy.copy()
            wrong[1] = wrong[1, ::-1]
            noisy_gap = [r["gap"][0], -r["gap"][1]]
            z["wrong_example"] = bool(witness(noisy_gap, wrong))
            z["wrong_exclusion"] = bool(verdict(noisy_gap, wrong, total=15).get("new", False))
    with (args.out / "readings.json").open("x") as f:
        json.dump(result, f, allow_nan=False)
    for group in ("close", "D", "E"):
        data = [r for r in result if r["group"] == group]
        matches = [a for z in data for a in z["listed"]]
        print(
            group,
            "evaluated, shared, alt, listed peaks, listed <=5, max pooled shift",
            len(data),
            sum(bool(y.get("world")) for y in data),
            sum("alt" in y for y in data),
            len(matches),
            sum(a <= 5 for a in matches),
            round(max(y["shift"] for y in data), 2),
        )
        if group == "close":
            for r in data:
                m = [x for x in r.get("jack", {}).values() if x is not None]
                print(
                    r["index"],
                    "world",
                    bool(r.get("world")),
                    "ms",
                    round(r.get("extra_ms", 0), 2),
                    "jack",
                    sum(x > 0 for x in m),
                    len(m),
                    "alt",
                    r.get("altpass"),
                    round(r.get("difference", -1), 2),
                    "listed",
                    len(r["listed"]),
                    round(max(r["listed"], default=0), 2),
                    "swapped fit",
                    r.get("wrong_example"),
                    "swapped flag",
                    r.get("wrong_exclusion"),
                )
    both = [r for r in model if not r["overlap"] and not r["hum"]]
    print("Joint training contrasts", len(both))
    bycase = []
    for x in rec:
        if x["overlap"] or x["hum"] or not x["stable"] or not x["same"]:
            continue
        recrow = cases[x["group"], x["index"]][0]
        stamps = [recrow[k] for k in ("file384", "file705")]
        heads = [fit(both, x["day"], d, stamps[0] < "20191105") for d in (384, 705)]
        if not all(heads):
            continue
        aa = [s["angle"] for s in heads]
        main, center = [local_rays(x, stamps, k, aa) for k in ("rays", "second")]
        ok = all(verdict(x["gap"], v, total=15).get("new") for v in (main, center))
        if ok and witness(x["gap"], main) is not None:
            bycase.append([x["group"], x["index"], x["day"]])
    print("Both exclusions, strict new hits", bycase)
    with (args.out / "joint-removal.json").open("x") as f:
        json.dump(bycase, f)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("data", "clicks", "mask", "inference", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("cal", type=Path, nargs="?")
    a = p.parse_args()
    if a.out.resolve().is_relative_to(HERE.parents[1]):
        p.error("Choose a new external folder")
    a.out.mkdir()
    checks(a)
