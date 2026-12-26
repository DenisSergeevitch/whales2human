"""Checks chosen AFTER the score of duet.py. None changes the verdict.

usage: python3 -I after.py worlds NOTES_CSV RUNS   # made-up worlds only: what each explanation predicts
       python3 -I after.py real   NOTES_CSV        # the real tracks beside those worlds

A true reaction works forward in time: the note comes, then the listener's next note moves.
Loss by the finder has no direction: a note is lost if it is close to another one, before or after.
So the pull is taken twice, on the table as it is and on the table with time turned round.
Lost notes should give the same pull both ways, a reaction a stronger one forward.

Reading fixed before the real backward pull was looked at, after 60 made-up worlds of each kind:
- speaks for a reaction: at most 5% of the worlds with the measured loss reach the real forward pull, and at most 5% reach the real difference;
- speaks for lost notes: the difference is below what 95% of the worlds with a reaction up to 0.2 s give;
- otherwise open. Worlds with twice the loss are shown beside it.
"""
import os, sys, warnings
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duet

LOSS = {"measured loss": 0, "twice": 1, "3 times": 1.5, "4 times": 2}


def lose_as_measured(tr, rng):
    """The measured extra loss, by seconds past the meeting zone (duet.py missing, less 6.2%)."""
    edge = np.array([-np.inf, -20, -6, -2, 0, 2, 4, 6, np.inf])
    extra = np.array([.065, .023, .068, .108, .060, .028, .010, 0])
    gone = [np.zeros(len(q[0]), bool) for q in tr]
    for i, j in duet.overlaps(tr):
        z, d = duet.past_meeting(*tr[i], *tr[j])
        g = (tr[i][0] >= tr[j][0][0] - 30) & (tr[i][0] <= tr[j][0][-1] + 30) & (d < duet.DMAX)
        gone[i] |= g & (rng.random(len(z)) < extra[np.searchsorted(edge, z, side="right") - 1])
    return [tuple(z[~g] for z in q) for q, g in zip(tr, gone) if (~g).sum() > 20]


def back(tr):
    return [(-q[0][::-1], q[1][::-1], q[2][::-1]) for q in tr]


def both(tr):
    out = []
    for t in (tr, back(tr)):
        z = duet.table(t, duet.overlaps(t))
        out.append(duet.pull(z[0], z[1]))
    return np.array(out)


def world(tr, name, rng):
    t = duet.cut(tr, rng)
    if name == "no link":
        return t
    if name == "measured loss":
        return lose_as_measured(t, rng)
    if name in LOSS:
        return duet.lose(t, rng, LOSS[name])
    return duet.sing(t, float(name.split()[-1]), np.pi, rng=rng)


NAMES = ["no link", *LOSS, "reaction up to 0.1", "reaction up to 0.2", "reaction up to 0.3"]


def worlds(tr, runs):
    got = {}
    for name in NAMES:
        rng = np.random.default_rng([11, *name.encode()])
        got[name] = B = np.array([both(world(tr, name, rng)) for _ in range(runs)])
        f, g = np.hypot(*B[:, 0].T), np.hypot(*B[:, 1].T)
        q = np.quantile(f - g, [.05, .95])
        print(f"{name:20s} forward {f.mean():.3f} s (95% below {np.quantile(f, .95):.3f}; cos {B[:, 0, 0].mean():+.3f}, sin {B[:, 0, 1].mean():+.3f}) | "
              f"backward {g.mean():.3f} (cos {B[:, 1, 0].mean():+.3f}, sin {B[:, 1, 1].mean():+.3f}) | "
              f"forward less backward {(f - g).mean():+.3f} (90% of worlds {q[0]:+.3f} to {q[1]:+.3f})", flush=True)
    return got


if __name__ == "__main__":
    np.seterr(all="ignore")
    warnings.simplefilter("ignore")
    tr = duet.load(sys.argv[2])
    if sys.argv[1] == "worlds":
        worlds(tr, int(sys.argv[3]))
    if sys.argv[1] == "real":
        B = both(tr)
        f, g = np.hypot(*B.T)
        print(f"real: forward {f:.3f} s (cos {B[0, 0]:+.3f}, sin {B[0, 1]:+.3f}), backward {g:.3f} (cos {B[1, 0]:+.3f}, sin {B[1, 1]:+.3f}), "
              f"forward less backward {f - g:+.3f}")
        for name, W in worlds(tr, 400).items():
            a, b = np.hypot(*W[:, 0].T), np.hypot(*W[:, 1].T)
            print(f"  {name}: forward pull at least as large as the real one in {(a >= f).mean():.3f}, "
                  f"difference at least as large in {(a - b >= f - g).mean():.3f}, at most as large in {(a - b <= f - g).mean():.3f}")
