"""Post-score joint shuffles with shared endpoints and more restrictive cells."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def check(panel, extra):
    rng = np.random.default_rng(4095)
    results = defaultdict(list)
    n_edges = donors = 0
    for (date, tag), (rows, edges) in sorted(panel.items()):
        cells = defaultdict(list)
        keys = []
        for i, row in enumerate(rows):
            key = (int(row.time//60), row.n, extra.get(row.line))
            keys.append(key)
            cells[key].append(i)
        use = []
        for i, j in edges:
            a, b = keys[i], keys[j]
            if a[0] != b[0]:
                continue
            if (len(cells[a]) >= 3 if a == b else max(len(cells[a]), len(cells[b])) >= 2):
                use.append((i,j))
        if not use:
            continue
        n_edges += len(use)
        original = np.array([r.ipi for r in rows])
        draws = np.tile(original, (5000, 1))
        for key in sorted({keys[k] for pair in use for k in pair}):
            ix = cells[key]
            if len(ix) >= 2:
                donors += len(ix)
                order = rng.random((4999,len(ix))).argsort(axis=1)
                draws[1:,ix] = original[ix][order]
        x, y = zip(*use)
        results[date].append(np.abs(draws[:,x]-draws[:,y]).mean(axis=1))
    trial = np.mean([np.mean(values, axis=0) for values in results.values()], axis=0)
    print("extra constraints", bool(extra), "edges donors dates", n_edges, donors, len(results))
    print("observed draw_mean <=observed", "%.9f %.9f" % (trial[0], trial[1:].mean()),
          np.sum(trial[1:] <= trial[0] + 1e-14), "of 4999")


def disjoint(panel):
    keep = {a.line for _,_,_,a,b,x,y in score.eligible(panel, set())}
    for key, (rows, edges) in panel.items():
        selected = []
        for i,j in edges:
            if rows[i].line in keep and (not selected or i > selected[-1][1]):
                selected.append((i,j))
        yield key, (rows, selected)


if __name__ == "__main__":
    panel = score.roster.build(*sys.argv[1:])
    extra = {}
    with open(sys.argv[1], encoding="utf-8-sig") as src:
        for i, r in enumerate(csv.DictReader(src),2):
            valid = sum(2 <= score.roster.number(r[f"IPI{k}"]) <= 9
                        for k in range(1,min(40,int(float(r["nClicks"])))+1))
            extra[i] = (r["guy_coda_type"], valid)
    check(panel, {})
    check(panel, extra)
    score.report("disjoint", dict(disjoint(panel)), set())
    score.report("drop two largest", {k:v for k,v in panel.items()
                 if k[0] not in {"2014-04-16","2014-04-29"}}, set())
