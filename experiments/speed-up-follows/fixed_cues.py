"""Score the speed-ups with both real cue sets kept and only the outcomes shifted.

    python3 fixed_cues.py pairs.csv

``score.py`` shifts the speed-ups of the second whale of a pair. Those
speed-ups are outcomes in one direction and cues in the other, so its
shifted worlds count a slightly different set of cues. @siriusfreak found
this in review of pull request 2410. Here the cues of both whales stay at
their real times, and the speed-ups of the other whale move.
"""

import csv
import sys

import numpy as np
from score import DRAWS, EARLY, LATE, SEED, SHIFT_MIN, followed


def wrap(times: np.ndarray, start: float, end: float, shift: float) -> np.ndarray:
    """Move the times by ``shift`` seconds and wrap them inside the span."""
    return np.sort(start + (times - start + shift) % (end - start))


def main() -> None:
    """Print the counts of both windows against the shifted outcomes."""
    with open(sys.argv[1], newline="") as source:
        pairs = [
            (
                float(row["start"]),
                float(row["end"]),
                np.array(row["onsets_a"].split(), float),
                np.array(row["onsets_b"].split(), float),
            )
            for row in csv.DictReader(source)
        ]
    for window in (EARLY, LATE):
        rng = np.random.default_rng(SEED)
        cues = hits = 0
        for _, end, first, second in pairs:
            for a, b in ((first, second), (second, first)):
                n, h = followed(a, b, end, window)
                cues, hits = cues + n, hits + h
        null = np.zeros(DRAWS)
        for d in range(DRAWS):
            for start, end, first, second in pairs:
                # One shift for a pair, as in score.py.
                shift = SHIFT_MIN + rng.random() * (end - start - 2 * SHIFT_MIN)
                null[d] += followed(
                    first, wrap(second, start, end, shift), end, window
                )[1]
                null[d] += followed(
                    second, wrap(first, start, end, shift), end, window
                )[1]
        far = np.abs(null - null.mean()) >= abs(hits - null.mean())
        print(
            f"{window[0]:g} to {window[1]:g} s: {cues} cues, {hits} followed, "
            f"{null.mean():.1f} expected, {100 * (hits - null.mean()) / cues:+.1f} points, "
            f"p = {(1 + far.sum()) / (DRAWS + 1):.3f}"
        )


if __name__ == "__main__":
    main()
