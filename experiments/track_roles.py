"""Evaluate the same coefficients for every choice of a complete local track."""
from collections import Counter, defaultdict
from math import fsum, log, log1p, prod
from pathlib import Path
import json
import runpy
import sys

home = Path(__file__).parent
records = runpy.run_path(str(home / "track_input.py"))
model = runpy.run_path(str(home / "track_fit.py"))
sigmoid = model["sigmoid"]


def center(values, weights, target):
    """Match the total forecast mass of B alone to the baseline."""
    p = target / fsum(weights)
    assert 0 < p < 1
    base = log(p) - log1p(-p)
    lo, hi = base - max(values), base - min(values)
    for _ in range(52):
        mid = (lo + hi) / 2
        q = [sigmoid(x + mid) for x in values]
        if fsum(w*x for w,x in zip(weights,q)) < target:
            lo = mid
        else:
            hi = mid
    assert abs(fsum(w*x for w,x in zip(weights,q)) - target) < 2e-13
    return q


def issue(fits, prefix, errors, step):
    state = model["history"](prefix)
    single, baseline, coarse, initial = [], [], [], []
    surv = 1.
    for j, _, _, size in model["groups"](step):
        def logit(kind):
            x = model["features"](prefix, errors, kind, j, state)
            return model["logit"](fits[kind], x)
        after = surv * (1 - sigmoid(logit("hazard")))**size
        single.append((surv - after) * (1 - sigmoid(logit("mixed"))))
        surv = after
        initial.append(sigmoid(logit("initial")))
        baseline.append(sigmoid(logit("enhanced")))
        coarse.append(logit("coarse"))
    target = fsum(w*p for w,p in zip(single,baseline))
    return initial, baseline, center(coarse, single, target)


def evaluate(fits, episodes, step):
    c = Counter(n=0, mixed=0, last=0, quick=0, switches=0, single=0,
                direction=0, touch_mixed=0, all_switches=0)
    gains = []
    for seq in episodes:
        prefix, errors = [], []
        for i, (t,r) in enumerate(seq):
            prefix.append((t,r))
            initial, base, test = issue(fits, prefix, errors, step)
            c["n"] += 1
            if i+1 == len(seq):
                c["last"] += 1
                continue
            u, y = seq[i+1]
            j = model["age"](u-t)
            errors.append(model["transition"](r, y, initial[j]))
            pure_switch = 3 not in (r, y) and r != y
            c["all_switches"] += int(pure_switch)
            if u-t <= 5:
                c["quick"] += 1
                c["touch_mixed"] += int(3 in (r, y))
                if pure_switch:
                    c["switches"] += 1
                    c["direction"] += 1 if y == 2 else -1
            if y == 3:
                c["mixed"] += 1
                continue
            c["single"] += 1
            a, b = test[j], base[j]
            gains.append(log(a/b if y == 2 else (1-a)/(1-b)))
    assert c["n"] == c["last"] + c["mixed"] + c["single"]
    return dict(c, gain=fsum(gains))


def date_summary(days):
    def pack(k, keep):
        return fsum(days[d][k] / days[d]["n"] for d in keep) / len(keep)
    keys = ("original","min","mean","max")
    return dict(average={k:pack(k,days) for k in keys},
                omit={d:{k:pack(k,days.keys()-{d}) for k in keys} for d in days} if len(days)>1 else {})


def rapid(blocks):
    """Separate ranges for pure switches and their signed imbalance."""
    result = {}
    for key in ("quick", "switches", "direction", "touch_mixed", "all_switches"):
        rows = [[r[key] for r in variants] for day, variants in blocks]
        result[key] = dict(original=sum(r[0] for r in rows),
                           min=sum(map(min, rows)), max=sum(map(max, rows)),
                           mean=fsum(sum(r) / len(r) for r in rows))
    return result


def aggregate(blocks):
    # days and strata.daily hold sums, prior to dividing by issue counts.
    days = defaultdict(Counter)
    parts = defaultdict(lambda:defaultdict(Counter))
    counts = Counter()
    for day,rows in blocks:
        n, = {r["n"] for r in rows}
        score = [r["gain"] for r in rows]
        x = dict(n=n, original=score[0], min=min(score), max=max(score), mean=fsum(score)/len(score))
        days[day].update(x)
        parts[len(rows)][day].update(x)
        counts.update({k:v for k,v in rows[0].items() if k != "gain"})
    totals = date_summary(days)
    terms = {}
    for size, by in parts.items():
        term = {}
        for k in totals["average"]:
            term[k] = fsum(by[d][k]/days[d]["n"] for d in list(by))/len(days)
        terms[size] = dict(sections=sum(len(rows)==size for d,rows in blocks),
                           contribution=term, within=date_summary(by), daily=dict(by))
    for k,value in totals["average"].items():
        assert abs(fsum(t["contribution"][k] for t in terms.values()) - value) < 1e-12
    return dict(choices=prod(len(rows) for d,rows in blocks), counts=counts,
                days=dict(days), strata=terms, **totals)


def evaluate_panel(fits, items, step):
    blocks = []
    for day, seq, choices in items:
        rows = [evaluate(fits, records["episodes"](seq, who, step), step) for who in choices]
        blocks.append((day, rows))
    result = aggregate(blocks)
    result["rapid"] = rapid(blocks)
    for k, part in result["strata"].items():
        part["rapid"] = rapid([(d, rows) for d, rows in blocks if len(rows) == k])
    return result


def run(data):
    panels = records["sections"](data)
    for step in (1,2):
        train = [(d, ep) for d,seq,c in panels["dev"] for ep in records["episodes"](seq,c[0],step)]
        fits = model["train"](train, step)
        for tag in ("later","alt"):
            result = evaluate_panel(fits, panels[tag], step)
            print(json.dumps(dict(width=100*step, panel=tag, **result), allow_nan=False), flush=True)


def test():
    q = center([3., 1., -2.], [.3, .04, .2], .32)
    assert q[0] > q[1] > q[2]
    assert abs(fsum(x*y for x,y in zip(q, [.3, .04, .2])) - .32) < 1e-12
    a = [("a",[dict(n=4,gain=2.),dict(n=4,gain=-1.)]),
         ("b",[dict(n=2,gain=1.)]), ("a",[dict(n=1,gain=1.)])]
    z = aggregate(a)
    assert z["choices"] == 2 and z["average"]["min"] == .25
    assert z["omit"]["b"]["min"] == 0.
    a = dict(quick=2, switches=1, direction=-1, touch_mixed=1, all_switches=2)
    b = dict(a, direction=1)
    assert rapid([("x", [a, b])])["direction"] == dict(original=-1, min=-1, max=1, mean=0.)
    print("Fixed mass and exact range checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) != 2:
        raise SystemExit("Pass --test or the root of the data directory")
    else:
        run(sys.argv[1])
