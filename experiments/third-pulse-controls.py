"""Descriptive controls added after the T-187 paired replay."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import runpy
import wave

import numpy as np
from scipy.ndimage import uniform_filter1d


def alternate(root, may):
    transfer = runpy.run_path(str(Path(__file__).with_name("third-pulse-transfer.py")))
    chosen = "Focal1" if may else "CETI23"
    rows = []
    for group, f, i, status, v in transfer["cases"](root, may):
        if group != chosen or status:
            continue
        x = v["signal"].astype(float)
        x -= x.mean(1, keepdims=True)
        rate = v["rate"]
        radius = round(.001*rate)
        powers = []
        for k in (0, 1, 2):
            c = round(.003*rate) + round(.00335*k*rate)
            powers.append((x[:, c-radius:c+radius]**2).sum(1))
        np.testing.assert_allclose(10*np.log10(powers[2]/powers[0]), v["fixed"])
        v["middle"] = 10*np.log10(powers[2]/powers[1])
        rows.append((f, i, v))
    for mode in ("fixed", "middle"):
        print(chosen, mode, transfer["summary"](rows, mode))


def stereo(root):
    levels = runpy.run_path(str(Path(__file__).with_name("third-pulse-views.py")))["levels"]
    digest = sha256()
    seen, counts, gains = set(), Counter(), []
    for file in sorted(root.glob("[0-9]*.wav"), key=lambda p: int(p.stem)):
        with wave.open(str(file)) as f:
            if (f.getframerate(), f.getnchannels()) != (120000, 2):
                continue
            if f.getsampwidth() != 2:
                raise ValueError(file.name)
            x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
        digest.update(f"{file.name} {sha256(file.read_bytes()).hexdigest()}\n".encode())
        counts["total"] += 1
        counts["identical"] += int(np.array_equal(*x.T))
        a = x[:, 0].astype(float)
        energy = uniform_filter1d((a-a.mean())**2, 30)
        pos = 360+energy[360:-2040].argmax()
        key = x[pos-120:pos+120, 0].tobytes()
        if key in seen:
            counts["repeated"] += 1
            continue
        seen.add(key)
        pair = [levels(channel, 120000, pos/120000, 3.35) for channel in x.T]
        issue = next((reason for _, reason in pair if reason), "")
        if issue or not all(value[1] for value, _ in pair):
            counts[issue or "late"] += 1
            continue
        g = pair[1][0][0]-pair[0][0][0]
        gains.append(g)
        print(file.name, "gains", np.round(g, 4))
    if digest.hexdigest() != "069a18b798023facaccec397277379ea75d9e48435c414f96e79429ff050034d":
        raise ValueError("Check S07 stereo inputs")
    print("S07", counts, "eligible", len(gains))
    if len(gains) >= 2:
        a, b, c = np.array(gains).T
        for keep in (np.ones(len(a), bool), np.arange(len(a)) != np.argmax(abs(c-a)-abs(c-b))):
            print("stereo", keep.sum(), "MAE first and second",
                  abs(c-a)[keep].mean(), abs(c-b)[keep].mean(),
                  "better", (abs(c-a)[keep] > abs(c-b)[keep]).sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s04", type=Path)
    parser.add_argument("remote", type=Path)
    parser.add_argument("--stereo", type=Path)
    args = parser.parse_args()
    alternate(args.s04, True)
    alternate(args.remote, False)
    if args.stereo:
        stereo(args.stereo)
