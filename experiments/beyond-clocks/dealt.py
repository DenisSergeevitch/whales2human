"""How much does the score of beyond.py leave when nobody follows anybody? Written after the review of 25 December 2026.
dealt.py D HOURS [WORLDS]   every whale's dive lengths change places within blocks of HOURS, every start stays where it was"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beyond as b  # noqa: E402


def deal(s, hours, rng, fit=True):
    """lengths in new places, and which dives kept their own. fit: a dive has to end before the whale's next one begins"""
    out, own = {}, {}
    for t, x in s.length.items():
        at, room = np.arange(len(x)), np.r_[np.diff(s.start[t]), np.inf]
        block = np.floor(s.start[t] / 60 / hours + rng.random()).astype(int)
        for k in (np.flatnonzero(block == v) for v in np.unique(block)):
            if not fit:
                at[k] = rng.permutation(k)
                continue
            for _ in range(8 * len(k)):
                i, j = rng.choice(k, 2)
                if x[at[i]] < room[j] and x[at[j]] < room[i]:
                    at[i], at[j] = at[j], at[i]
        out[t], own[t] = x[at], at == np.arange(len(x))
    return out, own


def main():
    hours, worlds = float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 300
    seas = b.load(sys.argv[1])
    cases = [(s, *c) for s in seas for c in s.cases]
    gulf, first = np.array([c[0] is seas[1] for c in cases]), min(v[0] for v in seas[1].start.values())
    block = np.array([f"half day {int((s.start[a][i] - first) // 720)}" if s is seas[1] else day for s, day, a, i, _, _ in cases])     # the mistake of beyond.py put right
    after = lambda s, t, d: s.start[t][d + 1] if d + 1 < len(s.start[t]) else np.nan
    soon = np.array([abs(after(s, a, i) - after(s, w, j)) <= b.NEAR for s, _, a, i, w, j in cases])     # they also begin their next dives within five minutes of each other
    real = np.concatenate([s.rivals() for s in seas])
    ok, y, left = ~np.isnan(real[:, 3]), real[:, 0], real[:, 0] - real[:, 3]
    got = {}
    for fit in (True, False):
        rng, hit, kept, form = np.random.default_rng(int(hours)), [], [], []
        for _ in range(worlds):
            L, own = zip(*[deal(s, hours, rng, fit) for s in seas])
            r = np.concatenate([s.rivals(x) for s, x in zip(seas, L)])
            hit.append(r[:, 0])
            form.append(r[:, 0] - r[:, 3])
            kept.append(np.concatenate([[o[a][i] and o[w][j] for _, a, i, w, j in s.cases] for s, o in zip(seas, own)]))
        got[fit] = [np.array(v) for v in (hit, kept, form)]
    print(f"LENGTHS DEALT ANEW WITHIN BLOCKS OF {hours:g} HOURS, {worlds} worlds. In 100 pairs")
    for name, k in (("all pairs", ok), ("four near whales", ok & gulf), ("outside the Gulf of California", ok & ~gulf)):
        hit, kept, form = [v[:, k] for v in got[True]]
        null = np.nanmean(form, 1)
        a = b.tell(y[k] - hit.mean(0), block[k])
        n = ~kept.all(0)
        c = b.tell((y[k] - np.where(kept, 0, hit).sum(0) / np.maximum((~kept).sum(0), 1))[n], block[k][n])
        print(f"   {name}: {k.sum()} pairs, together {100 * y[k].mean():.1f}. Expected by the formula {100 * real[k, 3].mean():.1f}, by dealing {100 * hit.mean():.1f}, if dealt freely {100 * got[False][0][:, k].mean():.1f}")
        print(f"      left by dealing {a[0]:+.1f} ({a[1]:+.1f} to {a[2]:+.1f}); without the {kept.mean():.0%} in which both kept their own length {c[0]:+.1f} ({c[1]:+.1f} to {c[2]:+.1f})")
        print(f"      the formula leaves {100 * left[k].mean():+.1f} in the record and {100 * null.mean():+.1f} in dealt worlds (as much as in the record in {(1 + (null >= left[k].mean() - 1e-9).sum()) / (worlds + 1):.3f}), "
              f"{100 * np.nanmean(got[False][2][:, k]):+.1f} if dealt freely")
        for word, q in (("next dives begun within 5 minutes of each other", soon[k]), ("next dives further apart or unknown", ~soon[k])):
            print(f"      {word}: {q.sum()} pairs, together {100 * y[k][q].mean():.0f}, by the formula {100 * real[k, 3][q].mean():.0f}, by dealing {100 * hit[:, q].mean():.0f}")


if __name__ == "__main__":
    main()
