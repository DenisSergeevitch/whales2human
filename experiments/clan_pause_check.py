"""T-1026. Independently check the selection and each line of a --details replay."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from math import ceil, dist, fsum, log, sqrt
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = "106a 114b 119b 061b 078a 085a 090b".split()
STOP = dict(zip(DEV, [30625, 23360, 31590, 26800, 35570, 34230, 32455]))
LATER = "091b 097a 100b 115b 133b 134a".split()
SEC = 1_000_000_000
TOL = 2_000_000
HASHES = {k: h for name in ["inputs.sha256", "recipient-pace.sha256"]
          for h, k in map(str.split, Path(__file__).with_name(name).read_text().splitlines())}


def path(root, key):
    p = root/key
    with p.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[key]:
            raise ValueError(f"Invalid {key}")
    return p


def read(root, key):
    with path(root, key).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def reference(root):
    # Balance the kernel contributions directly, by inverse cluster sizes.
    items = []
    for line, row in read(root, "S01/DominicaCodas.csv"):
        if line > 4931:
            break
        gaps = [float(row[f"ICI{j}"]) for j in (1, 2, 3)]
        if int(row["nClicks"]) > 3 and min(gaps) >= .015:
            items.append((row["Clan"], row["Unit"], row["Date"].replace("-", "/"), gaps))
    n = Counter((u, d) for _, u, d, _ in items)
    days = Counter(u for u, d in n)
    size = Counter(c for c, u in {(a, b) for a, b, _, _ in items})
    w = np.array([[int(c == k)/(n[u, d]*days[u]*size[c]) for k in ("EC1", "EC2")]
                  for c, u, d, _ in items])
    g = np.array([row[3] for row in items])

    def estimate(query, tag, bounds=False):
        if bounds:
            # Enclose the ratio over a +/- 2 ms box. Each reference can
            # have a different closest point, so this is conservative.
            lo, hi = np.log((query-.002)/g), np.log((query+.002)/g)
            near = np.maximum(0, np.maximum(lo, -hi))
            far = np.maximum(abs(lo), abs(hi))
            local, other = w.T @ np.exp(-12.5*np.array([
                (far**2).sum(axis=1), (near**2).sum(axis=1)]).T) + .0001
            if tag == "103a":
                local, other = other, local
            return local[0]/(local[0]+other[1]), local[1]/(local[1]+other[0])
        sims = np.exp(-12.5*np.log(query/g)**2).cumprod(axis=1)
        m = w.T @ sims[:, 1:] + .0001
        return m[int(tag == "103a")]/m.sum(axis=0)

    return estimate


def tables(root, tags):
    streams, flags = [], set()
    for key in ["S01/sperm-whale-dialogues.csv", "retag.csv"]:
        by_tag = defaultdict(dict)
        focal = defaultdict(list)
        for line, r in read(root, key):
            t = r["REC"][2:6]
            if t[:3] not in {k[:3] for k in tags}:
                continue
            times = [round(Decimal(r["TsTo"])*SEC)]
            gaps = []
            for j in range(1, int(r["nClicks"])):
                g = round(Decimal(r.get(f"ICI{j}") or "0")*SEC)
                if g <= 0:
                    break
                gaps.append(g)
                times.append(times[-1]+g)
            b = int(r["Whale"]) == 1
            valid = len(times) == int(r["nClicks"]) and r.get("Focal", str(float(b))) == str(float(b))
            by_tag[t][line] = r["REC"], b, times, gaps
            if key == "retag.csv" and not valid:
                flags.add(line)
            if valid and b and len(times) >= 4:
                focal[t[:3], len(times)].append((t, line, gaps, times[0]))
        conflict = set()
        for group in focal.values():
            for a, b in combinations(group, 2):
                if a[0] != b[0] and max(abs(x-y) for x, y in zip(a[2], b[2])) <= TOL:
                    conflict.update([a[1], b[1]])
        streams.append((by_tag, conflict))

    (old, bad), (new, rejected) = streams
    flags.update(rejected)
    for tag in tags:
        recs = defaultdict(dict)
        for i, (rec, b, times, gaps) in new[tag].items():
            matches = [j for j, v in old[tag].items() if abs(v[2][0]-times[0]) <= 100000]
            if bad.intersection(matches) or len(matches) == 1 and old[tag][matches[0]][1] != b:
                flags.add(i)
            if rec == "sw061b00":
                rec, = {old[tag][j][0] for j in matches}
            recs[rec][i] = (b, times, gaps)
        yield tag, recs, flags


def propose(group, flags):
    all_marks = [(z, i, b) for i, (b, ts, _) in group.items() for z in ts]
    for i, (b, ts, g) in group.items():
        if b or i in flags or len(ts) < 4 or min(g[:3]) < 15000000:
            continue
        t = ts[3]
        others = [(z, wearer) for z, j, wearer in all_marks if i != j and z <= t]
        if any(abs(z-u) <= TOL for z, _ in others for u in ts[:4]):
            continue
        if any(wearer and t-z <= SEC//2 for z, wearer in others):
            continue
        prior = {j for j, (_, ys, _) in group.items() if j != i and t-12*SEC <= ys[0] <= t}
        if flags.intersection(prior) or any(group[j][1][0] >= ts[0] for j in prior):
            continue
        if any(ts[0]-ys[0] in range(1, SEC+1) and len(ys) >= 4 and ys[3] <= t
               and max(abs(u-v) for u, v in zip(g[:3], h[:3])) <= TOL
               for _, ys, h in group.values()):
            continue
        extra = []
        for role in (True, False):
            ages = [(t-group[j][1][0])/SEC for j in prior if group[j][0] == role]
            extra.extend([min(ages, default=12), len(ages)])
        yield t, i, np.array(g[:3])/SEC, extra


def rebuild(root, tags):
    estimate = reference(root)
    for tag, recs, flags in tables(root, tags):
        options = sorted(v for group in recs.values() for v in propose(group, flags))
        if not options:
            continue
        file, = {k for k in HASHES if k.startswith("S06/") and "_"+tag+"prh" in k}
        signals = loadmat(path(root, file), squeeze_me=True, variable_names=["A", "p", "pitch", "fs"])
        rate = signals["fs"]
        n = int(2*rate)
        a, d, p = (signals[k] for k in ("A", "p", "pitch"))

        def movement(start, end):
            power = fsum(dist(a[j], a[j+1])**2 for j in range(start, end))
            return log(max(1e-6, rate*sqrt(power/(end-start))))

        last = -4*SEC
        for t, i, g, extra in options:
            k = (t*n)//(2*SEC)
            y0 = ceil(Decimal(t)*n/(2*SEC))+n
            if t-last < 4*SEC or k < 6*n or y0+n >= min(len(d), STOP.get(tag, len(d))*rate):
                continue
            if any(not np.isfinite(s[k-6*n:y0+n+1]).all() for s in (p, d, a)):
                continue
            last = t
            before, after = estimate(g, tag)
            x = [before, *extra, *map(log, g), sum(g)]
            for s in (p, d):
                x.extend((s[k], s[k]-s[k-n], s[k]-s[k-3*n]))
            x.extend(movement(k-u*n, k-v*n) for u, v in [(6, 3), (3, 2), (2, 1), (1, 0)])
            yield tag, i, before, after, movement(y0, y0+n), x


def challenge(events, cases, views):
    """Post hoc. Can one adjustment per day explain the gain?"""
    sample = [(tag, before-after, y, features[-1], cases[tag, i][3])
              for tag, i, before, after, y, features in events if tag in views]
    size = Counter(r[0] for r in sample)
    first = {}
    weights, held, subsequent = [], [], []
    for tag, offset, *_ in sample:
        weights.append(1/(len(size)*size[tag]))
        subsequent.append(tag in first)
        held.append(first.setdefault(tag, offset))
    shift, y, repeat, h = np.array([r[1:] for r in sample]).T
    actual = h + log(1.25)*shift
    carry = h + log(1.25)*np.array(held)

    def loss(forecast):
        return np.average((y-forecast)**2, weights=weights)

    # Project the residuals onto the adjustment vector, truncated at zero.
    best = max(0, np.dot(weights, shift*(y-h))/np.dot(weights, shift**2))
    print("first tag", views[0], "first cue loss", loss(carry), "actual", loss(actual),
          "better after first", sum(subsequent & (abs(y-actual) < abs(y-carry))), "/", sum(subsequent))
    print("repeat", loss(repeat), "updated repeat", loss(repeat+log(1.25)*shift),
          "best H update", loss(h+best*shift))


def rejoin(root, tags, events, ids, separated):
    """Reconstruct the immediately previous opening on each local stream."""
    role = {i: r["Whale"] for i, r in read(root, "retag.csv")}
    estimate = reference(root)
    pairs = {}
    for tag, recs, flags in tables(root, tags):
        for group in recs.values():
            eligible = {i: (t, g) for t, i, g, _ in propose(group, flags)}
            by_role = defaultdict(list)
            for i, (_, times, _) in group.items():
                by_role[role[i]].append((times[0], i))
            for stream in by_role.values():
                stream.sort()
                counts = Counter(t for t, _ in stream)
                for (prior, j), (start, i) in zip(stream, stream[1:]):
                    if i not in eligible or j not in eligible or counts[prior] != 1:
                        continue
                    t, g = eligible[i]
                    age = (t-prior)/SEC
                    if age > 12 or any(start <= z <= t for z in group[j][1]):
                        continue
                    old = eligible[j][1]
                    if eligible[j][0] < start:
                        left, right = estimate(old, tag, True), estimate(g, tag, True)
                        if left[0] > right[1] or right[0] > left[1]:
                            separated.add(i)
                        pairs[i] = j, estimate(old, tag)[1], [age, dist(np.log(g), np.log(old)),
                                                              *map(log, old)]
    for tag, i, _, current, y, x in events:
        if i in pairs:
            j, past, extra = pairs[i]
            if ids.get((tag, i)) != j:
                raise ValueError(f"Wrong prior for {i}")
            yield tag, i, past, current, y, x + [past] + extra


def check(root, log_file, full, changes=False):
    cases = {}
    key, ids = ("pair" if changes else "case"), {}
    for line in log_file.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(key+" ") and not line.startswith(key+" tag "):
            _, tag, row, *data = line.split()
            if (tag, int(row)) in cases:
                raise ValueError("Duplicate case")
            if changes:
                ids[tag, int(row)] = int(data.pop(0))
            cases[tag, int(row)] = list(map(float, data))
    tags = DEV + (LATER+["103a"] if full else [])
    events = list(rebuild(root, tags))
    separated = set()
    if changes:
        events = list(rejoin(root, tags, events, ids, separated))
    if set(cases) != {(t, i) for t, i, *_ in events} or len(cases) != len(events):
        raise ValueError("Selected rows disagree")
    diffs, day_errors = [], defaultdict(list)
    for tag in tags:
        train = [e for e in events if e[0] in DEV and e[0] != tag]
        size = Counter(e[0] for e in train)
        w = np.array([1/(len(size)*size[e[0]]) for e in train])
        X = np.array([[1, *e[-1]] for e in train])
        y = np.array([e[4] for e in train])
        # Fit in original units with a column-scaled penalty and a free intercept.
        sd = np.sqrt(np.average((X-np.average(X, axis=0, weights=w))**2, axis=0, weights=w))
        design = np.vstack([X*np.sqrt(w[:, None]), np.diag(sd*sqrt(.1))])
        rhs = np.r_[y*np.sqrt(w), np.zeros(X.shape[1])]
        beta = np.linalg.lstsq(design, rhs, rcond=None)[0]
        for t, i, before, after, obs, x in events:
            if t == tag:
                h = np.dot([1, *x], beta)
                change = (before-after)*log(1.25)
                gain = change*(2*(obs-h)-change)
                day_errors[t].append(((obs-h)**2, (obs-h-change)**2))
                diffs.append(np.subtract([before, after, obs, h, h+change, gain], cases[t, i]))
    err = np.max(np.abs(diffs), axis=0)
    if not np.isfinite(err).all() or max(err) > 1e-8:
        raise ValueError("Audit disagrees")
    print(len(events), "cases verified, maximum absolute discrepancies", err)
    if changes:
        for views in ([DEV, LATER, ["103a"]] if full else [DEV]):
            daily = [np.mean(day_errors[t], axis=0) for t in views if t in day_errors]
            print(views[0], "reconstructed H and update", *np.mean(daily, axis=0))
            kept = defaultdict(list)
            for (tag, row), values in cases.items():
                if tag in views and row in separated:
                    kept[tag].append(values[-1])
            for tag, scores in sorted(kept.items()):
                print(tag, "separated", len(scores), np.mean(scores))
            print(views[0], "separated pairs", sum(map(len, kept.values())), "dates", len(kept),
                  "saving", np.mean([np.mean(v) for v in kept.values()]) if kept else "NA")
        return
    for views in ([DEV, LATER, ["103a"]] if full else [DEV]):
        challenge(events, cases, views)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("details", type=Path)
    cli.add_argument("--all", action="store_true")
    cli.add_argument("--changes", action="store_true", help="check clan_change.py pairs")
    args = cli.parse_args()
    check(args.root, args.details, args.all, args.changes)
