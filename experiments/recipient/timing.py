"""Place marked fifth clicks around a descent and its return on the same tag."""
from bisect import bisect_left
from collections import defaultdict
from itertools import product
from statistics import mean

import numpy as np

from forecast import SEC as S, opportunities


def strata(depth, step, center, direction, width):
    """One-second bins, nearest the crossing first, including at 12.5 Hz."""
    groups = defaultdict(list)
    for j in range(60):
        start = center + (j if direction > 0 else -j-1) * S
        a, b = (start+step-1)//step, (start+S+step-1)//step
        value = np.median(depth[a:b])
        if 30 <= value < 90:
            groups[int((value-30)//width)].append(start)
    return groups


def match(depth, step, down, up, width=10, far=False):
    left = strata(depth, step, down, 1, width)
    right = strata(depth, step, up, -1, width)
    pairs = []
    for band in left.keys() & right.keys():
        n = min(len(left[band]), len(right[band]))
        pick = slice(-n, None) if far else slice(n)
        pairs.extend(zip(left[band][pick], right[band][pick], strict=True))
    return pairs


def jobs_for(row, down, up, aligned, limit):
    """Emit each 70 s clip only if the central minute and both 5 s handles fit."""
    masks = defaultdict(list)
    for x, y in aligned:
        masks["down_post"].append((x-down)//S)
        masks["up_pre"].append((y-up)//S+60)
    for side, center in (("down", down), ("up", up)):
        if center is None:
            continue
        for phase, offset in (("pre", 65), ("post", 5)):
            lo = center - offset*S
            if lo < 0 or lo + 70*S > limit:
                # A missing handle must not change the ±60 s timing comparison.
                continue
            name = side + "_" + phase
            yield dict(event=f"{row['tag']}_{row['t']}", window=name, tag=row["tag"],
                       start_s=f"{lo/S:.2f}", end_s=f"{lo/S+70:.2f}",
                       kept_seconds=" ".join(map(str, sorted(masks[name]))))


def present(times, a, b):
    return int(bisect_left(times, a) < bisect_left(times, b))


def project(rows, calls, trace):
    depth, pitch, step = trace
    missing = np.r_[0, np.cumsum(~(np.isfinite(depth) & np.isfinite(pitch)))]
    deep = np.flatnonzero(depth >= 30)
    starts = sorted(c.times[0] for c in calls)
    five = [c for c in calls if len(c.times) >= 5]
    marks = sorted(c.times[4] for c in five)
    wearer = sorted(c.times[4] for c in five if c.role == 1)
    other = sorted(c.times[4] for c in five if c.role > 1)
    quick = [c for c in five if c.times[4]-c.times[0] < S//2]
    fast = sorted(c.times[4] for c in quick)
    incoming = [c for c in quick if c.role > 1]
    fast_other = sorted(c.times[4] for c in incoming)
    usable, _ = opportunities(calls, trace, False)
    guarded = sorted(e.call.times[4] for e in usable)

    def covered(center, seconds):
        a, b = (center-seconds*S)//step, (center+seconds*S)//step
        return 0 <= a <= b < len(depth) and missing[a] == missing[b+1]

    def minutes(center, times=marks, seconds=60):
        if covered(center, seconds):
            return present(times, center-seconds*S, center), present(times, center, center+seconds*S)

    def preceding(pool, center):
        return " ".join(str(c.row) for c in pool if center-60*S <= c.times[4] < center)

    def matched(pairs, times):
        if pairs:
            # The summary reports the second column minus the first (down minus up).
            return tuple(int(any(present(times, p[i], p[i]+S) for p in pairs)) for i in (1, 0))

    def prefixes(center):
        return sum(center-60*S <= c.times[0] and c.times[4] < center+60*S for c in five)

    results, jobs, intervals = [], [], []
    for r in rows:
        if not r["target"]:
            continue
        t, down = r["sample"]*step, round(r["tau"]*S)
        before = [c for c in five if down-60*S <= c.times[4] < down]
        pair = minutes(down)
        bracket = starts[0] <= down-60*S and starts[-1] >= down+60*S
        nearby = (covered(down, 300) and present(starts, down-300*S, down-60*S)
                  and present(starts, down+60*S, down+300*S))
        tests = dict(starts=minutes(down, starts), bracket=pair if bracket else None,
                     nearby=pair if nearby else None, minus5=minutes(down+5*S), plus5=minutes(down-5*S))
        tests.update(half=minutes(down, seconds=30), wide=minutes(down, seconds=120),
                     wearer=minutes(down, wearer), after30=pair if t >= 1800*S else None)
        for name, times in (("any", marks), ("fast", fast), ("other", other),
                            ("fast_other", fast_other), ("eligible", guarded)):
            tests[name + "_10m"] = minutes(t, times)
            tests[name + "_30m"] = minutes(down, times)
        up, aligned = None, []
        end = r["return_sample"]
        if end is not None:
            j = int(deep[np.searchsorted(deep, end)-1])
            if ((end-j)*step <= 60*S and j*step-down >= 120*S and pair is not None
                    and covered(j*step, 60)
                    and (depth[j-10*S//step:j+1] > 20).all()):
                up = j*step
                tests.update(paired_down=pair, paired_up=minutes(up))
                for width, far, name in [(10, False, "depth"), (5, False, "five"),
                                         (2, False, "two"), (10, True, "far")]:
                    pairs = match(depth, step, down, up, width, far)
                    tests[name] = matched(pairs, marks)
                    if name == "depth":
                        if not pairs:
                            raise ValueError("No matched seconds on a paired dive")
                        aligned = pairs
                        tests["depth_wearer"] = matched(pairs, wearer)
                        tests["depth_other"] = matched(pairs, other)
                tests["equal_budget"] = prefixes(up), prefixes(down)
                intervals.extend([down, up])
        results.append(dict(tag=r["tag"], sample=r["sample"], t=r["t"], tau=r["tau"],
                            up=up/S if up is not None else None, seconds=len(aligned),
                            before_rows=" ".join(str(c.row) for c in before),
                            fast_other_before10=preceding(incoming, t),
                            fast_other_before30=preceding(incoming, down),
                            eligible_before10=preceding((e.call for e in usable), t),
                            other_before_exit=int(any(c.role > 1 and c.times[4] < t for c in before)),
                            tests=tests))
        if pair is not None:
            jobs.extend(jobs_for(r, down, up, aligned, len(depth)*step))
    if any(y-x < 120*S for x, y in zip(intervals, intervals[1:])):
        raise ValueError("Overlapping equal-budget intervals")
    return results, jobs


def paired(rows, name):
    dates = defaultdict(list)
    for row in rows:
        pair = row["tests"].get(name)
        if pair is not None:
            dates[row["tag"]].append(pair)
    pairs = [p for group in dates.values() for p in group]
    if not pairs:
        return dict(n=0)
    a, b = zip(*pairs)
    if name == "equal_budget":
        return dict(n=len(a), up=sum(a), down=sum(b), occupied_up=sum(x>0 for x in a),
                    occupied_down=sum(x>0 for x in b))
    delta = [mean(y-x for x, y in group) for group in dates.values()]
    drops = [mean(delta[:i]+delta[i+1:]) for i in range(len(delta))] if len(delta)>1 else []
    nonzero = [x for x in delta if x]
    flips = sum(sum(x*s for x, s in zip(nonzero, v)) >= sum(nonzero)-1e-12
                for v in product([-1, 1], repeat=len(nonzero)))
    return dict(n=len(a), first=sum(a), second=sum(b), both=sum(x*y for x, y in pairs),
                days=len(dates), plus=sum(x>0 for x in delta), minus=sum(x<0 for x in delta),
                ties=delta.count(0), mean=mean(delta), signs=[flips, 2**len(nonzero)],
                drop_day=[min(drops), max(drops)] if drops else [])
