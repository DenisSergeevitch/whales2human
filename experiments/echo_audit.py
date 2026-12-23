"""Pressure lookup and most recent click. See echo-clock-audit.md."""
import argparse
import hashlib
from collections import Counter
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
CLOCK = run_path(str(HERE/"echo_clock.py"))


def pick(error, candidates):
    if not len(candidates):
        return None
    values = error[candidates]
    ties = candidates[values <= values.min()+1e-8]
    return ties[0] if len(ties) == 1 else None


def challenge(i, w, obs, clicks, depth, details):
    shifts = CLOCK["SHIFTS"]
    z = depth(clicks[:, None]+shifts)
    common = np.isfinite(z).all(axis=1)
    hit, chosen = [], []
    altered = 0
    marks = sorted((sum(obs[j]), j) for j, _ in w)
    arrivals = np.array([a for a, j in marks])
    for a, j in marks:
        target = obs[j][0]
        k = clicks.searchsorted(a)
        use = np.flatnonzero(common[:k])
        ranges = 750*(a-clicks[:k])
        err = abs(ranges[:, None]-(z[:k]+depth(a+shifts))/2)
        picks = [pick(col, use) for col in err.T]
        old = pick(err[:, 1], np.flatnonzero(np.isfinite(err[:, 1])))
        altered += old != picks[1]
        previous = arrivals.searchsorted(a)-1
        if previous < 0:
            donor = use[-1] if len(use) else None
        else:
            donor = pick(abs(ranges-750*obs[marks[previous][1]][1]), use)
        chosen.append(picks)
        hit.append([b is not None and abs(clicks[b]-target) <= .001 for b in picks+[donor]])
        if details:
            print("test", i, j, "hit -/0/+/previous", *map(int, hit[-1]))
    hits = np.array(hit, dtype=int)
    print("common", i, "altered at zero", altered, "hits -/0/+/previous", *hits.sum(0))
    for col in (0, 2):
        diff = hits[:, col]-hits[:, 1]
        print(shifts[col], "changed, won, lost", sum(p[col] != p[1] for p in chosen),
              (diff > 0).sum(), (diff < 0).sum())
    unchanged = sum(x[0] == x[1] == x[2] for x in chosen)
    print("identical under all clocks", unchanged)
    return hits.mean(0), unchanged


