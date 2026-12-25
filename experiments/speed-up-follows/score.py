"""Score whether a speed-up of one whale follows that of another.

    python3 score.py pairs.csv [more.csv ...] [options]

The script reads the tables that ``trains.py`` made and needs no audio.

Options:
    --early LO HI     the window after a cue in seconds, default 3 30
    --apart DEGREES   keep the pairs at least this far apart
    --skip FILE       leave out the recorder-days listed in FILE, one
                      ``recorder,YYYYMMDD`` on each line
    --plant           also report how often a planted follower is found
"""

import csv
import sys
from typing import NamedTuple

import numpy as np

EARLY = (3.0, 30.0)
LATE = (63.0, 90.0)
# Seconds. The smallest shift of the null.
SHIFT_MIN = 45.0
DRAWS = 2000
SEED = 20261223

Pair = tuple[float, float, np.ndarray, np.ndarray]


class Result(NamedTuple):
    """Counts for each pair and the two-sided p of their total."""

    n: np.ndarray
    h: np.ndarray
    exp: np.ndarray
    p: float


def followed(
    cues: np.ndarray, other: np.ndarray, end: float, window: tuple[float, float]
) -> tuple[int, int]:
    """Count the cues and the cues that the other whale follows.

    A cue counts when its whole window lies before ``end``.
    """
    cues = cues[cues + window[1] <= end]
    if not len(cues) or not len(other):
        return len(cues), 0
    low = np.searchsorted(other, cues + window[0])
    high = np.searchsorted(other, cues + window[1], side="right")
    return len(cues), int((high > low).sum())


def tally(
    pairs: list[Pair], shifts: np.ndarray, window: tuple[float, float]
) -> tuple[np.ndarray, np.ndarray]:
    """Count the cues and the followed cues of each pair.

    Each whale gives the cues in turn.

    :param shifts: Seconds by which the speed-ups of the second whale
        of each pair move. They wrap inside the common span.
    """
    cues = np.zeros(len(pairs), int)
    hits = np.zeros(len(pairs), int)
    for k, (start, end, first, second) in enumerate(pairs):
        moved = np.sort(start + (second - start + shifts[k]) % (end - start))
        n1, h1 = followed(first, moved, end, window)
        n2, h2 = followed(moved, first, end, window)
        cues[k], hits[k] = n1 + n2, h1 + h2
    return cues, hits


def test(
    pairs: list[Pair],
    window: tuple[float, float],
    rng: np.random.Generator,
    draws: int = DRAWS,
) -> Result:
    """Compare the followed cues with those under shifted times.

    :returns: The cues ``n``, the followed cues ``h`` and their mean
        under the shifts ``exp``.
    """
    cues, hits = tally(pairs, np.zeros(len(pairs)), window)
    span = np.array([end - start for start, end, _, _ in pairs])
    null = np.zeros((draws, len(pairs)))
    for d in range(draws):
        shifts = SHIFT_MIN + rng.random(len(pairs)) * (span - 2 * SHIFT_MIN)
        null[d] = tally(pairs, shifts, window)[1]
    total = null.sum(1)
    far = np.abs(total - total.mean()) >= abs(hits.sum() - total.mean())
    return Result(cues, hits, null.mean(0), float((1 + far.sum()) / (draws + 1)))


def plant(pairs: list[Pair], share: float, rng: np.random.Generator) -> list[Pair]:
    """Add a speed-up of the other whale after a share of the cues."""
    planted = []
    for start, end, first, second in pairs:
        extra = []
        for cues in (second, first):
            chosen = cues[rng.random(len(cues)) < share]
            late = chosen + rng.uniform(*EARLY, len(chosen))
            extra.append(late[late <= end])
        planted.append(
            (
                start,
                end,
                np.sort(np.r_[first, extra[0]]),
                np.sort(np.r_[second, extra[1]]),
            )
        )
    return planted


