"""Separate changed targets, repeat flags and fits on the same B minutes."""
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from one import NARROW, WIDE, fixed, point, load, f, PAIR, ROOT


def gain(s, keys):
    return mean(mean(v["G"] for i, v in s.items() if i in keys and v["pair"] == p) for p in PAIR)


def delta(left, right):
    """First minus second, zero incremental saving for a skipped forecast."""
    a, b = [f.evaluate(p, rotation=False) for p in (left, right)]
    shared = a.keys() & b.keys()
    assert all(a[k]["y"] == b[k]["y"] and a[k]["b"] == b[k]["b"] for k in shared)
    moved = {k for k in shared if a[k]["x"] != b[k]["x"]}
    only_a, only_b = a.keys()-shared, b.keys()-shared
    n = {p: len({k for table in (a, b) for k, r in table.items() if r["pair"] == p}) for p in PAIR}

    def term(k):
        p = (a[k] if k in a else b[k])["pair"]
        return (a.get(k, {}).get("G", 0)-b.get(k, {}).get("G", 0))/n[p]/len(n)

    terms = [sum(map(term, part)) for part in (only_a, only_b, moved, shared-moved)]
    check = mean((sum(r["G"] for r in a.values() if r["pair"] == p)
                  - sum(r["G"] for r in b.values() if r["pair"] == p))/n[p] for p in PAIR)
    assert abs(sum(terms)-check) < 1e-10
    fit = [f.evaluate(p, subset=shared, rotation=False) for p in (left, right)]
    assert all(s.keys() == shared for s in fit)
    return dict(shared=len(shared), left=len(only_a), right=len(only_b), flipped=len(moved),
                left_only=terms[0], right_only=terms[1], flip=terms[2], same=terms[3],
                total=check, common_L=gain(a, shared), common_R=gain(b, shared),
                refit_L=gain(fit[0], shared), refit_R=gain(fit[1], shared))


def show(rows):
    for k in rows[0]:
        vals = [r[k] for r in rows]
        print(k, *(f"{v:.9f}" if k not in ("shared","left","right","flipped") else v
                   for v in (min(vals), max(vals))))
    print("left higher on intersection, fixed / retrained",
          *(sum(r[k+"_L"] > r[k+"_R"]+1e-10 for r in rows) for k in ("common", "refit")))


def run(tags):
    narrow = fixed(tags, NARROW, rotate=False)
    shifts = {k: point(tags, k*1000, rotate=False) for k in range(-101, -33)}
    others = lambda p: {r.key: r for r in p.rows if r.pair != "259"}
    assert all(others(narrow) == others(p) for p in shifts.values())
    rows = {k: delta(narrow, p) for k, p in shifts.items()}
    for label, keys in [("all", range(-101, -33)), ("below", range(-101, -54)),
                        ("at", [-54]), ("above", range(-53, -33))]:
        print("primary minus point", label, len(keys))
        show([rows[k] for k in keys])
    print("primary minus wide")
    show([delta(narrow, fixed(tags, WIDE, rotate=False))])
    for a, b in [(-54000, -54001), (-53999, -54000), (-53999, -54001)]:
        print("point minus point ms", a, b)
        show([delta(point(tags, a, rotate=False), point(tags, b, rotate=False))])


if __name__ == "__main__":
    run(load(Path(sys.argv[1]), ROOT))