def check(root, details=False):
    digest, name = (HERE/"echo-audit.sha256").read_text().split()
    path = root/name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Check regular-click input")
    reg = loadmat(path)["whale"].ravel()
    counts = Counter()
    gains, ranks, geometry = [], [], []
    regular = {label: [] for label in ("zero", "rounded", "minus", "plus")}
    linked = []
    identical = 0
    intervened, sensitivity = [], []
    for i, e, start, p, gap in CLOCK["read"](root):
        if abs(gap) > 1.00001:
            continue
        points = CLOCK["knots"](e["surface"], 0)
        w = CLOCK["residuals"](points, e["CLclean"], start, p, 1500, 0., Counter())
        if len(w) < 5:
            continue
        grid = start + np.arange(len(p))/25

        def depth(t):
            return np.interp(t, grid, p, left=np.nan, right=np.nan)

        r = reg[i-1]
        t, z = r["CLreg"].ravel(), r["CLreg_depth"].ravel()
        if not t.size and z.size == 1 and np.isnan(z[0]):
            z = z[:0]
        if r["dive_no"].item() != i or len(t) != len(z):
            raise ValueError(f"Unmatched records on dive {i}")
        x = np.array([t, np.floor(t+.5), t-11.27, t+11.27])
        err = abs(depth(x)-z)
        ok = np.isfinite(t) & (t > 0) & np.isfinite(z)
        cover = ok & np.isfinite(err).all(axis=0)
        print("dive, regular, valid, common", i, len(t), ok.sum(), cover.sum())
        for label, a in zip(regular, err, strict=True):
            if cover.any():
                errors = a[cover]
                regular[label].extend(errors)
                print(label, "median p95", *np.percentile(errors, [50, 95]).round(6))
        unique, index, n = np.unique(t, return_index=True, return_counts=True)
        lookup = {u: err[0, k] for u, k, m in zip(unique, index, n)
                  if m == 1 and ok[k] and np.isfinite(err[0, k])}
        subset = []
        clicks = np.unique(e["CLclean"])
        clicks = clicks[np.isfinite(clicks)]
        dep = depth(clicks)
        obs = {j: (cue, delay) for j, cue, delay in points}
        rates, unchanged = challenge(i, w, obs, clicks, depth, details)
        sensitivity.append(rates)
        identical += unchanged
        local, rank = Counter(), Counter()
        examples = {}
        for j, _ in w:
            cue, delay = obs[j]
            arrival = cue + delay
            if cue in lookup:
                subset.append(lookup[cue])
            end = clicks.searchsorted(arrival)
            since = end - clicks.searchsorted(cue+.001, side="right")
            intervening = since > 0
            last = end-1
            rank.update(end-k for k in np.flatnonzero(abs(clicks[:end]-cue) <= .001))
            error = abs(750*(arrival-clicks[:end])-(dep[:end]+depth(arrival))/2)
            finite = np.flatnonzero(np.isfinite(error))
            best = pick(error, finite)
            recent = end > 0 and abs(clicks[last]-cue) <= .001
            geom = best is not None and abs(clicks[best]-cue) <= .001
            local.update(dict(n=1, intervened=int(intervening), recent=int(recent),
                              geometry=int(geom), no_recent=int(not end),
                              no_geometry=int(best is None), both_miss=int(not (recent or geom)),
                              same_wrong=int(not (recent or geom) and best == last)))
            examples.setdefault((int(recent), int(geom)), j)
            if details:
                print("cell", i, j, "intervening", max(0, since), "hits", int(recent), int(geom))
        linked.extend(subset)
        if subset:
            print("exact joins", len(subset), "median p95", *np.percentile(subset, [50, 95]).round(6))
        ranks.append({int(k): v/len(w) for k, v in rank.items()})
        geometry.append(local["geometry"]/len(w))
        print("hits by backward rank", {int(k): v for k, v in sorted(rank.items())})
        print("recovery", dict(local), "example cells (recent, geometry)", examples)
        counts.update(local)
        counts["linked"] += len(subset)
        gains.append((local["geometry"]-local["recent"])/len(w))
        intervened.append(local["intervened"])
    if len(gains) != 5 or counts["n"] != 503:
        raise ValueError("First-knot panel changed")
    omitted = [np.delete(gains, j).mean() for j in range(len(gains))]
    for label, group in regular.items():
        print("regular pooled", label + ", n median p95", len(group), *np.percentile(group, [50, 95]))
    print("surface pooled zero, n median p95", len(linked), *np.percentile(linked, [50, 95]))
    print("pooled identical under all clocks", identical, "of", counts["n"])
    print("total", dict(counts), "lookup support", 2*counts["linked"] >= counts["n"])
    print("geometry minus recent, omissions", np.mean(gains), *omitted)
    for drop in [None, *range(len(gains))]:
        keep = [i for i in range(len(gains)) if i != drop]
        keys = sorted(set().union(*(ranks[i] for i in keep)))
        best = max(keys, key=lambda k: sum(ranks[i].get(k, 0) for i in keep))
        score = np.mean([ranks[i].get(best, 0) for i in keep])
        fit = np.mean([geometry[i] for i in keep])
        print("omit index, best rank, rank hits, geometry, lead", drop, best, score, fit, fit-score)
        m = np.mean([sensitivity[i] for i in keep], axis=0)
        print("clock rates -/0/+/previous, margin", *m, m[1]-max(m[0], m[2]))
    if counts["intervened"] < 10 or np.count_nonzero(intervened) < 2:
        print("insufficient intervening clicks")
    else:
        print("stable lead", bool(min(omitted+[np.mean(gains)]) > 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    check(args.root, args.details)
