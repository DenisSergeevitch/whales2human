"""T-596. Rebuild T-244 clocks using progressively available matches."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vowel_move as vm


def links(a, b, codas):
    # Work in the parent's lexical tag order even on reverse forecasts.
    sign = 1 if a < b else -1
    return sorted((sign*(y.start-x.start), x.end, y.end, x.row, y.row)
                  for x in codas[a] if x.n >= 3 for y in codas[b] if vm.same(x, y))


def window(matches):
    best = left = start = 0
    for right, link in enumerate(matches):
        while link[0] - matches[left][0] > 3:
            left += 1
        if right-left+1 > best:
            best, start = right-left+1, left
    return matches[start:start+best]


def estimate(matches, sign):
    group = window(matches)
    best = len(group)
    reused = any(len({r[k] for r in group}) < best for k in (3, 4))
    if best < 5:
        return None, best, reused, False
    mid = median(r[0] for r in group)
    tied = any(matches[k+best-1][0] - matches[k][0] <= 3 and
               median(r[0] for r in matches[k:k+best]) != mid
               for k in range(len(matches)-best+1))
    return sign*mid, best, reused, tied


def relocate(c, t, marks, flagged, sensor):
    b = c["pair"][1]
    hist = [r for r in marks if r.claimed and t-vm.HIST <= r.end <= t]
    if any((b, r.row) in flagged for r in hist):
        return None, "duplicate"
    good = sorted((r for r in marks if r.valid), key=lambda r: r.start)
    if not good[0].start <= t <= good[-1].end:
        return None, "span"
    p, q, fs = sensor
    k, h, ph = vm.index(fs, t), round(fs*vm.HORIZON), round(fs*vm.PITCH_H)
    if (k < h or k+h >= len(p) or
            not all(np.isfinite(v[k-h:k+h+1]).all() for v in (p, q))):
        return None, "coverage"
    x = [p[k], p[k]-p[k-h], q[k], abs(q[k]-q[k-ph]), *c["x"][4:-1],
         float(sum(r.valid for r in hist))]
    return dict(c, x=x, y=p[k+h]-p[k]), "kept"


def score(label, cases, details):
    if len({c["date"] for c in cases}) < 2:
        print(label, "too few dates", len(cases))
        return
    gain, folds, base, cue, _ = vm.lodo(
        cases, np.array([c["y"] for c in cases]), np.array([c["cue"] for c in cases]))
    print(label, len(cases), "gain", gain)
    for date, (n, b, f) in folds.items():
        print(label, date, n, b, f, b-f)
    print(label, "base cue", *(np.mean([v[k] for v in folds.values()]) for k in (1, 2)))
    print(label, "wins", int(sum(base > cue)), "ties", int(sum(base == cue)))
    print(label, "omit from average", *(np.mean([b-f for d, (_, b, f) in folds.items()
                                                if d != day]) for day in folds))
    if details:
        for c, x, y in zip(cases, base, cue):
            print("loss", label, c["row"], x, y)


def timing(cases, kept, offsets, cache, starts, prefix):
    """Post-review diagnostics. Neither fitted line nor median is ground truth."""
    for a, b in sorted({tuple(sorted(c["pair"])) for c in cases}):
        sign = 1 if (a, b) in cache else -1
        pair = (a, b) if sign == 1 else (b, a)
        group = window(cache[pair])
        t = np.array([starts[r[3 if sign == 1 else 4]] for r in group])
        d = np.array([r[0] for r in group])
        print("window SD ms", a, b, len(group), 1000*d.std())
        if a != "090a":
            continue
        slope, intercept = np.polyfit(t, d, 1)
        residual = d-(slope*t+intercept)
        rel = d-np.median(d)
        print("090 drift ppm, rms ms line and median", slope*1e6,
              1000*np.sqrt(np.mean(residual**2)), 1000*np.sqrt(np.mean(rel**2)))
        for i in (t.argmin(), t.argmax()):
            print("090 ends", t[i], 1000*rel[i])
        for clock in (offsets, prefix):
            errors, same = [], 0
            for c, _, _ in kept:
                u, v = c["pair"]
                if u not in (a, b):
                    continue
                x = c["t0"]
                line = x*(1+slope)+intercept if u == a else (x-intercept)/(1+slope)
                off = clock[u, v] if clock is offsets else clock[c["row"]]
                errors.append(1000*abs(x+off-line))
                same += vm.index(10, line) == vm.index(10, x+off)
            print("090 versus line", "full" if clock is offsets else "strict",
                  len(errors), same, median(errors))
    missing = [c for c in cases if c["row"] not in prefix]
    print("missing category", Counter(c["cue"] for c in missing))
    for c in missing:
        if c["pair"][0].startswith("090"):
            print("090 absent", c["row"], c["pair"][0], c["t0"])
    ms, moved, outcomes = [], [], []
    for c, new, _ in kept:
        off, full = prefix[c["row"]], offsets[c["pair"]]
        shift = vm.index(10, c["t0"]+off)-vm.index(10, c["t0"]+full)
        ms.append(1000*abs(off-full))
        moved.append(bool(shift))
        outcomes.append((c["y"], new["y"]))
        if c["row"] in (3614, 2040, 2132, 2223):
            print("example ms", c["row"], 1000*(off-full), shift)
    y, z = np.array(outcomes).T
    diff = abs(y-z)[moved]
    print("absolute ms median max, expected crossings, observed, unchanged over 40 ms",
          median(ms), max(ms), sum(ms)/100, sum(moved), sum((np.array(ms)>40) & ~np.array(moved)))
    print("moved median max m, common SD, correlation", median(diff), max(diff),
          y.std(), np.corrcoef(y, z)[0, 1])


def uncertainty(cases, kept):
    rng = np.random.default_rng(596)
    draws = 999
    days = np.array([c["date"] for c in cases])
    sizes = Counter(c["date"] for c, _, _ in kept)
    def gain(rows, cue):
        return vm.lodo(rows, np.array([c["y"] for c in rows]), cue)[0]

    deletion = []
    for _ in range(draws):
        idx = np.concatenate([rng.choice(np.flatnonzero(days == d), sizes[d], replace=False)
                              for d in sorted(sizes)])
        subset = [cases[i] for i in sorted(idx)]
        deletion.append(gain(subset, np.array([c["cue"] for c in subset])))
    print("random deletion", np.quantile(deletion, [.025, .5, .975]))
    for sample in (kept, [r for r in kept if r[2]]):
        full, strict, _ = zip(*sample)
        strata = defaultdict(list)
        for i, c in enumerate(full):
            strata[c["date"], c["ctype"]].append(i)
        cue = np.array([c["cue"] for c in full])
        actual = np.array([gain(rows, cue) for rows in (full, strict)])
        sims = []
        for _ in range(draws):
            shuffled = cue.copy()
            for idx in strata.values():
                shuffled[idx] = rng.permutation(cue[idx])
            sims.append([gain(rows, shuffled) for rows in (full, strict)])
        print("shuffle", len(full), "movable",
              sum(len(v) for v in strata.values() if np.ptp(cue[v]) > 0),
              "at least", (np.array(sims) >= actual).sum(axis=0), "of", draws)


def run(root, details, review=False):
    cases = vm.build(root)
    codas, dates = vm.load(root)
    flagged = vm.flags(codas, dates)
    starts = {r.row: r.start for records in codas.values() for r in records}
    counts = defaultdict(Counter)
    offsets, cache, sensors = {}, {}, {}
    kept, prefix = [], {}
    for c in cases:
        a, b = pair = c["pair"]
        sign = 1 if a < b else -1
        if pair not in cache:
            cache[pair] = links(a, b, codas)
            offsets[pair], n, reused, tied = estimate(cache[pair], sign)
            lo, hi = sorted(pair)
            assert (sign*offsets[pair], n) == vm.clock(codas[lo], codas[hi])
            print("links", a, b, len(cache[pair]), n, reused, tied)
        if b not in sensors:
            sensors[b] = vm.sensors(root, b, dates[b])
        fs = sensors[b][2]
        ta, tb = c["t0"], c["t0"] + offsets[pair]
        ref = vm.index(fs, tb)
        check, _ = relocate(c, tb, codas[b], flagged, sensors[b])
        assert check["x"] == c["x"] and check["y"] == c["y"]
        begin = starts[c["row"]]
        cuts = {
            "strict": lambda x, y: x < ta and y < tb,
            "anyB": lambda x, y: x < ta,
            "inclusive": lambda x, y: x <= ta and y <= tb,
            "guard": lambda x, y: x < ta-30 and y < tb-30,
            "throughA": lambda x, y: x <= ta,
            "before": lambda x, y: x < begin and y < begin+offsets[pair],
        }
        for mode, accept in cuts.items():
            count = counts[mode, c["date"]]
            eligible = [r for r in cache[pair] if accept(r[1], r[2])]
            off, n, reused, tied = estimate(eligible, sign)
            count["N"] += 1
            status, shift = "absent", None
            if off is not None:
                shift = vm.index(fs, ta+off)-ref
                status = "earlier" if shift < 0 else "later" if shift > 0 else "same"
                count["reused"] += int(reused)
                count["tied"] += int(tied)
                count["max"] = max(count["max"], abs(shift))
            count[status] += 1
            reason = "-"
            if mode == "strict" and off is not None:
                revised = [r for r in cache[pair] if r[1] < ta and r[2] < ta+off]
                again = estimate(revised, sign)[0]
                count["unstable"] += int(again != off)
                new, reason = relocate(c, ta+off, codas[b], flagged, sensors[b])
                count[reason] += 1
                if new:
                    kept.append((c, new, off <= offsets[pair]))
                    prefix[c["row"]] = off
            if details:
                print("anchor", mode, c["row"], a, b, ref, n, off, shift, reason)

    print("distinct rows", len({c["row"] for c in cases}))
    for key, count in sorted(counts.items()):
        print(*key, dict(count))
    strict = [v for (mode, _), v in sorted(counts.items()) if mode == "strict"]
    for i in range(len(strict)):
        rest = sum(strict[:i]+strict[i+1:], Counter())
        print("delete date", i+1, rest["same"], rest["N"])
    score("original", cases, details)
    for label, sample in [("common", kept), ("no_later", [r for r in kept if r[2]])]:
        score(label+"_full", [r[0] for r in sample], details)
        score(label+"_prefix", [r[1] for r in sample], details)
    if review:
        timing(cases, kept, offsets, cache, starts, prefix)
        uncertainty(cases, kept)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--review", action="store_true",
                        help="run timing, matched deletion and shuffle diagnostics")
    args = parser.parse_args()
    run(args.root, args.rows, args.review)
