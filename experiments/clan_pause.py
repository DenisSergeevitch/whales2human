"""T-1026. Does click four favor the local clan and precede quieter tag motion?"""

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from itertools import combinations
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # also under python -I
from local_turn import MS, S, VIEWS, disputed, parse, rows, similar
import pair_range

EARLY = "106a 114b 119b 061b 078a 085a 090b".split()
LATE = "091b 097a 100b 115b 133b 134a".split()
EC2 = "103a"
STEP = log(1.25)


def catalogue(root):
    ref, labels = [], {}
    for line, r in rows(root, "S01/DominicaCodas.csv"):
        day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        key = r["codaNUM2018"]
        if line > 4931:
            labels[key] = (day, r["Clan"], r["Unit"])
            continue
        if day.year > 2012 or int(key) != line-1:
            raise ValueError("Check historical boundary")
        g = [float(r[f"ICI{k}"]) for k in (1, 2, 3)]
        if int(r["nClicks"]) >= 4 and min(g) >= .015:
            ref.append((r["Unit"], day, r["Clan"], g))
    return tuple(map(np.asarray, zip(*ref))), labels


def similarities(gaps, ref):
    """One column per unit. Give each of its contributing dates the same weight."""
    unit, day, _, g = ref
    result = []
    for u in np.unique(unit):
        i = unit == u
        _, idx, counts = np.unique(day[i], return_inverse=True, return_counts=True)
        w = 1 / (len(counts)*counts[idx])
        a, b = np.log(gaps), np.log(g[i])
        result.append([np.exp(-cdist(a[:, :k], b[:, :k], "sqeuclidean") / .08) @ w
                       for k in (2, 3)])
    return np.array(result).transpose(2, 0, 1)


def support(sim, second):
    """EC1 share after two and three gaps, in that order."""
    a = sim[:, ~second].mean(axis=1) + .0001
    b = sim[:, second].mean(axis=1) + .0001
    return a/(a+b)


def membership(ref):
    unit, _, clan, _ = ref
    return np.array([clan[unit == u][0] == "EC2" for u in np.unique(unit)])


def acoustic_check(ref):
    unit, day, clan, g = ref
    print("reference", len(g), "of 4930,", len(set(day)), "dates")
    scores = defaultdict(list)
    for u in np.unique(unit):
        test = unit == u
        train = ~np.isin(day, day[test])
        other = tuple(x[train] for x in ref)
        local, = set(clan[test])
        p = support(similarities(g[test], other), membership(other))
        error = (p if local == "EC2" else 1-p)**2
        mse = np.mean([error[day[test] == d].mean(axis=0) for d in np.unique(day[test])], axis=0)
        scores[local].append(mse)
        print("omitted", local, u, sum(test), len(set(day[test])), *mse)
    for key, mses in scores.items():
        print(key, "historical error at click 3 and 4", *np.mean(mses, axis=0))


