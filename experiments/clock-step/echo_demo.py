"""Generate two in-memory synthetic channels. Requires NumPy only."""
import argparse
import json
import numpy as np
from detector import detect_audio


def example(mode, seed=443):
    rng = np.random.default_rng(seed)
    n = 64*60000
    k = n//2
    delay = 67*60
    # Short synthetic impulses, irregular onset times, independent recorder noise.
    pulses = np.zeros(n, np.float32)
    for start in range(60000, n-60000, 6000):
        pos = start + rng.integers(0, 4000)
        pulses[pos:pos+4] = [.44, -.44, .44, -.44]
    a = pulses + .017*rng.standard_normal(n, dtype=np.float32)
    echo = np.zeros_like(pulses)
    echo[delay:] = pulses[:-delay]
    b = .017*rng.standard_normal(n, dtype=np.float32)
    b[:k] += pulses[:k] + .23*echo[:k]
    if mode in ("switch","both"):
        b[k:] += .23*pulses[k:] + echo[k:]
    else:
        b[k:] += pulses[k:] + .23*echo[k:]
    if mode in ("jump","both"):
        b = np.concatenate((b[:k], np.zeros(delay, dtype=np.float32), b[k:]))
    return a,b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("switch","jump","both","steady"))
    args = parser.parse_args()
    print(json.dumps(detect_audio(*example(args.mode)), indent=2))
