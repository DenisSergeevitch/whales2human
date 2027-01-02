"""Summarize the registered screens and a post hoc, calibration-free span bound."""

import argparse
from math import hypot
from pathlib import Path
from statistics import median

from score import ASSIGNED, FS, HERE, SPEED, UNITS, WINDOWS, alternatives, compare, passes, read


def tally(data, units, windows):
    v = [(x, z) for (n, r, z), rows in compare(data, windows)[0].items()
         if (n, r) in units for x in rows]
    print(len(v), "windows", *windows)
    for k in ("early", "late"):
        fronts = [getattr(x, k) for x, z in v if getattr(x, k)]
        sizes = [f.side for f in fronts if f.side is not None]
        print(k, "available", len(fronts), "passed", sum(map(passes, fronts)),
              "inferred side in m, min/median/max",
              " ".join(f"{g(sizes):.4f}" for g in (min, median, max)) if sizes else "-")
    print("both passed", sum(x.accepted for x, z in v),
          "depth within 0.75 m", sum(x.accepted and abs(x.depth - z) <= 0.75 for x, z in v))


def span(link, w, rank):
    t = link.peaks[w]
    if min(map(len, t)) <= rank:
        return None
    a = [sorted(cell)[rank] for cell in t]
    return max(a) - min(a)


def check(data, units):
    for windows in (WINDOWS[:2], WINDOWS[2:3], WINDOWS[3:]):
        tally(data, units, windows)
    print("Primary windows by variant: available, within 0.75 m")
    for m, opts in alternatives():
        v = [(x, z) for (n, r, z), rows in compare(data, **opts)[0].items()
             if (n, r) in units for x in rows]
        print(m, sum(x.accepted for x, z in v),
              sum(x.accepted and abs(x.depth - z) <= 0.75 for x, z in v))
    integer, wins = compare(data, offset=69 / FS)
    v = [(x, z) for (n, r, z), rows in integer.items()
         if (n, r) in units for x in rows]
    print("Post hoc integer converter delay: available, within 0.75 m, unit successes",
          sum(x.accepted for x, z in v),
          sum(x.accepted and abs(x.depth - z) <= 0.75 for x, z in v), len(units & wins))
    print("Post hoc primary-window span check in samples, nominal and generous sizes")
    all_spans = [[], []]
    print("link window span_D span_S e_D_min e_S_min (generous)")
    for (n, r, z), link in data.items():
        if (n, r) not in units:
            continue
        nominal = link.side * FS / SPEED
        large = 1.2 * link.side * FS / 1420
        for w in WINDOWS[:2]:
            spans = [span(link, w, rank) for rank in range(2)]
            errors = []
            for rank, s in enumerate(spans):
                errors.append(None if s is None else max(0, (s - large) / 2))
                if s is not None:
                    all_spans[rank].append((s, nominal, large))
            print(n + r + "/" + str(z), w,
                  " ".join("-" if v is None else f"{v:.3f}" for v in spans + errors))
    for label, values in zip(("D", "S"), all_spans):
        print(label, len(values), "available, span too large",
              sum(s > n for s, n, g in values), "nominal,",
              sum(s > g for s, n, g in values), "generous")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=HERE)
    args = parser.parse_args()
    data = read(args.tables)
    chosen = set(ASSIGNED.items())
    for name, units in (("Assigned", chosen), ("Other", set(UNITS) - chosen)):
        print(name)
        check(data, units)
    print("Assigned range and nearest alternative from file positions")
    for (n, r, z), v in data.items():
        if (n, r) in chosen:
            other = min(hypot(u.dx, u.dy) for (nn, rr, zz), u in data.items()
                        if nn == n and rr != r and z == zz)
            print(f"{n}{r} {z} {hypot(v.dx, v.dy):.3f} {other:.3f}")


if __name__ == "__main__":
    main()
