"""T-611. At click three, does a regional ending estimate time B's next start?"""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from itertools import accumulate, combinations, groupby
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# One tag per date. T-37 release limits in seconds, before the 30 s buffer.
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
SPENT = "091b 097a 100b 115b 133b 134a".split()
OTHER = ["103a"]
REGIONS = ("EC1", "EC2", "Pacific")
S = 10**9
MS = S // 1000


def checked(root, name):
    for manifest in ("inputs.sha256", "recipient/inputs.sha256"):
        lines = (Path(__file__).parent / manifest).read_text(encoding="utf8").splitlines()
        pins = {p: h for h, p in map(str.split, lines)}
        if name in pins:
            path = root / name
            with path.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() == pins[name]:
                    return path
            raise ValueError(f"Wrong version of {name}")
    raise ValueError(f"No hash for {name}")


def rows(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def gaps(row, n):
    """Integer ns, stopping at the first missing or nonpositive interval."""
    for j in range(1, n):
        x = round(float(row.get(f"ICI{j}") or 0) * S)
        if x <= 0:
            break
        yield x


def references(root):
    data, labels = defaultdict(list), {}
    for name in ("S01/DominicaCodas.csv", "S02/pacific_coda_data.csv"):
        for _, r in rows(root, name):
            if "Clan" in r:
                day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
                if day.year > 2012:
                    labels[r["codaNUM2018"]] = day, r["Clan"]
                    continue
                region, n = r["Clan"], int(r["nClicks"])
            else:
                if int(r["year"]) > 2012:
                    continue
                region, n = "Pacific", int(r["nclicks"])
            g = list(gaps(r, min(10, n)))
            if n >= 3 and len(g) == min(10, n)-1 and min(g[:2]) >= 15*MS:
                data[region].append((g[0], g[1], sum(g[2:])))
    print("Reference calls", {r: len(data[r]) for r in REGIONS})
    return [np.array(data[r]) for r in REGIONS], labels


def ending(reference, opening):
    # Same units in numerator and denominator. Stable sorting keeps file order.
    d2 = np.sum(np.log(reference[:, :2] / opening)**2, axis=1)
    nearest = np.argsort(d2, kind="stable")[:31]
    return np.median(reference[nearest, 2]) / S


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    b: bool
    valid: bool
    start: int
    g: tuple
    marks: tuple
    disputed: bool = False

    @property
    def blocked(self):
        return self.disputed or not self.valid


def read_calls(root, tags, labels, original=False):
    """Check all tag views of a date before choosing the analysis stream."""
    source = "S01/sperm-whale-dialogues.csv" if original else "retag.csv"
    days = {tag[:3] for tag in tags}
    calls, owners, context = defaultdict(list), defaultdict(set), Counter()
    for i, r in rows(root, source):
        tag = r["REC"][2:6] if original else r["Tag"][2:]
        if tag[:3] not in days:
            continue
        b, n = int(r["Whale"]) == 1, int(r["nClicks"])
        start = round(float(r["TsTo"]) * S)
        g = tuple(gaps(r, n))
        valid = len(g) == n-1
        if not original:
            valid &= r["Focal"] == ("1.0" if b else "0.0")
            if b:
                owners[tag].add(r["Name"])
            if r["codaNUM2018"] in labels:
                day, clan = labels[r["codaNUM2018"]]
                if day.strftime("%j") != tag[:3] or clan != ("EC2" if tag in OTHER else "EC1"):
                    raise ValueError(f"Unexpected context at {i}")
                if tag in tags:
                    context[clan] += 1
        calls[tag].append(Call(i, tag, r["REC"], b, valid, start, g,
                               tuple(accumulate(g, initial=start))))
    groups = defaultdict(list)
    for seq in calls.values():
        for c in seq:
            if c.valid and c.b and len(c.g) >= 3:
                groups[c.tag[:3], len(c.g)].append(c)
    links = 0
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and similar(a.g, b.g):
                a.disputed = b.disputed = True
                links += 1
    print(source, "dual links, rows", links,
          sum(c.disputed for seq in calls.values() for c in seq), "context", dict(context))
    return calls, {k: single(v) for k, v in owners.items()}


def single(items):
    x, = items
    return x


def similar(g, h):
    return len(g) == len(h) and all(abs(x-y) <= 2*MS for x, y in zip(g, h))


def reconcile(calls, original, tags):
    for tag in tags:
        for c in calls[tag]:
            peers = [o for o in original[tag] if abs(o.start - c.start) <= MS//10]
            if c.rec == "sw061b00":
                c.rec = single({o.rec for o in peers})
            if len(peers) == 1 and c.b != peers[0].b:
                raise ValueError(f"Inconsistent roles at {c.row}")
            if c.b and any(o.disputed for o in peers):
                c.disputed = True


def sensors(root, tag):
    year = 14 if tag in ("106a", "114b", "119b") else 16 if tag in (
        "103a", "115b", "133b", "134a") else 15
    period = (80 if tag in ("133b", "134a") else 100) * MS
    file = f"S06/sw{year}_{tag}prh{13 if period == 80*MS else 10}.mat"
    m = loadmat(checked(root, file), squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if m["fs"] * period != S:
        raise ValueError(file)
    motion = np.column_stack([m["p"], m["pitch"]])
    if tag in DEV:
        motion = motion[:(DEV[tag]-30) * S // period]
    day = date(2000+year, 1, 1) + timedelta(days=int(tag[:3])-1)
    return period, motion, day


@dataclass
class Trial:
    tag: str
    rec: str
    previous: int
    cue: int
    target: int
    x: list
    delay: float
    remaining: float
    estimates: list
    adjacent: bool
    linked: bool


def choose(group, i, period, motion, refs, other):
    """One attempt per wearer start. Never skip over a rejected onset."""
    p = group[i]
    if p.blocked:
        return "blocked B"
    if i+1 == len(group) or group[i+1].b:
        return "no following A"
    a = group[i+1]
    if a.blocked or len(a.g) < 2 or min(a.g[:2]) < 15*MS:
        return "invalid A"
    t = a.marks[2]
    if t - p.start > 20*S:
        return "old B"
    if ((i and group[i-1].start == p.start) or p.start == a.start
            or (i+2 < len(group) and group[i+2].start <= t)):
        return "tie or intervening"
    history = [q for q in group[:i+2] if q.start >= t-20*S]
    if any(q.blocked for q in history):
        return "blocked history"
    prior = [q for q in history if q.b]
    if any(q.marks[-1] >= t-100*MS for q in group[:i+1] if q.b):
        return "active B"
    if any(abs(m-h) <= 2*MS for q in group if q is not a
           for m in q.marks for h in a.marks[:3]):
        return "ambiguous A"
    if a.start-p.start <= S and similar(a.g[:2], p.g[:2]):
        return "echo"
    b = next((q for q in group[i+2:] if q.b), None)
    if b is None:
        return "missing"
    wait = b.start-t
    if wait <= 100*MS:
        return "early"
    if wait > 6*S:
        return "late"
    if b.blocked:
        return "blocked target"
    if any(abs(m-b.start) <= 2*MS for q in group if q is not b for m in q.marks):
        return "ambiguous target"
    left, now, end = (s//period for s in (t-2*S, t, b.start))
    if left < 0 or end >= len(motion) or not np.isfinite(motion[left:end+1]).all():
        return "sensor"
    # No later samples, target properties or completed A duration in the features.
    x = [(t-p.start)/S, (t-max(q.marks[-1] for q in prior))/S,
         (p.start-prior[-2].start)/S if len(prior) > 1 else 0, int(len(prior) == 1),
         len(p.marks), sum(p.g)/S, len(prior), len(history)-len(prior),
         a.g[0]/S, a.g[1]/S, *motion[now], *(motion[now]-motion[left])]
    estimates = [ending(r, a.g[:2]) for r in refs]
    peers = [q for q in other if q.b and len(a.g) >= 3 and similar(a.g, q.g)]
    linked = len(peers) == 1 and not peers[0].blocked
    return Trial(p.tag, p.rec, p.row, a.row, b.row, x, wait/S, sum(a.g[2:9])/S,
                 estimates, b is group[i+2], linked)


def trials(root, tags, refs, labels, details):
    original, _ = read_calls(root, tags, labels, original=True)
    calls, owners = read_calls(root, tags, labels)
    reconcile(calls, original, tags)
    total, selected = Counter(), []
    for tag in tags:
        seq = sorted(calls[tag], key=lambda c: (c.rec, c.start, c.row))
        other = [c for key in calls if key != tag and key[:3] == tag[:3] for c in calls[key]]
        period, motion, day = sensors(root, tag)
        counts = Counter(rows=len(seq), marks=sum(len(c.marks) for c in seq),
                         invalid=sum(not c.valid for c in seq), B=sum(c.b for c in seq))
        for _, group in groupby(seq, key=lambda c: c.rec):
            group = list(group)
            counts["records"] += 1
            for i, p in enumerate(group):
                if not p.b:
                    continue
                item = choose(group, i, period, motion, refs, other)
                if isinstance(item, str):
                    counts[item] += 1
                    if details:
                        print("exclude", tag, p.row, item)
                else:
                    counts["used"] += 1
                    selected.append(item)
        print(day, tag, dict(counts))
        total.update(counts)
    print("Total", dict(total))
    if len({r.target for r in selected}) != len(selected):
        raise ValueError("Reused B target")
    return selected, owners


def ridge(x, y, train, test):
    sd = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0)) / np.where(sd > 1e-12, sd, 1)
    z = np.column_stack([np.ones(len(x)), z])
    a = z[train]
    penalty = np.diag([0] + [.1*len(a)]*x.shape[1])
    return z[test] @ np.linalg.solve(a.T @ a + penalty, a.T @ y[train])


def predict(training, testing=None, owners=None):
    """Fit the history clock and the same clock for three offset responses."""
    data = training if testing is None else training + testing
    x = np.array([r.x for r in data])
    y = np.array([r.delay for r in data])
    offsets = np.array([[0., *r.estimates] for r in data])
    adjusted = y[:, None] - offsets
    if testing is not None:
        train = np.arange(len(data)) < len(training)
        return ridge(x, adjusted, train, ~train) + offsets[~train]
    group = np.array([r.tag if owners is None else owners[r.tag] for r in data])
    forecasts = offsets.copy()
    for key in np.unique(group):
        forecasts[group == key] += ridge(x, adjusted, group != key, group == key)
    return forecasts


def diagnostics(training, testing, ec1, forecasts):
    """Pre-replay challenges, chosen after seeing development scores."""
    data = training if testing is None else testing
    if not data:
        return
    w = weights(data)
    typical = np.median(ec1[:, 2])/S
    a = np.array([r.remaining for r in data])
    y = np.array([r.delay for r in data])
    pace = np.array([sum(r.x[8:10]) for r in data])
    print(f"A constant {typical*1000:.2f} ms, MAE constant {1000*w @ abs(a-typical):.5f}, "
          f"pace {1000*w @ abs(a-pace):.5f}, B before capped end {sum(y < a)}/{len(y)}")
    med = {tag: np.median([q.delay for q in training if q.tag != tag])
           for tag in {r.tag for r in data}}
    simple = np.array([[med[r.tag], med[r.tag] if r.x[3] else r.x[2]-r.x[0]] for r in data])
    correction = forecasts[:, 1]-forecasts[:, 0]
    cycle = np.column_stack([simple, simple[:, 1]+correction])
    print("B median, cycle, cycle with EC1 MAE", np.round(error(y, cycle, w), 5))
    available = np.array([not r.x[3] for r in data])
    subset = [r for r in data if not r.x[3]]
    if subset:
        print("No fallback", len(subset), "dates", len({r.tag for r in subset}),
              np.round(error(y[available], cycle[available], weights(subset)), 5))
    else:
        print("No fallback", 0)

    def hindsight(events):
        if events is not None:
            return [replace(r, estimates=[r.remaining]) for r in events]

    def plant(events):
        if events is not None:
            return [replace(r, delay=np.clip(r.delay+r.estimates[0]-typical, .1, 6))
                    for r in events]

    future = predict(hindsight(training), hindsight(testing))
    print("B history, with actual A (future information)", np.round(error(y, future, w), 5))
    demo = predict(plant(training), plant(testing))
    simulated = np.array([r.delay for r in plant(data)])
    print("Artificial waits, history and EC1", np.round(error(simulated, demo[:, :2], w), 5))


def weights(data):
    counts = Counter(r.tag for r in data)
    return np.array([1 / (len(counts)*counts[r.tag]) for r in data])


def error(y, forecasts, w):
    return 1000 * w @ np.abs(y[:, None] - forecasts.clip(.1, 6))


def best_strength(y, base, step, w):
    # Piecewise linear MAE. Check all kinks, including both clipping limits.
    active = step != 0
    targets = np.column_stack([np.full(len(y), .1), y, np.full(len(y), 6)])
    kinks = (targets[active] - base[active, None]) / step[active, None]
    powers = np.unique(np.r_[0., 1., kinks[(kinks > 0) & (kinks < 1)]])
    loss = error(y, base[:, None] + step[:, None]*powers, w)
    return powers[loss.argmin()], loss[0]-loss.min()


def rotations(data, y, base, step, w):
    rng = np.random.default_rng(6301)
    draws = 999
    shifted = np.empty((len(y), draws))
    groups = defaultdict(list)
    for i, r in enumerate(data):
        groups[r.tag, r.rec].append(i)
    for ix in groups.values():
        offsets = rng.integers(len(ix), size=draws)
        shifted[ix] = step[ix][(np.arange(len(ix))[:, None] - offsets) % len(ix)]
    actual = error(y, (base+step)[:, None], w)[0]
    null = error(y, base[:, None]+shifted, w)
    return int(np.sum(null <= actual+1e-8)), null.mean(), len(groups)


def report(data, forecasts, details):
    if not data:
        print("No scored returns")
        return
    w = weights(data)
    y = np.array([r.delay for r in data])
    ends = np.abs(np.array([r.remaining for r in data])[:, None] -
                  np.array([r.estimates for r in data])) * 1000
    base, step = forecasts[:, 0], forecasts[:, 1]-forecasts[:, 0]
    loss = np.abs(y[:, None]-forecasts.clip(.1, 6))*1000
    gain = loss[:, 0]-loss[:, 1]
    tags = np.array([r.tag for r in data])
    print("Tag n wins ties losses | B MAE history EC1 EC2 Pacific | saved | A MAE EC1 EC2 Pacific (ms)")
    for key in [*dict.fromkeys(tags), "equal"]:
        mask = tags == key if key != "equal" else np.ones(len(y), dtype=bool)
        good = gain[mask]
        q = w[mask]/w[mask].sum()
        print(key, len(good), np.sum(good > 1e-8), np.sum(abs(good) <= 1e-8),
              np.sum(good < -1e-8), np.round(q @ loss[mask], 4),
              f"{q @ good:+.5f}", np.round(q @ ends[mask], 4))
    draws, mean, groups = rotations(data, y, base, step, w)
    power, saved = best_strength(y, base, step, w)
    print(f"Rotations {draws}/999, tail {(draws+1)/1000:.3f}, mean MAE {mean:.5f}, records {groups}")
    print(f"Best strength {power:.6f} saves {saved:.5f} ms, full-step ceiling "
          f"{1000*w @ abs(base.clip(.1, 6)-forecasts[:, 1].clip(.1, 6)):.5f} ms")
    print(f"Pooled saving {gain.mean():+.5f} ms")
    for name, mask in (("lead >300 ms", y > .3), ("adjacent", [r.adjacent for r in data]),
                       ("linked", [r.linked for r in data])):
        subset = [r for r, keep in zip(data, mask) if keep]
        if subset:
            print(name, len(subset), "dates", len(set(tags[mask])),
                  np.round(error(y[mask], forecasts[mask], weights(subset)), 5))
        else:
            print(name, 0)
    if details:
        print("S19A rows (header=1), waits and errors in ms")
        print("tag previous A B observed history EC1 EC2 Pacific saving A-actual A-EC1 A-EC2 A-Pacific adjacent linked")
        for r, f, g in zip(data, forecasts, gain):
            values = [r.delay, *f.clip(.1, 6), g/1000, r.remaining, *r.estimates]
            print("case", r.tag, r.previous, r.cue, r.target,
                  *(f"{v*1000:.8f}" for v in values), int(r.adjacent), int(r.linked))


def synthetic():
    """Balanced artificial dates. The sum/difference of gaps alone has no linear signal."""
    ref = np.array([[u*MS, v*MS, (500 if u == v else 100)*MS]
                    for u in (100, 200) for v in (100, 200) for _ in range(31)])
    data = []
    for tag in DEV:
        for i in range(12):
            u = (100, 200)[i % 2]*MS
            v = (100, 200)[i//2 % 2]*MS
            e = ending(ref, (u, v))
            data.append(Trial(tag, tag, 3*i, 3*i+1, 3*i+2, [u/S, v/S], 1+e, e,
                              [e, .3, .3], True, False))
    f = predict(data)
    w = weights(data)
    y = np.array([r.delay for r in data])
    base, step = f[:, 0], f[:, 1]-f[:, 0]
    expected = np.array([200., 0., 200., 200.])
    np.testing.assert_allclose(error(y, f, w), expected, atol=1e-7)
    np.testing.assert_allclose(best_strength(y, base, step, w), [1., 200.], atol=1e-7)
    permuted, _, _ = rotations(data, y, base, step, w)
    for r in data:
        r.delay = 1.3
    flat = error(np.full(len(data), 1.3), predict(data), w)
    np.testing.assert_allclose(flat, [0., 200., 0., 0.], atol=1e-7)
    print("Synthetic B MAE (history, EC1, EC2, Pacific) planted", expected,
          "draws as good", permuted, "constant", flat.round(5))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--details", action="store_true", help="list all attempts, with S19A line numbers")
    cli.add_argument("--replay", action="store_true", help="include spent dates and the EC2 day")
    cli.add_argument("--synthetic", action="store_true", help="run only two artificial timing tests")
    args = cli.parse_args()
    if args.synthetic:
        synthetic()
        return
    refs, labels = references(args.root)
    print("Development")
    dev, owners = trials(args.root, DEV, refs, labels, args.details)
    development = predict(dev)
    report(dev, development, args.details)
    diagnostics(dev, None, refs[0], development)
    for key in [*DEV, "same wearer"]:
        subset = [r for r in dev if r.tag != key]
        pred = predict(subset, owners=owners if key == "same wearer" else None)
        mae = error(np.array([r.delay for r in subset]), pred, weights(subset))
        print("refit holding out" if key == "same wearer" else "refit deleting",
              key, np.round(mae, 5), f"{mae[0]-mae[1]:+.5f}")
    if args.replay:
        for tags in (SPENT, OTHER):
            print("Spent replay" if tags is SPENT else "EC2 context, descriptive only")
            test, _ = trials(args.root, tags, refs, labels, args.details)
            replay = predict(dev, test)
            report(test, replay, args.details)
            diagnostics(dev, test, refs[0], replay)


if __name__ == "__main__":
    main()