def _check() -> None:
    rng = np.random.default_rng(1)
    pairs = [
        (0.0, 500.0, np.sort(rng.uniform(0, 500, 6)), np.sort(rng.uniform(0, 500, 6)))
        for _ in range(150)
    ]
    assert test(pairs, EARLY, rng, 300).p > 0.01
    found = test(plant(pairs, 0.3, rng), EARLY, rng, 300)
    assert found.p < 0.01 and found.h.sum() > found.exp.sum()
    print("ok")


def _report(label: str, result: Result) -> tuple[int, int, float]:
    n, h, e = result.n.sum(), result.h.sum(), result.exp.sum()
    print(
        f"{label}: {n} cues, {h} followed, {e:.1f} expected, "
        f"{100 * (h - e) / max(n, 1):+.1f} points, p = {result.p:.3f}"
    )
    return n, h, e


def main() -> None:
    """Print the counts, the test and the checks."""
    args = sys.argv[1:]
    if not args:
        _check()
        return
    early = EARLY
    if "--early" in args:
        i = args.index("--early")
        early = (float(args[i + 1]), float(args[i + 2]))
    apart = float(args[args.index("--apart") + 1]) if "--apart" in args else 0.0
    skip: set[str] = set()
    if "--skip" in args:
        with open(args[args.index("--skip") + 1]) as source:
            skip = {line.strip() for line in source}
    pairs: list[Pair] = []
    days: list[str] = []
    recordings: set[str] = set()
    skip_file = args[args.index("--skip") + 1] if "--skip" in args else None
    for path in [a for a in args if a.endswith(".csv") and a != skip_file]:
        with open(path, newline="") as source:
            for row in csv.DictReader(source):
                day = f"{row['recorder']},{row['recording'].split('.')[1][:8]}"
                if day in skip or float(row["apart"]) < apart:
                    continue
                pairs.append(
                    (
                        float(row["start"]),
                        float(row["end"]),
                        np.array(row["onsets_a"].split(), float),
                        np.array(row["onsets_b"].split(), float),
                    )
                )
                days.append(day)
                recordings.add(row["recording"])
    day_of = np.array(days)
    rng = np.random.default_rng(SEED)
    result = test(pairs, early, rng)
    print(
        f"{len(recordings)} recordings, {len(pairs)} pairs, "
        f"{len(set(days))} recorder-days, "
        f"{sum(len(a) + len(b) for _, _, a, b in pairs)} speed-ups"
    )
    n, _, _ = _report(f"{early[0]:g} to {early[1]:g} s", result)
    names = sorted(set(days))
    excess = np.array([(result.h - result.exp)[day_of == d].sum() for d in names])
    cues = np.array([result.n[day_of == d].sum() for d in names])
    draws = rng.integers(0, len(names), (4000, len(names)))
    points = 100 * excess[draws].sum(1) / np.maximum(cues[draws].sum(1), 1)
    low, high = np.percentile(points, [2.5, 97.5])
    heaviest = names[int(cues.argmax())]
    print(
        f"95% interval over recorder-days: {low:+.1f} to {high:+.1f} points. "
        f"{(cues > 0).sum()} days have cues. {heaviest} holds "
        f"{100 * cues.max() / max(n, 1):.0f}% of them."
    )
    keep = [k for k, d in enumerate(days) if d != heaviest]
    _report("without that day", test([pairs[k] for k in keep], early, rng))
    _report(f"{LATE[0]:g} to {LATE[1]:g} s", test(pairs, LATE, rng))
    if "--plant" in args:
        for share in (0.05, 0.1, 0.2):
            found = np.mean(
                [
                    test(plant(pairs, share, rng), early, rng, 300).p <= 0.05
                    for _ in range(100)
                ]
            )
            print(
                f"planted follower after {share:.0%} of cues: "
                f"found in {100 * found:.0f} of 100 trials"
            )


if __name__ == "__main__":
    main()
