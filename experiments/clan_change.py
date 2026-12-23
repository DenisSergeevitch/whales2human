"""T-1026. Does moving away from the local rhythm precede more tag motion?"""

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clan_pause as cp


def pairs(root, views, labels, details):
    events = cp.events(root, views, labels, details)
    calls, bad = cp.calls(root, views, labels)
    role = {i: int(r["Whale"]) for i, r in cp.rows(root, "retag.csv")}
    by_id, by_rec = {}, defaultdict(list)
    for c in calls:
        by_id[c.row] = c
        by_rec[c.tag, c.rec].append(c)

    def prior(c):
        group = by_rec[c.tag, c.rec]
        prev = sorted([q for q in group if role[q.row] == role[c.row]
                       and c.marks[3]-12*cp.S <= q.start < c.start], key=lambda q: q.start)
        if not prev:
            return "no_prior"
        a = prev[-1]
        if len(prev) > 1 and prev[-2].start == a.start:
            return "tied"
        why = cp.screen(a, group, bad)
        if isinstance(why, str):
            return "prior_"+why
        if a.marks[3] >= c.start or any(c.start <= z <= c.marks[3] for z in a.marks):
            return "overlap"
        return a

    flow, result = Counter(), []
    for e in events:
        c = by_id[e.line]
        a = prior(c)
        if isinstance(a, str):
            if details:
                print("unpaired", e.tag, e.line, a)
            flow[a] += 1
            continue
        flow["paired"] += 1
        age = (c.marks[3]-a.start)/cp.S
        result.append((e, a, age, role[e.line]))
    print("from", len(events), dict(flow))
    return result


def features(data, ref):
    current = np.array([e.gaps for e, *_ in data])
    previous = np.array([a.gaps[:3] for _, a, *_ in data])/cp.S
    tags = np.array([e.tag for e, *_ in data])
    sim = cp.similarities(np.vstack([previous, current]), ref)
    second = cp.membership(ref)
    old, new = np.split(cp.support(sim, second), 2)
    raw = np.column_stack([sim[:, j, 1].mean(axis=1) for j in (~second, second)])
    for p in (old, new):
        p[tags == cp.EC2] = 1-p[tags == cp.EC2]
    distance = np.linalg.norm(np.log(previous/current), axis=1)
    X = np.column_stack(([e.history for e, *_ in data], new[:, 0], np.log(previous),
                         old[:, 1], [age for _, _, age, _ in data], distance))
    y = np.array([e.y for e, *_ in data])
    return X, y, tags, old[:, 1], new[:, 1], np.stack(np.split(raw, 2), axis=1)


def rotate(group, w, residual, step, actual):
    rng = np.random.default_rng(8101)
    draws, mean, movable = np.zeros(999), 0., 0
    for key in np.unique(group):
        j = group == key
        v, r = step[j], residual[j]
        if np.ptp(v):
            movable += len(v)
        gain = [w[j] @ (r**2-(r-np.roll(v, k))**2) for k in range(len(v))]
        mean += np.mean(gain)
        draws += rng.choice(gain, len(draws))
    print("movable, exact mean, actual minus mean, draws >= actual",
          movable, mean, actual-mean, sum(draws >= actual-1e-14))