def calls(root, views, labels):
    """T-366 credit check. Do not infer a focal flag for the blank 133b column."""
    days = {t[:3] for t in views}
    old = [parse(i, r, True) for i, r in rows(root, "S01/sperm-whale-dialogues.csv")
           if r["REC"][2:5] in days]
    blocked = disputed(old)
    by_tag, current, counts = defaultdict(list), [], Counter()
    for c in old:
        by_tag[c.tag].append(c)
    for i, r in rows(root, "retag.csv"):
        if r["Tag"][2:5] not in days:
            continue
        c = parse(i, r, False)
        current.append(c)
        if c.tag not in views:
            continue
        if key := labels.get(r["codaNUM2018"]):
            day, clan, unit = key
            if (day.strftime("%j") != c.tag[:3] or day.year != int(r["Date"][-4:])
                    or (clan == "EC2") != (c.tag == EC2) or unit != r["Unit"]):
                raise ValueError(f"Check context at S19A row {i}")
            counts[clan] += 1
        else:
            counts["no_key"] += 1
    print("catalogue links", dict(counts))
    bad = disputed(current)
    selected = []
    for c in current:
        if c.tag not in views:
            continue
        matches = [q for q in by_tag[c.tag] if abs(q.start-c.start) <= MS//10]
        if c.rec == "sw061b00":
            rec, = {q.rec for q in matches}
            c = replace(c, rec=rec)
        if (not c.valid or any(q.row in blocked for q in matches)
                or (len(matches) == 1 and c.b != matches[0].b)):
            bad.add(c.row)
        selected.append(c)
    return selected, bad


def sensors(root, tag):
    year = 14 if tag in EARLY[:3] else 15 if tag in EARLY[3:]+LATE[:3] else 16
    suffix = 13 if tag in ("133b", "134a") else 10
    name = f"S06/sw{year}_{tag}prh{suffix}.mat"
    hashes = {key: h for manifest in ("inputs.sha256", "recipient-pace.sha256")
              for h, key in map(str.split, (HERE/manifest).read_text().splitlines())}
    with (root/name).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Check version of {name}")
        stream.seek(0)
        m = loadmat(stream, variable_names=["A", "fs", "p", "pitch"], squeeze_me=True)
    fs = float(m["fs"])
    if fs not in (10, 12.5):
        raise ValueError(f"{tag} sampling rate")
    stop = int(fs*(VIEWS[tag]-30)) if VIEWS.get(tag) else None
    return fs, np.column_stack((m["A"], m["p"], m["pitch"]))[:stop]


def activity(a, fs):
    delta = np.diff(a[:, :3], axis=0)
    return log(max(1e-6, fs*np.sqrt(np.mean(np.sum(delta**2, axis=1)))))


@dataclass
class Event:
    tag: str
    rec: str
    line: int
    gaps: tuple
    history: list
    y: float


def screen(c, group, bad):
    if c.row in bad:
        return "credit_or_invalid"
    if c.b:
        return "wearer"
    if len(c.gaps) < 3 or min(c.gaps[:3]) < 15*MS:
        return "short_or_tight"
    t = c.marks[3]
    if any(c.start <= q.start <= t for q in group if q != c):
        return "other_start"
    before = [q for q in group if q.start < c.start]
    past = [q for q in before if q.start >= t-12*S]
    if any(q.row in bad for q in past):
        return "history"
    if any(abs(z-y) <= 2*MS for q in before for z in q.marks if z <= t for y in c.marks[:4]):
        return "collision"
    if any(q.start >= c.start-S and len(q.gaps) >= 3 and q.marks[3] <= t
           and similar(q.gaps[:3], c.gaps[:3]) for q in before):
        return "copy"
    if any(t-S//2 <= z <= t for q in before if q.b for z in q.marks):
        return "recent_B"
    return past


def measure(c, past, fs, sensor):
    # Time zero is sample zero. k precedes or equals A4, l follows or equals A4.
    tick = round(S/fs)
    k, remainder = divmod(c.marks[3], tick)
    n = int(fs*2)
    l = k + int(remainder > 0)
    if (k < 6*n or l+2*n >= len(sensor)
            or not np.isfinite(sensor[k-6*n:l+2*n+1]).all()):
        return None
    h = [activity(sensor[k-end*n:k-start*n+1], fs)
         for start, end in ((0, 1), (1, 2), (2, 3), (3, 6))]
    h.extend(sensor[k, 3:])
    for steps in (n, 3*n):
        h.extend(sensor[k, 3:]-sensor[k-steps, 3:])
    for b in (False, True):
        ages = [(c.marks[3]-q.start)/S for q in past if q.b == b]
        h.extend([len(ages), min(ages, default=12)])
    g = tuple(z/S for z in c.gaps[:3])
    h.extend([*np.log(g), sum(g)])
    return Event(c.tag, c.rec, c.row, g, h, activity(sensor[l+n:l+2*n+1], fs))


def events(root, views, labels, details):
    groups = defaultdict(list)
    selected_calls, bad = calls(root, views, labels)
    for c in selected_calls:
        groups[c.tag].append(c)
    selected, total = [], Counter()
    for tag in views:
        group = groups[tag]
        flow = Counter()
        series = None
        last = -4*S
        # Compare all onsets on the recorder for spacing, within REC for histories.
        by_rec = defaultdict(list)
        for q in group:
            by_rec[q.rec].append(q)
        for c in sorted(group, key=lambda q: (q.marks[min(3, len(q.gaps))], q.row)):
            why = screen(c, by_rec[c.rec], bad)
            if not isinstance(why, str):
                if c.marks[3] < last+4*S:
                    why = "spacing"
                else:
                    if series is None:
                        series = sensors(root, tag)
                    e = measure(c, why, *series)
                    if e is None:
                        why = "coverage"
                    else:
                        last = c.marks[3]
                        selected.append(e)
                        why = "used"
            flow[why] += 1
            if details and why != "used":
                print("exclude", tag, c.row, why)
        flow.update(rows=len(group), marks=sum(len(q.marks) for q in group), sections=len(by_rec))
        print(tag, "flow", dict(flow))
        total.update(flow)
    print("total", dict(total))
    return selected


def weights(tags):
    sizes = Counter(tags)
    return np.array([1/(len(sizes)*sizes[t]) for t in tags])


def predict(X, y, tags, panel, omit=None, names=None):
    """Leave out the entire test day. Later days never enter a fit."""
    pred = np.full(len(tags), np.nan)
    for tag in np.unique(tags[panel]):
        test = tags == tag
        train = np.isin(tags, EARLY) & ~test & (tags != omit)
        if names:
            train &= np.array([names[t] != names[tag] for t in tags])
        w = weights(tags[train])
        mu = w @ X[train]
        sd = np.sqrt(w @ ((X[train]-mu)**2))
        z = (X-mu)/np.where(sd > 1e-10, sd, 1)
        base = w @ y[train]
        Z = z[train]
        beta = np.linalg.solve(Z.T @ (w[:, None]*Z) + .1*np.eye(Z.shape[1]),
                               Z.T @ (w*(y[train]-base)))
        pred[test] = base + z[test] @ beta
    return pred[panel]


def linked(root, tags):
    """Count corroborating views, never a second outcome. Use T-297 as released."""
    days = {t[:3] for t in tags}
    old = [r for r in pair_range.read(root) if r["tag"][:3] in days]
    pairs, _, marks = pair_range.link(old)
    links, _ = pair_range.direct(pairs, marks)
    directed = Counter(l["rb"] if l["s"] == 1 else l["ra"]
                       for group in links.values() for l in group)
    names, verified, two = {}, set(), set()
    for i, r in rows(root, "retag.csv"):
        tag = r["Tag"][2:]
        if tag not in tags:
            continue
        if r["Focal"] == "1.0":
            if names.setdefault(tag, r["Name"]) != r["Name"]:
                raise ValueError("Multiple wearer labels")
        elif r["Focal"] == "0.0" and int(r["nClicks"]) >= 4:
            c = parse(i, r, False)
            match = [a for a in old if a["tag"] == tag and not a["wearer"]
                     and abs(a["t"]*S-c.start) <= MS/10
                     and similar(tuple(round(g*S) for g in a["gaps"][:3]), c.gaps[:3])]
            if len(match) == 1:
                verified.add(i)
                if directed[match[0]["row"]] == 1:
                    two.add(i)
    return names, verified, two


def score(root, data, p, sim, mask, views, details):
    tags = np.array([e.tag for e in data])
    panel = np.isin(tags, views)
    X = np.column_stack(([e.history for e in data], p[:, 0]))
    y = np.array([e.y for e in data])
    pred = predict(X, y, tags, panel)
    t, Y, a = tags[panel], y[panel], X[panel]
    rows = [e for e in data if e.tag in views]
    rec = np.array([e.rec for e in rows])
    x = p[panel, 1]-p[panel, 0]
    loss = (Y-pred)**2
    adj = pred - STEP*x
    delta = loss-(Y-adj)**2
    w = weights(t)
    if details:
        print("case tag line p3 p4 y H update saving")
        for i, (e, pair) in enumerate(zip(rows, p[panel])):
            print("case", e.tag, e.line, *pair, Y[i], pred[i], adj[i], delta[i])
    print("tag n sections x+ wins ties repeat H update reverse saving")
    days = [tag for tag in views if tag in t]
    means = []
    for tag in days:
        j = t == tag
        means.append(delta[j].mean())
        print(tag, sum(j), len(set(rec[j])), sum(x[j] > 0), sum(delta[j] > 0),
              sum(delta[j] == 0), *((q[j]-Y[j]) @ (q[j]-Y[j])/sum(j)
              for q in (a[:, 0], pred, adj, pred+STEP*x)), means[-1])
    print("panel", len(t), "sections", len(set(rec)), "wins ties losses",
          sum(delta > 0), sum(delta == 0), sum(delta < 0))
    print("repeat H update reverse", *(w @ (Y-q)**2 for q in (a[:, 0], pred, adj, pred+STEP*x)))
    print("saving", w @ delta, "percent", 100*(w @ delta)/(w @ loss),
          "pooled", delta.mean())
    # Gain(k) = 2*k*E[x*(H-y)] - k^2*E[x^2] for H-k*x.
    cross = w @ (x*(pred-Y))
    k = max(0, cross/(w @ x**2)) if w @ x**2 else 0
    print("E[x(H-y)], E[x^2]", cross, w @ x**2)
    print("best nonnegative k, saving, percent", k, k*cross, 100*k*cross/(w @ loss))
    if len(days) > 1:
        omit = max(days, key=lambda d: sum(t == d))
        loo = (sum(means)-np.array(means))/(len(means)-1)
        boot = np.random.default_rng(8101).choice(means, (10000, len(days))).mean(axis=1)
        print("drop day", min(loo), max(loo), "date bootstrap", *np.quantile(boot, [.025, .975]))
        print("drop largest test date", omit, loo[days.index(omit)])
    elif len(set(rec)) > 1:
        loo = [delta[rec != r].mean() for r in set(rec)]
        print("drop section", min(loo), max(loo))
    omit = max(EARLY, key=lambda d: sum(tags == d))
    j = panel & (tags != omit)
    h = predict(X, y, tags, j, omit)
    v = p[j, 1]-p[j, 0]
    print("refit without", omit, weights(tags[j]) @ ((h-y[j])**2-(h-STEP*v-y[j])**2))
    for label, j in (("not already quieter", a[:, 0] >= a[:, 1]), ("10 Hz", t != "134a")):
        if j.any():
            print(label, sum(j), len(set(t[j])), weights(t[j]) @ delta[j])

    # Every cycle, including zero, has equal chance. Each section stays on one tag.
    rng = np.random.default_rng(8101)
    draws, exact, movable = np.zeros(999), 0., 0
    for r in np.unique(rec):
        j = rec == r
        movable += sum(j) if sum(j) > 1 else 0
        moves = np.array([w[j] @ (loss[j]-(Y[j]-pred[j]+STEP*np.roll(x[j], k))**2)
                          for k in range(sum(j))])
        exact += moves.mean()
        draws += rng.choice(moves, size=len(draws))
    print("movable, mean shift, actual minus mean, draws >= actual", movable, exact,
          w @ delta-exact, sum(draws >= w @ delta-1e-14))

    # Replace the two EC2 units. Keep H and the test-day sign fixed.
    decoys, scaled = [], []
    for pair in combinations(range(len(mask)), 2):
        alt = np.isin(np.arange(len(mask)), pair)
        if np.array_equal(alt, mask):
            continue
        q = support(sim[panel], alt)
        z = (q[:, 1]-q[:, 0])*np.where(t == EC2, -1, 1)
        decoys.append(w @ (loss-(Y-pred+STEP*z)**2))
        z *= np.sqrt((w @ x**2)/(w @ z**2))
        scaled.append(w @ (loss-(Y-pred+STEP*z)**2))
    print("alternative pairs at least as good", sum(v >= w @ delta-1e-14 for v in decoys),
          "of", len(decoys), "equal RMS", sum(v >= w @ delta-1e-14 for v in scaled))

    # The following diagnostics were planned after seeing the development loss.
    centered = x.copy()
    for r in np.unique(rec):
        centered[rec == r] -= x[rec == r].mean()
    cross = w @ (centered*(pred-Y))
    ss = w @ centered**2
    print("centered saving, ceiling", 2*STEP*cross-STEP**2*ss, max(0, cross)**2/ss if ss else 0)
    names, verified, two = linked(root, set(tags))
    h = predict(X, y, tags, panel, names=names)
    print("hold out wearer", w @ (Y-h)**2, w @ (Y-h+STEP*x)**2)
    for check, ids in [("S01 match", verified), ("second tag", two)]:
        j = np.array([e.line in ids for e in rows])
        if j.any():
            print(check, sum(j), "saving", weights(t[j]) @ delta[j])
            for day in np.unique(t[j]):
                keep = j & (t == day)
                print(check, day, sum(keep), loss[keep].mean(), (loss-delta)[keep].mean())
            if details and check == "second tag":
                print("linked rows", *(e.line for e in rows if e.line in two))
        else:
            print(check, 0)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--reference", action="store_true", help="only the historical check")
    cli.add_argument("--all", action="store_true", help="also run the later EC1 and EC2 checks")
    args = cli.parse_args()
    ref, labels = catalogue(args.root)
    acoustic_check(ref)
    if args.reference:
        return
    dev = events(args.root, EARLY, labels, args.details)
    for views in ([EARLY, LATE, [EC2]] if args.all else [EARLY]):
        data = dev if views == EARLY else dev + events(args.root, views, labels, args.details)
        sim = similarities([e.gaps for e in data], ref)
        mask = membership(ref)
        p = support(sim, mask)
        flip = np.array([e.tag == EC2 for e in data])
        p[flip] = 1-p[flip]
        score(args.root, data, p, sim, mask, views, args.details)


if __name__ == "__main__":
    main()
