"""Rebuild #892 on two piecewise clocks after #429. See own-return-steps.md."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from own_return_clock import PINS, Pair, Visit, compare, forecast, history

SEAM = {"078c": 163456, "091a": 64324}


def shifted(tag, view, april, march):
    t = view.time.copy()
    if april is not None:
        if tag == "091a":
            t[:SEAM[tag]] -= 2_011_470_000 - april
        elif tag == "091b":
            assert t[0] == 2_000_202_000
            t += april - t[0]
        elif tag == "078c":
            assert t[0] == 2_466_838_300
            t[SEAM[tag]:] += march
    return view._replace(time=t)


def rebuild(ref, native, april, march):
    rows, clean, excluded = [], [], Counter()
    for tags, base in native:
        views = [shifted(k, v, april, march) for k, v in zip(tags, base)]
        visits, left = [], []
        for tag, v in zip(tags, views):
            dives = list(ref["dives"](v, 10))
            past = history(v.time, v.depth, (u for _, u in dives))
            visits.append({u: Visit(tag, u, int(v.time[u]), int(v.time[1]-v.time[0]), past[u])
                           for _, u in dives})
            left.append({u: dives[max(0, n-1)][0] for n, (_, u) in enumerate(dives)})
        for now, idx in ref["pairs"](views, 10):
            result, loss = ref["case"](views, now, idx)
            if loss is None:
                excluded[result[3]] += 1
                continue
            visits_now = [table[i[1]] for table, i in zip(visits, idx)]
            hit = [ref["hit"](v, now, i)[0] for v, i in zip(views, idx)]
            row = Pair(tags[0][:3], *visits_now, *(int(v.time[h]) for v, h in zip(views, hit)))
            rows.append(row)
            omit = False
            if april is not None:
                for k, v, starts, visit, end in zip(tags, views, left, visits_now, hit):
                    seam = SEAM.get(k)
                    if seam is not None and starts[visit.row] < seam <= end:
                        print("spans", k, row.a.row, row.b.row, "after decision",
                              bool(now < v.time[seam]))
                        omit = True
            if not omit:
                clean.append(row)
    print("unresolved", dict(excluded))
    return rows, clean


def score(label, rows):
    common = []
    for g, a, b, ha, hb in rows:
        status, ps = forecast(a, b)
        key = a.row, b.row
        if ps:
            loss = tuple((p-int(ha < hb))**2 for p in ps)
            common.append((g, key, loss))
            if key == (141498, 124069):
                print("close B minus A (us)", hb-ha, "loss", *loss)
        else:
            print(status, g, *key)
    count = compare(rows)
    print(label, "resolved", len(rows), "wins", count.get("wins", 0), "same or longer",
          count.get("longer", 0)+count.get("equal", 0))
    groups = sorted({g for g, _, _ in common})
    for drop in ["none", *groups, (141498, 124069)]:
        keep = [loss for g, key, loss in common if drop not in (g, key)]
        arrival, own, swap = map(mean, zip(*keep))
        print("omit", drop, len(keep), "loss and gains",
              *(f"{x:.9f}" for x in (arrival, own, swap, arrival-own, swap-own)))


def main(data, reference):
    for name in ("first_down_dominica.py", "first-down.sha256"):
        if sha256((reference/name).read_bytes()).hexdigest() != PINS[name]:
            raise ValueError(name)
    ref = runpy.run_path(str(reference/"first_down_dominica.py"))
    native = [((a, b), [ref["view"](ref["read"](data, k), dt, False)
                        for k, dt in [(a, 0), (b, off)]])
              for a, b, off in ref["align"](data)]
    score("original", rebuild(ref, native, None, None)[0])
    for april in (2_000_240_000, 2_000_202_000):
        for march in (11_230_000, 9_000_000, 13_000_000, 17_000_000):
            print("April lag and March skip (us)", april, march)
            rows, clean = rebuild(ref, native, april, march)
            score("adjusted", rows)
            score("guarded", clean)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("reference", type=Path)
    args = parser.parse_args()
    main(args.data, args.reference)
