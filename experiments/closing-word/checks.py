"""Planned checks of closing_word.py and a bootstrap range (added after the score). checks.py retag.csv"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import closing_word as C  # noqa: E402


def line(name, rows, rng, cue=2):
    S = C.Score(rows, cue)
    z, p, r = S.test(rng, n=1999)
    days, g = S.gain()
    print(f"{name:34s} {len(S.y):4d} {int(S.y.sum()):4d}  p {p:.3f}  " + " ".join(f"{100 * v:+6.1f}" for v in S.points(r)) + f"   gain {g:+.4f}")
    return S, r


def main():
    D, rng = C.load(sys.argv[1]), np.random.default_rng(7)
    print("points: silences beyond the forecast after 1+1+3, 5R, other up to 5, 6 or more, against the other kinds of the date\n")
    S, r = line("planned", C.decisions(D), rng)
    old, C.NEXT = C.NEXT, np.inf
    line("10 minute rule off", C.decisions(D), rng)
    line("10 minute rule off, backward", C.decisions(C.mirror(D)), rng)
    C.NEXT = old
    for q in (30, 120):
        line(f"silence of {q} s", C.decisions(D, quiet=q), rng)
    line("wait of 10 s", C.decisions(D, wait=10), rng)
    rows = C.decisions(D)
    for d in sorted({x[0][2:5] for x in rows}):
        line(f"without day {d}", [x for x in rows if x[0][2:5] != d], rng)
    bout = {t: v for t, v in D.items()}
    key = [(x[0], bout[x[0]][np.searchsorted(bout[x[0]][:, 0], x[1]), 4]) for x in rows]
    names = sorted(set(key))
    where = [np.array([i for i, k in enumerate(key) if k == n]) for n in names]
    raw, out = S.y - S.held(S.H, S.y), []
    for _ in range(4000):
        i = np.concatenate([where[j] for j in rng.integers(0, len(where), len(where))])
        B = C.Score([rows[j] for j in i])
        out.append(B.points(B.center(raw[i])))
    print(f"\n95% ranges, {len(names)} bouts drawn again, forecasts kept:")
    for c, q in enumerate(C.KINDS):
        a, b = np.nanpercentile([o[c] for o in out], [2.5, 97.5])
        print(f"   {q:22s} {100 * S.points(r)[c]:+.1f} points ({100 * a:+.1f} to {100 * b:+.1f})")
    print("\nevery silence: tag, start of the wearer's coda, heard, own")
    for x in rows:
        if x[4]:
            print(f"   {x[0]} {x[1]:9.1f}  {C.KINDS[x[2]]:22s} {C.KINDS[x[3]]}")


if __name__ == "__main__":
    main()
