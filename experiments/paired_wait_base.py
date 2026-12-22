"""Training conventions and date-matched unpaired exclusions for the #469 note."""
from collections import Counter
from math import fsum
from pathlib import Path
from random import Random
from statistics import median
import json
import runpy
import sys

base = runpy.run_path(str(Path(__file__).with_name("paired_wait.py")))


def load(root):
    calls = base["annotations"](root)
    known = {c.line: c for rows in calls.values() for c in rows}
    days, paired, links = {}, set(), []
    for day, a, b, _ in base["PAIRS"]:
        rows, side, _ = base["panel"](calls[a], calls[b],
                                      {t: base["pressure"](root, t) for t in (a, b)})
        days[day] = rows
        paired.update(side)
        graph = base["graph"](calls[a], calls[b])
        for i in sorted(side):
            if side[i] == 0:
                x = known[i]
                y = base["match"](graph, x, x.marks[-1]+base["Q"])
                assert side[y.line] == 1
                links.append((x.marks, y.marks))
    assert len(links) == 39 and len(paired) == 78
    check = dict(equal_count=sum(len(x) == len(y) for x, y in links),
                 max_onset_ms=max(abs(x[0]-y[0]) for x, y in links)*1000/base["S"],
                 max_first_gap_ms=max(abs(x[1]-x[0]-y[1]+y[0]) for x, y in links)*1000/base["S"])
    return days, paired, check


def score(days, weights, ridge=1., restore=False):
    results = []
    for held, test in days.items():
        rows = [r for d, v in days.items() if d != held for r in v]
        train = [r for r in rows if weights[r.origin]]
        mass = [2*weights[r.origin] for r in train]
        if restore:
            factor = 2*len(rows)/fsum(mass)
            mass = [v*factor for v in mass]
        models = [base["fit"](train, width, ridge, mass) for width in (6, 9)]
        s = fsum(v[4] for v in base["predict"](test, models))
        results.append(s/len({r.origin for r in test}))
    return fsum(results)/len(results)


def bases(days, paired):
    for name in ("decision", "wait", "date", "mirror", "ridge_half", "ridge_twice"):
        ridge = {"ridge_half": .5, "ridge_twice": 2.}.get(name, 1.)
        w = {}
        for rows in days.values():
            sizes = Counter(r.origin for r in rows)
            for i, size in sizes.items():
                w[i] = dict(wait=1/size, date=1/len(rows), mirror=1/len(sizes)).get(name, 1.)
        # For each fold the base is scaled to its original total tick count.
        original = score(days, w, ridge, restore=True)
        half = {i: v*(.5 if i in paired else 1.) for i, v in w.items()}
        restored = score(days, half, ridge, restore=True)
        losses = []
        for held, test in days.items():
            train = [r for d, v in days.items() if d != held for r in v]
            factor = 2*len(train)/fsum(w[r.origin] for r in train)
            mass = [factor*half[r.origin] for r in train]
            models = [base["fit"](train, width, ridge, mass) for width in (6, 9)]
            losses.append(fsum(v[4] for v in base["predict"](test, models))
                          / len({r.origin for r in test}))
        yield dict(base=name, original=original, paired=fsum(losses)/len(losses),
                   paired_scaled=restored)


def by_date(days, weights):
    out = {}
    for rows in days.values():
        scale = len(rows)/fsum(weights[r.origin] for r in rows)
        out.update((r.origin, weights[r.origin]*scale) for r in rows)
    return out


def draw(days, paired, number):
    rng = Random("unpaired-by-date/" + str(number))
    weights = {}
    for rows in days.values():
        ids = {r.origin for r in rows}
        count = len(ids & paired)
        assert count % 2 == 0
        drop = set(rng.sample(sorted(ids - paired), count//2))
        weights.update((i, float(i not in drop)) for i in ids)
    assert len(weights) == 337 and sum(weights.values()) == 298
    return dict(draw=number, ordinary=score(days, weights),
                restored=score(days, by_date(days, weights)))


def summary(path):
    data = [json.loads(line) for line in path.read_text().splitlines()]
    assert [z["draw"] for z in data] == list(range(1000))
    for key in ("ordinary", "restored"):
        ref = data[0][key]
        values = [z[key] for z in data[1:]]
        print(json.dumps(dict(mode=key, paired=ref, median=median(values),
                              negative=sum(v < 0 for v in values),
                              at_or_below=sum(v <= ref for v in values))))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if len(sys.argv) == 3 and sys.argv[1] == "summary":
        summary(Path(sys.argv[2]))
    else:
        days, paired, check = load(Path(sys.argv[1]))
        if len(sys.argv) == 2:
            print(json.dumps(check))
            for result in bases(days, paired):
                print(json.dumps(result), flush=True)
        elif len(sys.argv) == 4:
            for n in range(int(sys.argv[2]), int(sys.argv[3])):
                if n:
                    result = draw(days, paired, n)
                else:
                    weights = {r.origin: .5 if r.origin in paired else 1.
                               for rows in days.values() for r in rows}
                    result = dict(draw=0, ordinary=score(days, weights),
                                  restored=score(days, by_date(days, weights)))
                print(json.dumps(result), flush=True)
        else:
            raise SystemExit("Pass DATA [start stop] or summary FILE")
