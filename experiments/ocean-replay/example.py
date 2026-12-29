"""An external picker for exported synthetic inputs, no answer key required."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks


def predict(samples):
    # Replace this function to test a different peak detector or full method.
    return find_peaks(abs(samples[0]), height=.075, distance=960)[0].tolist()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    predictions = {p.stem: predict(np.load(p, allow_pickle=False))
                   for p in sorted(args.folder.glob("*.npy"))}
    if not predictions:
        parser.error("No arrays found")
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(predictions, f)
        f.write("\n")
