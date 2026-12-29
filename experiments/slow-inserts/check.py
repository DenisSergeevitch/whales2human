"""Independent check: predict distant losses directly from raw energy and noise.

Take the saved positions and direction assignments as given. No detector, direction
fit, replay imports or rescoring of edited peaks. Reconstruct only affected seconds.
"""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfilt

F = 16000
SOS = butter(4, [2000, 7600], btype="bandpass", fs=F, output="sos")
HERE = Path(__file__).resolve().parent


def decode(folder, name):
    buf = (folder / (name + ".pcm")).read_bytes()
    receipt = sha256(buf).hexdigest() + "  " + name + ".pcm"
    assert receipt in (HERE / "ranges.sha256").read_text().splitlines()
    packed = np.frombuffer(buf, "u1").reshape(-1, 3)
    b = np.zeros((len(packed), 4), "u1")
    b[:, 1:] = packed
    return b.view("<i4").reshape(-1, 4).astype("f4") / np.float32(2**31)


def energy(x):
    return (sosfilt(SOS, x, axis=0).astype("f4").astype(float)**2).sum(axis=1)


def median(p):
    # p starts 100 ms before the second. Centre each eight-sample block at 0,8,...
    return np.median(p[1596:17596].reshape(-1, 8).mean(axis=1))


def check(folder, out):
    with (out / "dates.csv").open() as f:
        dates = {x["week"]: x for x in csv.DictReader(f)}
    raw = {w: decode(folder, d["recording"]) for w, d in dates.items()}
    peak_count = checked = predicted = observed = errors = 0
    examples = []
    with (out / "trials.csv").open() as f:
        for row in csv.DictReader(f):
            w, j = row["host"], row["donor"]
            d = dates[j]
            pairs = [tuple(map(int, x.split("/"))) for x in d["series"].split()]
            shift = (16 + int(row["phase"])) * 2000 - pairs[0][0]
            a2 = pairs[1][0] + shift
            edits = [p + shift for s, p in pairs if s + shift <= a2 + 371200]
            radius = int(row["ms"]) * 8
            offset = shift + (int(float(d["a"])) - 125) * F + (32000 if row["kind"] == "prior" else 0)
            field = [int(p) for p in dates[w]["field"].split()]
            at_risk = [p for p in field if 43200 < p - a2 <= 363200
                       and all(abs(c - p) > F//4 for c in edits)]
            peak_count += len(at_risk)
            by_power = set()
            for sec in sorted({p // F for p in at_risk}):
                t = sec * F
                # Include a 100 ms guard and the left half of the next energy block.
                left, right = t - 1600, t + F + 4
                overlap = [c for c in edits if c + radius > left and c - radius < right]
                if not overlap:
                    continue
                host = raw[w][43*F+left:43*F+right]
                mixed = host.copy()
                for c in overlap:
                    a, b = max(c - radius, left), min(c + radius, right)
                    ramp = np.minimum(np.arange(a, b) - (c-radius), (c+radius-1) - np.arange(a, b))
                    gain = np.sin(0.5 * np.pi * np.minimum(1, ramp / 79))**2
                    mixed[a-left:b-left] += raw[j][a-offset:b-offset] * gain.astype("f4")[:, None]
                orig, changed = energy(host), energy(mixed)
                nf0, nf1 = median(orig), median(changed)
                for p in at_risk:
                    if p // F != sec:
                        continue
                    checked += 1
                    loc = slice(p-left-4, p-left+4)
                    assert np.array_equal(host[loc], mixed[loc])
                    h0, h1 = orig[loc].mean(), changed[loc].mean()
                    assert 10*np.log10(h0/nf0) > 11.8
                    if 10*np.log10(h1/nf1) <= 11.8:
                        by_power.add(p)
                        if row["kind"] == "slow" and radius == 3200:
                            examples.append((min(abs(p-c) for c in edits) / F, w, j, row["phase"],
                                             p, 10*np.log10(h0/nf0), 10*np.log10(h1/nf1)))
            actual = set(map(int, row["samples"].split()))
            observed += len(actual)
            predicted += len(by_power)
            errors += len(by_power ^ actual)
    print("Distant opportunities, near edited seconds, predicted, rescued, disagreements",
          peak_count, checked, predicted, observed, errors)
    for dist, w, j, phase, p, pre, post in sorted(examples, reverse=True)[:5]:
        print(f"{dist:.6f} s host {w} donor {j} phase {phase} sample {p} SNR {pre:.4f} -> {post:.4f} dB")


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
