"""Insert filtered real early pulses into nearby unaltered recording backgrounds in memory."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pathfit as p

SHIFTS = list(range(-36, -13, 2)) + list(range(14, 37, 2))
CONDITIONS = (
    "stable",
    "cycle",
    "repeat",
    "sign",
    "spacing",
    "quiet",
    "quiet_cycle",
    "quiet_repeat",
)


def prepare(dev, t, z):
    a = p.early(z, t)
    early = p.extract(z, a, 150)
    true = p.extract(z, a + 3150, 600)
    d, forecast, _ = p.locate(a, true, p.PRIMARY)
    block = p.gather(true, 600 + d, 90)
    level = np.linalg.norm(block - block.mean(1, keepdims=True), axis=1)
    taps = [-9, 0, 6, 17, 25]
    amp = [0.31, -1, 0.64, -0.39, 0.18] if dev == "a15" else [0.4, 1, -0.53, 0.24, -0.4]
    jitter = np.array([0, -4, 6, -3, 23, -18, 11])
    center = 600 + forecast + jitter
    origins = a + 3150 + np.r_[np.zeros(4, int), forecast[4:]]
    backgrounds = {s: p.extract(z, origins + s * 60, 600) for s in SHIFTS}
    arms = {}
    for mode in CONDITIONS:
        donor = np.arange(7)
        if "cycle" in mode:
            donor[4:] = np.roll(donor[4:], 1)
        if "repeat" in mode:
            donor[4:] = 1
        spacing = np.ones(7, int)
        if mode == "spacing":
            spacing[4:] = 2
        mixture = np.zeros_like(true)
        for dt, gain in zip(taps, amp):
            ix = (a[donor] - center - dt * spacing)[:, None] + np.arange(1201)
            mixture += gain * z[ix]
        clean = p.gather(mixture, center, 90)
        norm = np.linalg.norm(clean - clean.mean(1, keepdims=True), axis=1)
        mixture *= (level / norm)[:, None]
        if mode.startswith("quiet"):
            mixture *= 0.1
        if mode == "sign":
            mixture[[4, 6]] *= -1
        arms[mode] = mixture
    return a, early, backgrounds, arms


def score(a, early, bg, mix):
    buf = np.rint(np.clip(bg + mix, -32768, 32767))
    try:
        d, _forecast, flag = p.locate(a, buf, p.PRIMARY)
        late = p.gather(buf, 600 + d, 120)
    except p.OutOfBuffer:
        return None, bool((abs(buf[1:]) >= 32767).any())
    rails = bool(
        (
            flag[1:]
            | (abs(late).max(1) >= 32767)[1:]
            | (abs(early).max(1) >= 32767)[1:]
        ).any()
    )
    x, y = p.frames(early, buf, d)
    return p.evaluate(x, y, p.PRIMARY), rails


def main(folder, dest):
    settings = {dev: prepare(dev, t, z) for dev, t, z in p.read(folder)}
    rows = []
    for mode in CONDITIONS:
        for shift in SHIFTS:
            both = []
            for dev, (a, early, backgrounds, arms) in settings.items():
                ev, rails = score(a, early, backgrounds[shift], arms[mode])
                if ev is None:
                    stats = {
                        "training": "",
                        "own": "",
                        "unfiltered": "",
                        "common": "",
                        "best_other": "",
                        "best_cycle": "",
                        "rank": "",
                        "orders": 6,
                        "wins": 0,
                        "rail": int(rails),
                        "gate": 0,
                    }
                    cycle = {"gate": 0}
                else:
                    stats = p.metrics(*ev[:4], rails)
                    cycle = p.metrics(ev[0][:, [2, 0, 1]], ev[1], ev[2], ev[3], rails)
                result = dict(
                    mode=mode,
                    shift=shift,
                    device=dev,
                    unavailable=int(ev is None),
                    **stats,
                    cycle_gate=cycle["gate"],
                )
                both.append(result)
                rows.append(result)
    p.table(dest / "planted.tsv", rows)
    summary = []
    for mode in CONDITIONS:
        rr = [r for r in rows if r["mode"] == mode]
        parts = [rr[::2], rr[1::2]]
        out = {"mode": mode, "n": len(SHIFTS)}
        for flag in ("rail", "gate", "cycle_gate"):
            for dev, part in zip(p.DEV, parts):
                out[dev + "_" + flag] = sum(s[flag] for s in part)
            out["joint_" + flag] = sum(a[flag] * b[flag] for a, b in zip(*parts))
        out["any_rail"] = sum(max(a["rail"], b["rail"]) for a, b in zip(*parts))
        out["missing"] = sum(
            max(a["unavailable"], b["unavailable"]) for a, b in zip(*parts)
        )
        summary.append(out)
    p.table(dest / "controls.tsv", summary)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