def score(data, variables, views, two, details):
    X, y, tags, prev, now, raw = variables
    panel = np.isin(tags, views)
    if not panel.any():
        print("no pairs", views)
        return
    h = cp.predict(X, y, tags, panel)
    rows = [r for r in data if r[0].tag in views]
    group = np.array([f"{e.tag}/{e.rec}/{role}" for e, _, _, role in rows])
    t, obs, p, q = tags[panel], y[panel], prev[panel], now[panel]
    step = cp.STEP*(p-q)
    gain = (obs-h)**2-(obs-h-step)**2
    linked = np.array([e.line in two and a.row in two for e, a, *_ in rows])
    forecasts = np.column_stack((X[panel, 0], h, h+step, h-step, h+cp.STEP*(.5-q)))
    if details:
        print("pair tag current prior p4_prior p4_current y H update saving")
        for i, (e, a, *_rest) in enumerate(rows):
            print("pair", e.tag, e.line, a.row, p[i], q[i], obs[i], h[i], h[i]+step[i], gain[i])

    print("tag n REC roles less more wins ties repeat H update reverse fixed0.5 saving",
          "cross_away cross_back cross_linked")
    days = [tag for tag in views if tag in t]
    daily = []
    for tag in days+["panel"]:
        j = t == tag if tag != "panel" else np.ones(len(t), dtype=bool)
        w = cp.weights(t[j])
        losses = w @ (obs[j, None]-forecasts[j])**2
        crossed = j & ((p >= .5) != (q >= .5))
        print(tag, sum(j), len({r.rsplit("/", 1)[0] for r in group[j]}), len(set(group[j])),
              sum(p[j] > q[j]), sum(p[j] < q[j]), sum(gain[j] > 0), sum(gain[j] == 0),
              *losses, w @ gain[j], sum(crossed & (p > q)), sum(crossed & (p < q)),
              sum(crossed & linked))
        if tag != "panel":
            daily.append(w @ gain[j])
    w = cp.weights(t)
    print("updated repeat", w @ (obs-X[panel, 0]-step)**2,
          "median and max absolute score change", np.median(abs(p-q)), max(abs(p-q)))
    print("distinct calls", len({i for e, a, *_ in rows for i in (e.line, a.row)}))
    if len(t) > 1 and step.any():
        k = np.argmax(abs(step))
        e, a, *_ = rows[k]
        keep = np.arange(len(t)) != k
        print("largest change", a.row, e.line, "share squared", step[k]**2/(step @ step),
              "raw EC1 EC2 prior then current", *raw[panel][k].ravel(),
              "saving without pair", cp.weights(t[keep]) @ gain[keep])
    rotate(group, w, obs-h, step, w @ gain)
    cross, size = w @ ((obs-h)*(p-q)), w @ (p-q)**2
    print("residual product, best nonnegative saving", cross, max(0, cross)**2/size if size else 0)
    if len(days) > 1:
        omit = (sum(daily)-np.array(daily))/(len(days)-1)
        boot = np.random.default_rng(8101).choice(daily, (10000, len(days))).mean(axis=1)
        print("omit date", min(omit), max(omit), "95% date bootstrap", *np.quantile(boot, [.025, .975]))
    else:
        rec = np.array([e.rec for e, *_ in rows])
        if len(set(rec)) > 1:
            omit = [gain[rec != r].mean() for r in set(rec)]
            print("omit section", min(omit), max(omit))
    largest = max(cp.EARLY, key=lambda tag: sum(tags == tag))
    keep = panel & (tags != largest)
    other = cp.predict(X, y, tags, keep, omit=largest)
    residual = y[keep]-other
    print("without", largest, cp.weights(tags[keep]) @ (
        residual**2-(residual-cp.STEP*(prev[keep]-now[keep]))**2))

    trend = X[panel, 0]-X[panel, 1]
    for label, j in [("away", p > q), ("toward", p < q),
                     ("cross away", (p >= .5) & (q < .5)),
                     ("cross back", (p < .5) & (q >= .5)),
                     ("no prior trend", step*trend <= 0),
                     ("both linked", linked)]:
        print(label, sum(j), len(set(t[j])), "wins", sum(gain[j] > 0),
              "saving", cp.weights(t[j]) @ gain[j] if j.any() else "NA")
        if label == "both linked":
            for tag in np.unique(t[j]):
                flag = j & (t == tag)
                print("linked", tag, sum(flag), gain[flag].mean())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--all", action="store_true")
    args = cli.parse_args()
    ref, labels = cp.catalogue(args.root)
    panels = [cp.EARLY, cp.LATE, [cp.EC2]] if args.all else [cp.EARLY]
    data = [row for views in panels for row in pairs(args.root, views, labels, args.details)]
    variables = features(data, ref)
    _, _, two = cp.linked(args.root, set(variables[2]))
    for views in panels:
        score(data, variables, views, two, args.details)


if __name__ == "__main__":
    main()
