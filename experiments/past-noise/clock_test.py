"""Post hoc clock challenge. Keep the same mixtures and change the time grid only."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import (FS, HERE, RULES, calibration, detect, index, matched,
                 mixture, rows, sample, waveform, write)

CLOCKS = [(p, rule) for p in (0, 8000) for rule in RULES]


def pair(job):
    a, b, folder, pcm = job
    cfg = rows(HERE.parent / "whale-minutes" / "recorders.csv")
    cal = calibration(next(r for r in cfg if r["recorder"] == a["site"]))
    x, y = (waveform(r, folder, pcm) for r in (a, b))
    ca, pa = zip(*(detect(x, cal, rule, pad) for pad, rule in CLOCKS))
    cb, pb = zip(*(detect(y, cal, rule, pad) for pad, rule in CLOCKS))
    out, targets = [], []
    for r, u, v, base, gain in ((a, x, y, ca, np.sqrt(pa[0]/pb[0])),
                                (b, y, x, cb, np.sqrt(pb[0]/pa[0]))):
        key = dict(pair=r["id"], host=r["recording"])
        t = base[0][0]
        common = np.logical_and.reduce([matched(base[0], other) for other in base])
        targets.append(dict(**key, samples=" ".join(map(str, t[common]))))
        counts = [dict(**key, offset=p, rule=q, n=0, lost=0, all_n=0,
                       all_lost=0, exposed=0, exposed_lost=0) for p, q in CLOCKS]
        for phase in range(6):
            z = mixture(u, v, gain, phase)
            at = index(t, phase, -8000, 4000)
            for lo, hi in [(12000, FS), (FS, 2*FS), (2*FS, 3*FS), (3*FS, 4*FS)]:
                at |= index(t, phase, lo, hi)
            for record, (pad, rule) in zip(counts, CLOCKS):
                mixed, _ = detect(z, cal, rule, pad)
                gone = ~matched(base[0], mixed)
                record["n"] += int((at & common).sum())
                record["lost"] += int((at & common & gone).sum())
                record["all_n"] += int(at.sum())
                record["all_lost"] += int((at & gone).sum())
                if not pad and rule != "three":
                    lo = 0 if rule == "current" else FS
                    at_risk = common & at & index(t, phase, lo, lo+FS)
                    record["exposed"] += int(at_risk.sum())
                    record["exposed_lost"] += int((at_risk & gone).sum())
        out.extend(counts)
    print("finished", a["id"], flush=True)
    return out, targets


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("audio", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--pcm", action="store_true")
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    inputs = sample()
    jobs = [(a, b, args.audio, args.pcm) for a, b in zip(inputs[::2], inputs[1::2])]
    with ProcessPoolExecutor(args.workers) as pool:
        data = list(pool.map(pair, jobs))
    args.out.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(["clock", "clock-anchors"]):
        write(args.out / (name+".csv"), [r for batch in data for r in batch[i]])
