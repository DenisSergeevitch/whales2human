"""Stress W01 by moving any one interior click on each represented date."""
import argparse
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closing import opening, source_rows


def score(calls):
    eligible = [(i, g, opening(g)) for i, g in calls]
    eligible = [row for row in eligible if row[-1] is not None]
    issued, matched = {}, {}
    for n, g, pace in eligible:
        k = next((j+1 for j in range(7, len(g)) if g[j] >= .1), None)
        if k is None:
            continue
        hit = len(g)-k <= 2
        issued[n] = k, hit
        peers = []
        for m, other, speed in eligible:
            if len(other) < k or max(other[7:k]) >= .1:
                continue
            dt = abs(sum(g[:k])-sum(other[:k]))
            dp = abs(pace-speed)
            if dt <= .1 and dp <= .01:
                peers.append((dt+4*dp, m, len(other)-k <= 2))
        if peers:
            chosen = sorted(peers)[:3]  # one-based CSV line breaks ties
            matched[n] = (hit, Fraction(sum(p[2] for p in chosen), len(chosen)),
                          tuple(p[1] for p in chosen))
    return len(eligible), issued, matched


def contrast(matches):
    return mean(hit-ref for hit, ref, _ in matches.values()) if matches else Fraction(0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    dates = defaultdict(list)
    for i, (day, _, g) in enumerate(source_rows("pacific", args.csv), 2):
        if len(g) >= 8:
            dates[day].append((i, g))
    facts = {date: score(group) for date, group in dates.items()}
    values = [r for _, issued, _ in facts.values() for r in issued.values()]
    matched = [r for _, _, comp in facts.values() for r in comp.values()]
    observed = (sum(x for x, _, _ in facts.values()), sum(v for _, v in values),
                len(values), sum(v for v, _, _ in matched), len(matched),
                sum(ref for _, ref, _ in matched))
    print("starts", sum(map(len, dates.values())), "eligible, hits, issued, matched hits/n, expected", observed)
    if observed != (354, 268, 285, 123, 129, Fraction(631, 6)):
        raise ValueError("W01 baseline mismatch")
    nominal, worst, lost = {}, {}, []
    tried = invalid = edited = propagated = changed = 0
    max_spill = (0,)
    for date in sorted(dates):
        src = dates[date]
        _, original, base = facts[date]
        if args.details and any(not hit for _, hit in original.values()):
            print(date, "missed line -> trigger click",
                  {i: k+1 for i, (k, hit) in original.items() if not hit})
        if not base:
            continue
        nominal[date] = best = contrast(base)
        witness = None
        for idx, (line, gaps) in enumerate(src):
            for j in range(1, len(gaps)):
                for ms in (-1, 1):
                    g = gaps.copy()
                    g[j-1] += ms*.001
                    g[j] -= ms*.001
                    if min(g[j-1:j+1]) <= 0:
                        invalid += 1
                        continue
                    tried += 1
                    if opening(g) is None and opening(gaps) is None:
                        continue
                    _, issued, after = score(src[:idx]+[(line, g)]+src[idx+1:])
                    edited += issued != original
                    gain = contrast(after)
                    changed += gain != nominal[date]
                    spill = [k for k in sorted((after.keys() | base.keys())-{line})
                             if base.get(k, ())[:2] != after.get(k, ())[:2]]
                    propagated += bool(spill)
                    if len(spill) > max_spill[0]:
                        max_spill = (len(spill), date, line, j+1, ms, spill)
                    if not after and date not in lost:
                        lost.append(date)
                    if gain < best:
                        best = gain
                        witness = (line, j+1, ms, len(after), spill)
        worst[date] = best
        if args.details:
            print(date, len(base), nominal[date], best, "line, click, ms, matched n, affected others", witness)
    assert len(worst) == 28
    loss, key = max((nominal[k]-v, k) for k, v in worst.items())
    leave = [mean(v for k, v in worst.items() if k != omit) for omit in worst]
    print("moves, invalid, issued changed, date contrast changed, spill", tried, invalid, edited, changed, propagated)
    print("largest spill", max_spill, "lost", lost)
    print("nominal, single worst, date-wise worst", key, float(mean(nominal.values())),
          float(mean(nominal.values())-loss/len(worst)), float(mean(worst.values())))
    print("leave-one-out", float(min(leave)), float(max(leave)))


if __name__ == "__main__":
    main()
