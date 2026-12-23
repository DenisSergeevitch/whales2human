"""Sensitivity to clock-rate flexibility and to the omission rule in #489."""
import argparse
import csv
import runpy
from fractions import Fraction
from itertools import combinations
from pathlib import Path

base = runpy.run_path(str(Path(__file__).with_name("receiver_bound.py")))
S, MS = base["SECOND"], base["MS"]
UNIT = 4_000_000  # slope units of 0.25 ppm
GRID = (0, 1, 2, 20, 80, 120, 160, 200)


def extremes(pairs, width):
    # For any interval dt, its mean clock rate must be in [(d-W)/dt,(d+W)/dt].
    # Compare as integers. W is twice the allowed peak residual, in time ticks.
    low = high = pairs[0]
    for p in pairs[1:]:
        t, d = p[:2]
        if (d-width)*low[0] > (low[1]-width)*t:
            low = p
        if (d+width)*high[0] < (high[1]+width)*t:
            high = p
    return low, high


def optimum(pairs, delta, capped):
    cap = 200 if capped else 200+delta
    p = max(pairs, key=lambda r: abs(r[1])*UNIT-cap*r[0])
    width = max(0, abs(p[1])-(cap*p[0])//UNIT)
    support = p[2:]
    # Raise W to the constraint imposed by the current two extreme pairs.
    # Each step is necessary. At termination a common central rate exists.
    while True:
        low, high = extremes(pairs, width)
        t, d = low[:2]
        u, e = high[:2]
        numerator = (d*u-e*t)*UNIT-2*delta*t*u
        needed = -(-numerator//((t+u)*UNIT))
        if needed <= width:
            return width, support
        width, support = needed, low[2:]+high[2:]


def threshold(pairs):
    low, high = extremes(pairs, 6*MS)
    a = Fraction((low[1]-6*MS)*10**6, low[0])
    b = Fraction((high[1]+6*MS)*10**6, high[0])
    delta = max(Fraction(0), (a-b)/2) if a <= 50 and b >= -50 else float("inf")
    return (delta, float(a), float(b), low[2:], high[2:]), low[2:]+high[2:]


def omit_scores(pairs, labels, solve):
    # Omitting a link outside a binding constraint cannot improve the optimum.
    full, support = solve(pairs)
    scores = {k: full for k in labels}
    for k in set(support):
        scores[k] = solve([p for p in pairs if k not in p[2:]])[0]
    return full, scores


def metres(width, half=False):
    return max(0, width-(1 if half else 2)*MS)*750/S


def audit(links, tags, roles, chosen):
    lookup = {x.label: x for x in links}
    x = lookup[chosen]
    nearest = [min(abs(m-n) for m in c.marks for other in tag if c != other
                   for n in other.marks)/S for c, tag in zip(x, tags)]
    print("primary deletion, roles, max gap mismatch (ms), nearest other marks (s)",
          chosen, [roles[c.row] for c in x], max(abs(a-b) for a, b in zip(x.a.gaps, x.b.gaps))/MS,
          nearest)
    witness = base["envelope"](links)[1].split(" vs ")
    p, q = [lookup[k] for k in witness]
    print("full witness, elapsed (s), lag difference (ms)", witness,
          (q.t-p.t)/S, abs(q.d-p.d)/MS)
    if base["overlaps"](p, q):
        print("closest marks on overlapping codas (ms)",
              [min(abs(i-j) for i in a.marks for j in b.marks)/MS for a, b in zip(p, q)])


def constructed(links):
    elapsed = [x.t-links[0].t for x in links]
    for name, paths in (
        ("fixed", [20]*len(links)),
        ("linear", [20+Fraction(10*t, elapsed[-1]) for t in elapsed]),
        ("switch", [20*(-1)**i for i in range(len(links))]),
    ):
        fake = []
        for x, path in zip(links, paths):
            lag = Fraction(S*path, 1500)
            fake.append(base["Link"](x.a, x.b._replace(marks=(x.t+lag,))))
        print("constructed", name, float(base["score"](fake)))


def run(links, chosen, details):
    labels = [x.label for x in links]
    pairs = [(y.t-x.t, y.d-x.d, x.label, y.label) for x, y in combinations(links, 2)]
    if any(p[0] <= 0 for p in pairs):
        raise ValueError("Expected strictly increasing A times")
    full, scores = omit_scores(pairs, labels, threshold)
    best = min(labels, key=lambda k: scores[k][0])
    by_id = {x.label: x for x in links}
    print("best threshold deletion", best)
    for k, score in {"full": full, chosen: scores[chosen], best: scores[best]}.items():
        print("threshold, omission, delta ppm, required low/high, witnesses",
              k, float(score[0]), *score[1:])
        for i, j in score[3:]:
            x, y = by_id[i], by_id[j]
            print("contrast, elapsed (s), lag change (ms)", i, j, (y.t-x.t)/S, (y.d-x.d)/MS)
    print("cap, delta, full, fixed deletion, best deletion, count >3, first minimizer, ties")
    for delta in GRID:
        for capped in (True, False):
            raw, drops = omit_scores(pairs, labels, lambda p: optimum(p, delta, capped))
            w = min(drops.values())
            tied = [k for k in labels if drops[k] == w]
            print("total" if capped else "center", delta/4,
                  *(round(metres(z), 9) for z in (raw, drops[chosen], w)),
                  sum(z > 6*MS for z in drops.values()), tied[0], len(tied))
            if delta == 200 and capped:
                print("1 ms per contrast", metres(w, True))
                if len(labels) == 74:
                    for label in labels:
                        if drops[label] <= 6*MS:
                            print("119 at or below 3 m, omission, m, delta ppm",
                                  label, metres(drops[label]), float(scores[label][0]))
                assert abs(metres(raw)-base["score"](links)) < 1e-8
                assert drops[chosen] == w
            if details:
                for k in labels:
                    print("omit", k, metres(drops[k]))
    constructed(links)


def main(root, details):
    data = base["read"](root)
    with (root/"S01/sperm-whale-dialogues.csv").open(newline="") as f:
        roles = {i: row["Whale"] for i, row in enumerate(csv.DictReader(f), 2)}
    for day, n, chosen in [("090", 157, "2215/2503"), ("119", 74, "3464/3558")]:
        tags = [data[day+k] for k in "ab"]
        links, _ = base["match"](*tags)
        if len(links) != n:
            raise ValueError("Unexpected link set")
        print(day, n)
        audit(links, tags, roles, chosen)
        run(links, chosen, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
