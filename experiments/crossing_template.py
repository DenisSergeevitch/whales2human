"""Post hoc paired waveform comparison. Requires only the operator's batch."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys

import numpy as np

signal = runpy.run_path(str(Path(__file__).with_name("crossing_repeat.py")))


def rho(query, candidate):
    # Candidate contains the extra 30 samples on each side for alignment.
    windows = np.lib.stride_tricks.sliding_window_view(candidate, 180, axis=0)
    y = windows - windows.mean(axis=2, keepdims=True)
    x = query.T - query.T.mean(axis=1, keepdims=True)
    den = np.linalg.norm(x, axis=1) * np.linalg.norm(y, axis=2)
    if np.any(den == 0):
        raise ValueError("Flat waveform")
    return np.max(np.mean(abs(np.sum(x*y, axis=2) / den), axis=1))


def score(batch):
    keys = {}
    with (batch/"key.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            x = signal["pcm"](batch/"masked"/(row["id"]+".wav"))
            keys[int(row["line"]), row["arm"]] = (
                int(row["target"]), round(120*Decimal(row["signed_gap"])),
                signal["filtered"](x, 3000, 30000))
    ids = sorted(i for i, arm in keys if arm == "close")
    if len(ids) != 13 or len(keys) != 26:
        raise ValueError("Expected 13 pairs")
    print("line gap_frames r_first rank_first r_rival rank_rival ratio_close ratio_isolated pattern")
    for i in ids:
        delay = keys[i, "close"][1]

        def cut(k, arm, loc, pad=0):
            center, _, y = keys[k, arm]
            a = center + loc
            return y[a-90-pad:a+90+pad]

        def rank(loc):
            z = cut(i, "close", loc)
            scores = {j: rho(z, cut(j, "isolated", loc, 30)) for j in ids}
            return scores[i], 1+sum(s > scores[i] for s in scores.values())

        def ratio(arm):
            return np.linalg.norm(cut(i, arm, delay))/np.linalg.norm(cut(i, arm, 0))

        first, at = rank(0)
        second, after = rank(delay)
        close, isolated = ratio("close"), ratio("isolated")
        print(i, delay, round(first, 6), at, round(second, 6), after,
              round(close, 6), round(isolated, 6), int(at == 1 and after > 1 and close > isolated))


if __name__ == "__main__":
    score(Path(sys.argv[1]))
