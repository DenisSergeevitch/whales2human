"""Replay the pinned Python detector on the frozen synthetic inputs."""

import hashlib
import subprocess
import types

import numpy as np


PIN = "4033bfba6c847cfc287581e8d2bbcbb09cbef33b:tools/raven-detector/raven_detector.py"
SHA256 = "384dfa2e8338be10763549ef4884b75fa45c5055b5aa212efb8d5938e9c5981c"
RATE = 16000
TARGET = 4104 / RATE


def detector():
    source = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(source).hexdigest() != SHA256:
        raise ValueError("Pinned detector differs from the plan")
    module = types.ModuleType("pinned_raven_detector")
    exec(compile(source, PIN, "exec"), module.__dict__)
    return module


def samples(split=64000, burst=True):
    index = np.arange(64000)
    amplitude = np.full(len(index), 10000)
    if burst:
        amplitude[4000:4208] = 16000
    amplitude[split:] = 7000
    return np.rint(amplitude * np.sin(2 * np.pi * 2500 * index / RATE)).astype("<i2")


def inputs():
    panels = {
        "steady": samples(),
        "quiet": samples(24000),
        "no_burst": samples(24000, burst=False),
        "late_step": samples(33600),
        "earlier_step": samples(22400),
        "later_step": samples(27200),
    }
    for name, split in (("quiet", 24000), ("late_step", 33600),
                        ("earlier_step", 22400), ("later_step", 27200)):
        assert panels["steady"][:split].tobytes() == panels[name][:split].tobytes()
        assert panels["steady"][split:].tobytes() != panels[name][split:].tobytes()
    return panels


def targets():
    raven = detector()
    settings = raven.settings(RATE, 1400, 4000, 0.008125, 0.0325, 0.0325,
                              512, 26, 2, 0.496, 20, 70, 5)
    result = {}
    for name, sound in inputs().items():
        rows = raven.detect(sound, settings)
        result[name] = rows[(rows[:, 0] <= TARGET) & (TARGET < rows[:, 1])]
    return result


def main():
    result = targets()
    for name, rows in result.items():
        print(f"{name}: {len(rows)} target selections")
        for begin, end, occupancy in rows:
            print(f"  {begin:.9f} {end:.9f} {occupancy:.6f}")
    steady, quiet, no_burst, late = (
        len(result[name]) for name in ("steady", "quiet", "no_burst", "late_step")
    )
    if no_burst or late:
        print("inconclusive: control selected the target")
    elif (steady, quiet) == (0, 1):
        print("deadline witness: 1.237 s after the planted burst ended")
    elif steady == quiet:
        print("no witness at the planned deadline")
    else:
        print("inconclusive: disagreement against the planned direction")


if __name__ == "__main__":
    main()
