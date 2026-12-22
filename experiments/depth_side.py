"""Does a shift toward the only marked side improve the projected rank?"""
import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_ascent import gulf  # checks S174G document and image digests


@dataclass(frozen=True)
class Trial:
    minute: int
    tag: str
    side: int
    own: bool
    exposure: bool
    underway: bool
    actual: int
    guesses: tuple


def rank(depths, shift=0):
    """The middle element is B. Ties count as middle."""
    x, b, z = depths
    return int(b+shift > max(x, z)) - int(b+shift < min(x, z))


def extract(tags, offset=0):
    series = {u.tag: {int(t): (float(z), bool(m), bool(e))
                      for t, z, m, e in zip(u.source, u.depth, u.buzz, u.exposure)}
              for u in tags}
    start = max(min(s) for s in series.values())
    stop = min(max(s) for s in series.values())
    counts, trials = Counter(edges=8), []
    for t in range(start+5, stop-2):
        if not all(isfinite(s[i][0]) for s in series.values() for i in range(t-5, t+1)):
            counts["history"] += 1
            continue
        keys = sorted(series, key=lambda k: series[k][t][0])
        a, b, c = keys

        def depths(i):
            return [series[k][i][0] for k in keys]

        def marked(k):
            return any(series[k][i-offset][1] for i in range(t-4, t-1))

        now = depths(t)
        if now[0] < 50 or min(now[1]-now[0], now[2]-now[1]) < 20:
            counts["geometry"] += 1
            continue
        if marked(a) == marked(c):
            counts["both" if marked(a) else "neither"] += 1
            continue
        side = 1 if marked(c) else -1
        past = depths(t-2)
        proj = [x+1.5*(x-y) for x, y in zip(now, past)]
        guesses = tuple(rank(proj, d) for d in (0, 10*side, 10, -10*side))
        future = depths(t+3)
        if not all(map(isfinite, future)):
            counts["endpoint"] += 1
            continue
        counts["scored"] += 1
        trials.append(Trial(t, b, side, marked(b), series[b][t][2],
                            side*(now[1]-past[1]) > 0, rank(future), guesses))
    assert sum(counts.values()) == stop-start+1
    print("mark offset", offset, "span", start, stop, dict(counts))
    return trials, range(start, stop+1, 30)


def score(label, rows):
    rates = []
    cells = []
    for side in [-1, 1]:
        part = [r for r in rows if r.side == side]
        hits = [sum(r.guesses[i] == r.actual for r in part) for i in range(4)]
        cells.append((len(part), hits))
        if part:
            rates.append([h/len(part) for h in hits])
    result = [mean(y) for y in zip(*rates)] if len(rates) == 2 else []
    print(label, "upper/lower (n,hits)", *cells, "balanced", [round(v, 6) for v in result],
          "gain", round(result[1]-result[0], 6) if result else "undefined",
          "switches", sum(r.guesses[0] != r.guesses[1] for r in rows))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    tags = gulf(args.pdf)
    rows, blocks = extract(tags)
    print("order: motion, cue, down, reversed. -1 shallower, +1 deeper, 0 between")
    score("all", rows)
    print("observed ranks", dict(Counter(r.actual for r in rows)))
    for key in ("tag", "own", "exposure", "underway"):
        for v in sorted({getattr(r, key) for r in rows}):
            score(f"{key}={v}", [r for r in rows if getattr(r, key) == v])
    for t in blocks:
        score(f"omit {t}-{t+29}", [r for r in rows if not t <= r.minute < t+30])
    spaced = []
    for r in rows:
        if not spaced or r.minute >= spaced[-1].minute+9:
            spaced.append(r)
    score("spaced", spaced)
    for offset in [-1, 1]:
        score("offset", extract(tags, offset)[0])
    if args.details:
        for r in rows:
            print(r)


if __name__ == "__main__":
    main()
