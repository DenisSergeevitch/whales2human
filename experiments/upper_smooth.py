"""Range of signed depth changes on a shallower third tag."""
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
    t: int
    tag: str
    sources: int
    total: int
    own: bool
    exposure: bool
    narrowing: bool
    forecast: float
    outcome: float

    def error(self, adjust):
        return abs(self.forecast*(0.8 if adjust else 1)-self.outcome)


def span(steps):
    return max(steps)-min(steps)


def extract(tags, offset=0):
    series = {u.tag: {int(t): (float(z), int(m), bool(e))
                      for t, z, m, e in zip(u.source, u.depth, u.buzz, u.exposure)}
              for u in tags}
    start = max(min(s) for s in series.values())
    stop = min(max(s) for s in series.values())
    counts, rows = Counter(edges=8), []
    for t in range(start+5, stop-2):
        if not all(isfinite(s[i][0]) for s in series.values() for i in range(t-5, t+1)):
            counts["history"] += 1
            continue
        b, a, c = sorted(series, key=lambda k: series[k][t][0])
        track = series[b]
        if track[t][0] < 100 or series[a][t][0]-track[t][0] < 20:
            counts["geometry"] += 1
            continue

        def marks(k):
            return sum(series[k][i-offset][1] for i in range(t-4, t-1))

        def steps(i, j):
            return [track[u][0]-track[u-1][0] for u in range(i, j+1)]

        hits = (marks(a), marks(c))
        n = sum(v > 0 for v in hits)
        past = steps(t-3, t)
        shrinking = span(past[1:]) < span(past[:-1])
        future = steps(t+1, t+3)
        if not all(map(isfinite, future)):
            counts["censor"] += 1
            continue
        rows.append(Trial(t, b, n, sum(hits), bool(marks(b)), track[t][2],
                          shrinking, span(past), span(future)))
        counts[str(n)+" marked"] += 1
    assert sum(counts.values()) == stop-start+1
    print("offset", offset, "span", start, stop, dict(counts))
    return rows, range(start, stop+1, 30)


def compare(label, rows):
    if not rows:
        print(label, "no trials")
        return
    base = mean(r.error(False) for r in rows)
    cue = mean(r.error(r.sources == 2) for r in rows)
    generic = mean(r.error(True) for r in rows)
    balance = Counter("win" if r.error(True) < r.error(False)
                      else "loss" if r.error(True) > r.error(False) else "tie" for r in rows)
    print(label, len(rows), "MAE base/cue/all", *(round(v, 5) for v in (base, cue, generic)),
          "gain%", round(100*(base-cue)/base, 4) if base else "undefined",
          "any shrink", dict(balance))
    return base-generic


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    tags = gulf(args.pdf)
    rows, blocks = extract(tags)
    both = [r for r in rows if r.sources == 2]
    compare("full", rows)
    compare("both", both)
    for n in (0, 1):
        compare(f"sources={n}", [r for r in rows if r.sources == n])
    for key in ("tag", "own", "exposure", "narrowing"):
        for v in sorted({getattr(r, key) for r in rows}):
            compare(f"{key}={v}", [r for r in both if getattr(r, key) == v])
    for t in blocks:
        compare(f"omit {t}-{t+29}", [r for r in both if not t <= r.t < t+30])
    spaced = []
    for r in both:
        if not spaced or r.t >= spaced[-1].t+9:
            spaced.append(r)
    compare("spaced", spaced)
    savings = []
    for total in sorted({r.total for r in both} & {r.total for r in rows if r.sources == 1}):
        savings.append([compare(f"{total} bins on {k} track(s)",
                        [r for r in rows if r.total == total and r.sources == k])
                        for k in [1, 2]])
    print("equal-total savings one/two", [round(mean(v), 6) for v in zip(*savings)])
    for shift in [-1, 1]:
        compare("shifted", [r for r in extract(tags, shift)[0] if r.sources == 2])
    if args.details:
        for r in rows:
            print(r, "errors", round(r.error(False), 3),
                  round(r.error(r.sources == 2), 3), round(r.error(True), 3))


if __name__ == "__main__":
    main()
