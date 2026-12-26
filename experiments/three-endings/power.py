"""Noiseless activation probabilities and paired-trace conditional calibrations."""
from collections import Counter, defaultdict
from itertools import product

import numpy as np

from check import direct
from guard import S
from motion import Study


RUNS = 1024


def ideal(study):
    n = np.bincount(study.group)
    assert .3*.0001**2/183 > 1e-13 and len(study.records) <= 183
    print("Ideal group triple counts", *n)
    for q in (1., .5):
        off = (1-q)**(3*n)
        hits = 0.
        for active in product((False, True), repeat=len(n)):
            if sum(active) >= 5:
                hits += np.prod(np.where(active, 1-off, off))
        print("Noiseless q, five active groups, full criterion", q, hits,
              hits if study.structure else 0.)


def interval(k):
    z = 1.959963984540054
    p = k/RUNS
    w = z*np.sqrt(p*(1-p)/RUNS + z*z/(4*RUNS**2))
    return " ".join(f"{(p+z*z/(2*RUNS)+s*w)/(1+z*z/RUNS):.5f}" for s in (-1, 1))


def simulation(study, calls, y):
    ideal(study)
    n = len(study.records)
    rng = np.random.default_rng(3383)
    ids = np.empty((RUNS, n, 3), int)
    rand = np.empty((RUNS, 3, n, 3))
    for i in range(RUNS):
        shifts = rng.integers(0, 3, size=len(study.groups))
        ids[i] = np.array([np.roll(np.arange(3), k) for k in shifts])[study.group]
        rand[i] = rng.random((3, n, 3))
    print("Simulations", RUNS, "unique assignments", len(np.unique(ids, axis=0)))
    leader = study.days[np.argmax(study.den)]
    retain = np.array([x.date != leader for x in study.first])
    small = Study(calls, [r for r, b in zip(study.records, retain) if b]) if retain.any() else None
    print("Drop largest date", leader, "triples left", retain.sum())
    if not small:
        print("Omission has empty support")
    def field(f):
        return np.array([[f(calls[i]) for i in row] for row in study.ids])
    d = field(lambda a: a.d/S)
    p = field(lambda a: a.p/S)
    prefix = field(lambda a: a.prefix)
    scale = np.minimum(1., d/1.5)[..., None]
    nominal = direct(3+d, 2.)
    results = defaultdict(Counter)
    batch = 32
    for i in range(0, RUNS, batch):
        sl = slice(i, i+batch)
        base = y[np.arange(n)[None, :, None], ids[sl]]
        use = rand[sl, 0, :, :, None] < .5
        widths = 1+2*rand[sl, 1]
        offsets = .30*rand[sl, 2]-.15
        varied = direct(3+d+offsets, widths)

        def add(name, result):
            results[name].update({k: int(v.sum()) for k, v in zip(("positive", "post", "full"), result)})
            results[name]["trials"] += len(result[0])

        def run(name, amount, side=0, clipping=True, omit=False):
            sample = base.copy()
            new = base[..., side, :] - amount
            sample[..., side, :] = np.maximum(0., new) if clipping else new
            add(name, study.score(sample)[0])
            if omit and small:
                add(name+"-drop", small.score(sample[:, retain])[0])

        run("unchanged", 0., omit=True)
        for b in (.1, .3, .7):
            run(f"random-{b}-all", b*varied)
            run(f"random-{b}-half", b*use*varied, omit=b == .3)
        run("fixed-2", .3*nominal)
        run("fixed-3", .3*direct(3+d, 3.))
        run("unclipped", .3*use*varied, clipping=False)
        for rival, h in (("onset", direct(3., widths)), ("late", direct(3.35, widths)),
                         ("pace", direct(3+p, 2.)), ("prefix", direct(3+prefix, 2.))):
            run(rival+"-up", np.log(2)*scale*h)
            run(rival+"-down", np.log(2)*(1-scale)*h)
        run("reverse", .3*nominal, side=1)

    print("Condition | positive (Wilson) | post positive (Wilson) | full (Wilson) | failed")
    for name, row in results.items():
        assert row["trials"] == RUNS
        cols = [f"{row[k]} {interval(row[k])}" for k in ("positive", "post", "full")]
        print(name, *cols, RUNS-row["full"], sep=" | ")
