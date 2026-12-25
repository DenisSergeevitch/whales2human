"""Do #919 rivals survive a common slope through four actual peaks?"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path
import sys

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first_mark_history import inputs, references, issue, alternatives, peak

NATURAL = (0, 1, 2)
SLOPE = Fraction(6, 1000)


def residual(x, curves):
    """Minimum uniform error with one slope, intercepts fixed by first peaks.

    At error r each (t,y) gives slope interval [(y-r)/t, (y+r)/t].
    All intervals intersect iff every pair intersects, including the cap.
    """
    obs = [(t, y) for curve in curves for t, y in zip(x, curve)]
    cap = max(abs(y)-SLOPE*t for t, y in obs)
    pair = max(Fraction(abs(y*u-z*t), t+u) for (t, y), (u, z) in combinations(obs, 2))
    return max(cap, pair)


def tracks(audio, a, center, floor):
    """Keep only #919 survivors. Independently check each winner at its own center."""
    # Include all eight amplitude controls, even for candidates at either edge.
    pad = 600 + 1200 + 30
    if center-pad <= floor or center+pad+(a.times[3]-a.start) >= len(audio):
        return None
    tried, starts = alternatives(audio, center, center-a.start, a.times, floor)
    result = {}
    for first in starts:
        curve = []
        for t in a.times[:4]:
            predicted = first+t-a.start
            winner = peak(audio, predicted, 30, floor)
            if winner is None:
                return None
            local = peak(audio, winner[0], 30, floor)
            if local is None:
                return None
            if local[0] != winner[0]:
                break
            curve.append(winner[0]-predicted)
        if len(curve) == 4:
            assert curve[0] == 0
            result[first] = tuple(curve[1:])
    return tried, len(starts), result


def inspect(x, tracks, truth, order=NATURAL):
    offsets = {k: tuple(y[j] for j in order) for k, y in tracks.items()}
    fit = {k: residual(x, [y]) for k, y in offsets.items()}
    single = [k for k, err in fit.items() if err <= 6]
    flag = Counter(eligible=1, peaks=len(tracks), fits=len(single))
    if truth is not None:
        flag["correct available"] = any(abs(k-truth) <= 60 for k in single)
        if len(single) == 1:
            flag["hit" if abs(single[0]-truth) <= 60 else "wrong"] = 1
    flag["none" if not single else "one" if len(single) == 1 else "multiple"] = 1
    witnesses = []
    for left, right in combinations(sorted(offsets), 2):
        u, v = offsets[left], offsets[right]
        gap = right-left
        sep = (gap, *(gap+b-a for a, b in zip(u, v)))
        if min(sep) <= 120:
            continue
        r = residual(x, [u, v])
        if r <= 6:
            flag["parallel"] = 1
        if truth is None or (abs(left-truth) <= 60) == (abs(right-truth) <= 60):
            continue
        witnesses.append((r, left-truth, right-truth, sep))
        for tol in (3, 6, 12, 30):
            if r <= tol:
                flag[f"conflict{tol}"] = 1
        if max(fit[left], fit[right]) <= 6:
            flag["independent"] = 1
        if max(map(abs, u+v)) <= 6:
            flag["fixed"] = 1
    return flag, min(witnesses, default=None)


def selftest():
    x = (1000, 2000, 3000)
    assert residual(x, [(6, 12, 18)]) == 0
    assert residual(x, [(6, 12, 24)]) == 6
    assert residual(x, [(6, 12, 25)]) == 7
    assert residual(x, [(0, 0, 12), (0, 0, 0)]) == 6
    for gap in (120, 121):
        out, _ = inspect(x, {60: (0, 0, 0), 60+gap: (0, 0, 0)}, 0)
        assert out["conflict6"] == (gap > 120)
    out, _ = inspect(x, {0: (0, 0, 0), 121: (0, -1, 0)}, 0)
    assert not out["parallel"]
    out, _ = inspect(x, {0: (-6, -12, -18), 130: (6, 12, 18)}, 0)
    assert out["independent"] and not out["parallel"]


def main(root):
    selftest()
    files, queries, calls = inputs(root)
    for (src, dst), links in references(calls).items():
        left = {a.row: a for a in calls if a.file == src}
        truth = {a.row: b.start for a, b in links[3:]}
        totals = Counter()
        groups = {"reference": totals, "unverified": Counter(), "no rail": Counter()}
        controls = {s: Counter() for s in (-3000, -1500, 1500, 3000)}
        orders = {p: Counter() for p in permutations(NATURAL) if p != NATURAL}
        with sf.SoundFile(files[dst]) as audio:
            floor, searches = issue(audio, queries[src], links[:3])
            for row, center, _, main_peak in searches:
                a, b = left[row], truth.get(row)
                group = "reference" if b is not None else "unverified"
                x = tuple(t-a.start for t in a.times[1:4])
                result = tracks(audio, a, center, floor)
                if result is None or main_peak is None:
                    groups[group]["missing"] += 1
                    continue
                tried, n, kept = result
                origin = b if b is not None else main_peak[0]
                flags, witness = inspect(x, kept, b)
                flags["tried"] = tried
                flags["before centering"] = n
                if b is not None:
                    flags["largest hit"] = abs(main_peak[0]-b) <= 60
                groups[group].update(flags)
                print(src, row, group, "before/centered/fitted", n, len(kept), flags["fits"],
                      "rail", main_peak[2], "largest offset", main_peak[0]-origin,
                      "fitted offsets", [k-origin for k, y in kept.items() if residual(x, [y]) <= 6],
                      "best conflicting fit", witness)
                if b is None:
                    continue
                if not main_peak[2]:
                    groups["no rail"].update(flags)
                for p in orders:
                    orders[p].update(inspect(x, kept, b, p)[0])
                for shift in controls:
                    trial = tracks(audio, a, center+shift, floor)
                    if trial is None:
                        controls[shift]["missing"] += 1
                    else:
                        controls[shift].update(inspect(x, trial[2], None)[0])
        for label, counts in groups.items():
            print(src, label, dict(counts))
        print(src, "drop one conflict range", max(0, totals["conflict6"]-1),
              min(totals["conflict6"], totals["eligible"]-1))
        for shift, c in controls.items():
            print(src, "shift samples", shift, "parallel / complete", c["parallel"], c["eligible"])
        for order, c in orders.items():
            print(src, "order", order, "conflicts / parallel", c["conflict6"], c["parallel"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
