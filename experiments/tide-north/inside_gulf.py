"""After the score, no vote: 85 km inside the Gulf @abarsegov saw the swing in one year of three (../tide/inside.txt, from his tracks). If whales took on as much of the current there as at
the Northeast Channel, how often would so little be seen as in the other years? His drifts are shuffled among the whales of a recorder and get a tide in a random direction

  python3 inside_gulf.py"""

import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tide"))
os.chdir(HERE.parent / "tide")
import reads

M2, TRIES = 12.4206012, 1000
CURRENT, NARROW = 0.50 / 0.62, 0.13  # long axis in midwater there over that at the channel, and short over long axis there: ../tide/second-model.txt


def main():
    rng, shift = np.random.default_rng(1), lambda day: rng.uniform(0, 7200, day.max() + 1)[day]
    _, unit, day, hour, bearing, drift = reads.one_recording([f"../aeon/{x}tracks.csv.gz" for x in ("inner-", "course-", "sides-", "last-", "")])
    found = {}
    for u in np.unique(unit):
        if u.startswith(("aeon1", "aeon2")):
            k = unit == u
            d = np.unique(day[k], return_inverse=True)[1]
            chance = np.mean([reads.share(hour[k] + shift(d), bearing[k], drift[k]) for _ in range(500)])
            found[u] = hour[k], bearing[k], drift[k], reads.share(hour[k], bearing[k], drift[k]), chance
    channel = [v for u, v in found.items() if u.startswith("aeon1")]
    more = np.average([seen - chance for *_, seen, chance in channel], weights=[len(v[0]) for v in channel])
    print(f"at the channel the tide explains {more:.1%} of the drifts beyond chance, so {more * CURRENT**2:.1%} is expected inside")
    for u, (h, b, z, seen, chance) in found.items():
        if u.startswith("aeon1"):
            continue
        made = []
        for _ in range(TRIES):
            a, p = np.radians(b) + rng.uniform(0, 2 * np.pi), 2 * np.pi * h / M2 + rng.uniform(0, 2 * np.pi)
            swing = np.cos(a) * np.cos(p) + rng.choice([-1, 1]) * NARROW * np.sin(a) * np.sin(p)
            part = more * CURRENT**2
            made.append(reads.share(h, b, rng.permutation(z) + swing * np.sqrt(part / (1 - part)) * z.std() / swing.std()))
        made = np.array(made)
        print(
            f"{u}: {len(h)} whales, the tide explains {seen:.1%}, by chance {chance:.1%}. With as much of the current as at the channel {np.median(made):.1%}",
            end=" ",
        )
        print(
            f"({np.percentile(made, 5):.1%} to {np.percentile(made, 95):.1%}), so little or less in {(made <= seen).mean():.1%} of tries, so much or more in {(made >= seen).mean():.1%}"
        )


if __name__ == "__main__":
    main()
