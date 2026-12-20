"""T-402. Post-score challenges to the July gain and the T-246 timing check."""
import argparse
import csv
import io
import math
import runpy
import warnings
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path

import numpy as np
import rdata
from scipy.io import loadmat
from scipy.special import logit

timing = runpy.run_path(str(Path(__file__).with_name("timing.py")))
score = timing["score"]


def distance(p, q):
    # Haversine central angle, then chord at each initial depth.
    a, b, u = p
    c, d, v = q
    sine2 = math.sin((a-c)/2)**2 + math.cos(a)*math.cos(c)*math.sin((b-d)/2)**2
    return math.sqrt((u-v)**2 + 4*(6371000-u)*(6371000-v)*sine2)


def fixes(folder, checked):
    points, widths = {}, {}
    with (folder/"trains.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tag = r["ind"]
            if tag[5:8] not in timing["RUNS"] or r["label"] != "BUZZ":
                continue
            fields = (r["Lat_whale"], r["Lon_whale"], r["depth_first"])
            if any(x in ("NA", "") for x in fields):
                continue
            k = tag, Decimal(r["sfromtot"])
            points[k] = (math.radians(float(fields[0])), math.radians(float(fields[1])),
                         float(fields[2]))
            widths[k] = float(r["duration"])
    assert len(points) == len(checked)
    return points, widths


def data(folder, points):
    """No clock or forecast joins imported from the primary analysis."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(score["checked"](folder, "mtab.Rd"))["mtab"]
    events, clocks = {}, {}
    with zipfile.ZipFile(score["checked"](folder, "sheet.zip")) as z:
        with z.open("IsojunnoMiller_2018_btab.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f)):
                if r["ind"][-4:] in score["ORIGIN"]:
                    events[r[""]] = ((r["ind"], Decimal(r["sfromtot"])), float(r["duration"]))
    for tag in sorted({k[0] for k, _ in events.values()}):
        h = m[m.Tag_ID == tag].sort_values("sfromtot")
        t = h.sfromtot.to_numpy(float)
        clocks[tag] = round((h.Start_UTC.iloc[0]-t[0]) % 86400)
        starts = np.array([float(s) for (a, s), _ in events.values() if a == tag])
        count = np.histogram(starts, np.r_[t, t[-1]+60])[0]
        n = h.nBUZZ.to_numpy(float, na_value=np.nan)
        ok = np.isfinite(n)
        xy = h[["Lat", "Lon"]].to_numpy(float, na_value=np.nan)
        errors = []
        for (a, s), (lat, lon, _) in points.items():
            if a != tag:
                continue
            i = np.argmin(abs(t-float(s)))
            if abs(t[i]-float(s)) <= 30 and np.isfinite(xy[i]).all():
                p = (math.radians(h.Lat.iloc[i]), math.radians(h.Lon.iloc[i]), 0)
                errors.append(distance(p, (lat, lon, 0)))
        print(tag, "starts compatible/covered/all", int(np.minimum(count, n)[ok].sum()),
              count[ok].sum(), len(starts), "paired b-side fixes, max m",
              len(errors), round(max(errors)) if errors else "-")
    return events, clocks


def clock_range(use, starts, ends, events, tails, positions):
    """Minimum shift of A, separately for every B. Use ms integers at open bounds."""
    status, minima = Counter(), defaultdict(list)
    for a, b in product(use, repeat=2):
        if a[:9] == b[:9] or ends[b]-starts[b] <= 5000:
            continue
        t = ends[b]-1 - ((ends[b]-1-starts[b]) % 5000)
        # With shift s, A must be active at t-5 and over by t-2. Hence lo < s <= hi.
        lo = t-5000-ends[a]
        hi = min(t-2000-ends[a], t-5000-starts[a])
        if lo >= hi:
            continue
        close = lo < 60000 and hi >= -60000
        status["within_minute"] += close
        (ka, wa), (kb, wb) = events[a], events[b]
        if ka not in positions or kb not in positions or a not in tails:
            status["unknown"] += close
            minima["unknown"].append(max(0, lo, -hi)/1000)
            continue
        d = distance(positions[ka], positions[kb])
        # Include the 2 s uncertainty as well as a shift. Give B the entire mark.
        travel = (d - 2000 - 10*(wa+wb+4))/1600 - 2
        upper = min(hi, ends[b]-ends[a]+1000*(tails[a]-travel))
        if lo < upper:
            minima["compatible"].append(max(0, lo, -upper)/1000)
            status["compatible"] += close and upper >= -60000
    print("offsets", dict(status), "infima s",
          {k: round(min(v), 4) for k, v in minima.items()})


def possible(events, folder, positions, clocks, widths):
    # A ends in (t-5, t-2], B in (t,t+5]. Give every combination the full
    # 10 s between ends regardless of offset or age grid, plus uncertainty.
    with zipfile.ZipFile(score["checked"](folder, "clicks.zip")) as z:
        tails = {}
        for tag in clocks:
            if tag[5:8] not in timing["RUNS"]:
                continue
            f = io.BytesIO(z.read(f"C_table_{tag}.mat"))
            t = loadmat(f, variable_names=["sfromtot"])["sfromtot"].flatten().tolist()
            for key, ((k, start), width) in events.items():
                if tag == k:
                    stop = float(start)+width
                    i = bisect_left(t, stop)-1
                    if i >= 0 and t[i] >= float(start):
                        tails[key] = stop-t[i]

    for date in timing["RUNS"]:
        use = [k for k in events if k[5:8] == date]
        print(date, "missing onset link", [k for k in use if events[k][0] not in positions])
        counts, margins, gaps = Counter(), [], []
        for a, b in product(use, repeat=2):
            (ka, wa), (kb, wb) = events[a], events[b]
            if ka[0] == kb[0] or wb <= 5+1e-7:
                continue
            counts["ordered"] += 1
            if ka not in positions or kb not in positions:
                counts["no_fix"] += 1
                continue
            d = distance(positions[ka], positions[kb])
            gaps.append(d)
            slack = d - 2000 - 10*(wa+wb+4) - 1600*12
            counts["end_possible"] += int(slack <= 0)
            counts["onset_possible"] += int(slack <= 1600*wa)
            if a not in tails:
                counts["no_click"] += 1
                continue
            margins.append((slack-1600*tails[a], a, b))
            counts["click_possible"] += int(margins[-1][0] <= 0)
        print(date, "all clocks", dict(counts), "min m %.1f" % min(gaps),
              "min last-click shortfall %.1f %s %s" % min(margins))
        # Reconstruct positive decisions forward from each A end.
        start = {k: round(float(events[k][0][1])*1000)+1000*clocks[k[:9]] for k in use}
        end = {k: start[k]+round(1000*events[k][1]) for k in use}
        clock_range(use, start, end, events, tails, positions)
        low, high = (s*1000 for s in score["WINDOW"][date])
        n = 0
        different = []
        for a, b in product(use, repeat=2):
            if a[:9] == b[:9] or start[b] < low:
                continue
            t = start[b]+5000*max(1, math.ceil((end[a]+2000-start[b])/5000))
            if not (t-5000 < end[a] <= t-2000 and start[a] <= t-5000 and
                    t < end[b] and t+5000 <= high):
                continue
            ka, kb = events[a][0], events[b][0]
            if any(abs(events[k][1]-widths[k0]) > .0005 for k, k0 in [(a, ka), (b, kb)]):
                different.append((a, b))
            lag = (t-end[a])/1000 + tails[a]
            d = distance(positions[ka], positions[kb])
            assert d > 2000 + 10*(events[a][1]+events[b][1]+4) + 1600*(lag+2)
            n += 1
            if end[b] <= t+5000:
                last = lag+(end[b]-t)/1000-tails[b]
                span = (end[b]-start[a])/1000
                deficit = d - 2000 - 10*(events[b][1]+4) - 1600*(span+2)
                print("T-246 hit", a, b, "last to decision/end, travel",
                      "%.6f %.6f %.6f" % (lag, last, d/1500),
                      "onset to mark s %.3f shortfall m %.1f" % (span, deficit),
                      "width checks", *(round(events[k][1]-widths[k0], 4)
                                       for k, k0 in [(a, ka), (b, kb)]))
        print(date, "positive decisions independently checked", n, "conflicts", different)

    return {k: events[k][1]-tail for k, tail in tails.items()}


def compare(lines, day, events, widths, clocks, final_click):
    values = []
    null = []
    after_slow = expected = 0
    for side in "ab":
        rows = [r for r in lines if r[1][5:9] == day+side]
        y, x, q, p = [np.array([float(r[j]) for r in rows]) for j in (6, 8, 9, 12)]
        keys = sorted({r[2] for r in rows}, key=lambda k: events[k][0][1])
        index = [keys.index(r[2]) for r in rows]
        cues = np.empty(len(keys))
        cues[index] = x

        def saving(cue, outcome=y):
            u = math.log(1.5)*(cue-q)
            return outcome*u - (np.logaddexp(0, logit(p)+u) + np.log1p(-p))

        delta = saving(x)
        after_slow += y[x > 0].sum()
        expected += (x > 0).sum() * y.mean()
        null.append(np.array([saving(np.roll(cues, i)[index]).mean() for i in range(len(keys))]))
        print(day+side, "distinct A slow/all", sum(cues > 0), len(keys),
              "B ends after A slow vs faster", [(int(sum(y[k])), int(sum(k))) for k in (x>0, x<0)],
              "mean substitute %.9f" % saving(cues.mean()).mean())
        flags, keep = Counter(), []
        latest = np.array([final_click.get(r[1], -1) for r in rows])
        at_risk = latest >= 5
        endings = latest <= 10
        for i in np.flatnonzero((endings != y) & at_risk):
            print("last detection changes target", rows[i][1], "%.6f" % latest[i])
        print(day+side, "click outcomes", sum(endings[at_risk]), "/", sum(at_risk),
              "changes", sum((endings != y) & at_risk), "gain %.9f" %
              saving(x, endings)[at_risk].mean())
        for r in rows:
            _, b, a, *_ = r
            (ka, wa), (kb, wb) = events[a], events[b]
            changed = any(abs(widths[k]-w) > .0005 for k, w in [(ka, wa), (kb, wb)])
            if changed:
                print("disagreement", a, b, *(round(x, 3) for x in (wa, widths[ka], wb, widths[kb])))
            flags["conflict"] += changed
            flags["target_diff"] += (round(wb, 3) <= 10) != (round(widths[kb], 3) <= 10)
            flags["five_diff"] += any((round(widths[k], 3) > 5) != (round(w, 3) > 5)
                                      for k, w in [(ka, wa), (kb, wb)])
            active = any(float(k[1])+clocks[k[0]] < hi and float(k[1])+clocks[k[0]]+d > lo
                         for k, d in ((ka, 5), (kb, 10)) for lo, hi in timing["RUNS"][day])
            stale = final_click.get(b, -1) < 5
            keep.append(not (changed or active or stale))
        print(day+side, dict(flags), "strict", sum(keep), "saved %.9f" % delta[keep].mean())
        values.append(delta[keep].mean())

    both = np.add.outer(*null).ravel()/2
    print(day, "ends after slow A vs B rates", int(after_slow), "%.6f" % expected)
    print(day, "strict gain %.9f" % np.mean(values), "exact >= actual",
          sum(both >= both[0]-1e-12), len(both), "average %.9f" % both.mean())
    return both


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    positions, widths = fixes(args.folder, timing["tracks"](args.folder))
    events, clocks = data(args.folder, positions)
    final = possible(events, args.folder, positions, clocks, widths)
    for k in sorted({key for (key, w) in events.values()
                     if key in widths and abs(widths[key]-w) > .0005}):
        loc = next(id_ for id_, (key, w) in events.items() if key == k)
        stop = events[loc][1]
        extra = sorted(float(t-k[1]) for tag, t in positions
                       if tag == k[0] and 0 < float(t-k[1]) < stop-.0005)
        print("revised", loc, "new buzz offsets", extra, "last detection", final.get(loc))
    lines = [r.split() for r in args.log.read_text(encoding="utf-8-sig").splitlines()
             if r.startswith("case sw17")]
    v, w = [compare(lines, d, events, widths, clocks, final) for d in timing["RUNS"]]
    all_shifts = np.add.outer(v, w)/2
    print("both exact >= actual", (all_shifts >= all_shifts[0, 0]-1e-12).sum(), all_shifts.size,
          "mean %.9f" % all_shifts.mean())
