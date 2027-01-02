"""Compare the two descent samples in the T-5614 review, without fitting a model."""

import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def checked(path, expected):
    with open(path, "rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected input version for {Path(path).name}")
    return path


def recount(tags):
    # Block boundaries are fixed before the length cutoff. Index each descent
    # block once so the two samples can be compared even if a tag drops out.
    retained = {score.SHORTEST: set(), score.SHORTER: set()}
    for tag, (_, day, t, z) in tags.items():
        rows = score.blocks(t, z, shortest=score.SHORTER)
        rows = rows[score.down(rows)]
        clicks = np.rint(np.exp(rows[:, 3])).astype(int)
        for minimum, sample in retained.items():
            ids = np.flatnonzero(clicks >= minimum)
            if len(ids) < score.BLOCKS:
                continue
            lo, hi = np.percentile(rows[ids, 0], [10, 90])
            if np.exp(hi - lo) >= score.SPREAD:
                sample.update((tag, day, i, clicks[i]) for i in ids)

    for minimum, sample in retained.items():
        ntags = len({row[0] for row in sample})
        days = len({row[1] for row in sample})
        print(
            f"At least {minimum} clicks: {len(sample)} blocks, {ntags} tags, {days} days"
        )
    ten, five = retained[score.SHORTEST], retained[score.SHORTER]
    shared = {row[0] for row in ten} & {row[0] for row in five}
    print(f"Removed: {len(ten - five)}. Added: {len(five - ten)}.")
    counts = Counter(
        (
            "shared tags" if tag in shared else tag,
            "5–9" if n < score.SHORTEST else "10+",
        )
        for tag, _, _, n in five - ten
    )
    for (group, size), count in sorted(counts.items()):
        print(f"{group}, {size} clicks: {count}")


if __name__ == "__main__":
    clall, metadata = sys.argv[1:]
    recount(
        score.read(
            checked(
                clall,
                "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
            ),
            checked(
                metadata,
                "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
            ),
        )
    )
