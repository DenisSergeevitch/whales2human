"""Count target intervals from direct Fourier sums and the sorted noise rank."""

import os
from pathlib import Path
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import inputs, targets


def direct(sounds):
    window = 512
    sample = np.arange(window)
    bins = np.arange(44, 129)
    hann = (1 - np.cos(2 * np.pi * sample / window)) / 2
    basis = hann[:, None] * np.exp(-2j * np.pi * sample[:, None] * bins / window)
    windows = np.arange(1231)[:, None] * 26 + sample
    results = {}
    for name, sound in sounds.items():
        amplitudes = sound[windows] @ basis
        power = np.square(np.abs(amplitudes)).sum(axis=1)
        ordered = sorted(power)
        # With 1231 values the linear 20th-percentile rank is exactly 246.
        threshold = ordered[246] * (10 ** 0.5)
        above = power >= threshold
        assert not np.any(above[-20:]), f"First-block endpoint guard failed for {name}"

        hit_frames = np.flatnonzero(above)
        groups = np.split(hit_frames, np.where(np.diff(hit_frames) >= 21)[0] + 1)
        target_rows = []
        for group in groups:
            if not group.size:
                continue
            length = group[-1] - group[0] + 1
            if not 5 <= length <= 20 or group.size * 10 < length * 7:
                continue
            begin = (group[0] * 26 + 255.5) / 16000
            end = ((group[-1] + 1) * 26 + 255.5) / 16000
            if begin <= 4104 / 16000 < end:
                target_rows.append((begin, end, group.size / length))
        results[name] = np.array(target_rows).reshape(-1, 3)
        print(f"{name}: {len(target_rows)} direct at noise power {ordered[246]:.6e}")
    return results


def main():
    counts = direct(inputs())
    for name, replay in targets().items():
        np.testing.assert_allclose(counts[name], replay, atol=1e-12, rtol=0, err_msg=name)
    print(f"independent recount agreed on {len(counts)} files")


if __name__ == "__main__":
    main()
