"""After the score, no vote: do bearings swing with a tide at the other recorders of ../whale-minutes/minutes too? For each recorder with MANY tracks or more: how much of what is left
after a steady drift, a steady current and a recorder that turns with the tide goes with each period, and how much of it by chance, with every week moved by a phase of its own.
Then the recorders off the open coast together. Would we see a swing there, if it were as large as at the Northeast Channel, 3% of what is left, and ran in any direction?

  python3 elsewhere.py"""

import numpy as np
import tide_north as T

PERIODS = {"moon, 12.42 h": T.M2, "sun, 12.00 h": 12.0, "daily, 23.93 h": 23.9344696, "daily, 25.82 h": 25.8193417}
GULF = {"2022", "2023", "2024", "AE22023-705"}
MANY, REPS, LIKE_THERE = 150, 400, 0.03


def share(h, b, z, period, phase=0):
    a, p = np.radians(b), 2 * np.pi * h / period + phase
    base = np.stack([np.ones(len(h)), np.cos(a), np.sin(a), np.cos(p), np.sin(p)], 1)
    full = np.column_stack([base, *(f(a) * g(p) for f in (np.cos, np.sin) for g in (np.cos, np.sin))])
    left = lambda X: ((z - X @ np.linalg.lstsq(X, z, rcond=None)[0]) ** 2).sum()
    return 1 - left(full) / left(base)


def laid_over(h, b, z, rng):
    """The real drifts with a tide on top that is as narrow as that of the channel, turned to a random direction and hour"""
    a, p = np.radians(b) + rng.uniform(0, 2 * np.pi), 2 * np.pi * h / T.M2 + rng.uniform(0, 2 * np.pi)
    swing = np.cos(a) * np.cos(p) + 0.34 * np.sin(a) * np.sin(p)
    return z + swing * np.sqrt(LIKE_THERE / (1 - LIKE_THERE)) * z.std() / swing.std()


if __name__ == "__main__":
    rng, coast = np.random.default_rng(5), []
    for name in sorted(p.name.removesuffix(".csv.gz") for p in (T.HERE.parent / "whale-minutes" / "minutes").glob("*.csv.gz")):
        found = T.whales(name)
        if found.size == 0 or len(found[0]) < MANY:
            continue
        h, b, z, _ = found
        week = np.unique(h // 168, return_inverse=True)[1]
        line = f"{name:12s} {len(h):5d} tracks in {week.max() + 1:2d} weeks"
        for label, period in PERIODS.items():
            seen = share(h, b, z, period)
            chance = np.array([share(h, b, z, period, rng.uniform(0, 2 * np.pi, week.max() + 1)[week]) for _ in range(REPS)])
            line += f" | {label}: {seen:5.1%}, by chance {np.median(chance):5.1%}, p {(1 + (chance >= seen).sum()) / (REPS + 1):.3f}"
            if period == T.M2 and name not in GULF:
                coast.append((len(h), seen, chance, np.array([share(h, b, laid_over(h, b, z, rng), period) for _ in range(REPS)])))
        print(line, flush=True)
    n, seen, chance, planted = (np.array(x) for x in zip(*coast, strict=True))
    seen, chance, planted = (np.average(x, axis=0, weights=n) for x in (seen, chance, planted))
    limit = np.percentile(chance, 95)
    print(
        f"the {len(n)} recorders off the open coast together, {n.sum()} tracks, moon: {seen:.1%}, by chance {np.median(chance):.1%}, in 95% of draws below {limit:.1%},",
        end=" ",
    )
    print(
        f"p {(1 + (chance >= seen).sum()) / (REPS + 1):.3f}. A swing as large as at the channel would give {np.median(planted):.1%} and pass the limit in {(planted > limit).mean():.0%} of tries"
    )
