"""Recount the planned comparisons from the compact tables. NumPy only."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

SITES = ("JAX", "WIL", "VAC", "HAT")
RULES = ("current", "last", "three")
BANDS = ("early", "late", "next", "second", "third")


def read(folder, name):
    with (folder / (name+".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def evaluate(folder):
    c, z, a, l = [read(folder, n) for n in ("counts", "controls", "anchors", "losses")]
    assert (len(a), len(c), len(z)) == (24, 360, 72)
    pairs = sorted({r["pair"] for r in c}, key=lambda p: (SITES.index(p[:3]), int(p[3:])))
    assert len(pairs) == 12 and all(sum(k.startswith(s) for k in pairs) == 3 for s in SITES)
    assert len({(r["host"], r["rule"], r["band"]) for r in c}) == 360
    at = {r["host"]: set(map(int, r["samples"].split())) for r in a}
    lost = Counter((r["host"], r["rule"], r["band"]) for r in l)
    assert all(int(r["sample"]) in at[r["host"]] for r in l)
    assert all(lost[r["host"], r["rule"], r["band"]] == int(r["lost"]) for r in c)

    def table(data, key):
        v = np.zeros((12, 3), dtype=int)
        for r in data:
            v[pairs.index(r["pair"]), RULES.index(r["rule"])] += int(r[key])
        return v

    def total(data, key):
        return table(data, key).sum(axis=0)

    n, d = table(c, "n"), table(c, "lost")
    assert (n > 0).all() and (n == n[:, :1]).all()
    print("pair   common opportunities   current / last / three losses")
    for k, den, num in zip(pairs, n, d):
        print(k, den[0], *num)
    print("site")
    sites = d.reshape(4, 3, 3).sum(1)
    for k, den, num in zip(SITES, n.reshape(4, 3, 3).sum(1), sites):
        print(k, den[0], *num)
    for band in BANDS:
        b = [r for r in c if r["band"] == band]
        print(band, total(b, "n")[0], *total(b, "lost"))
    print("pooled common", n.sum(0)[0], *d.sum(0))
    print("unique common control peaks", sum(map(len, at.values())))
    print("unique common lost", *(len({(r["host"], r["sample"]) for r in l if r["rule"] == k})
                                 for k in RULES))
    for data, fields in [(c, ("all_n", "all_lost", "own_n", "own_lost", "new")),
                         (z, ("reference", "missing", "added", "control", "over"))]:
        for key in fields:
            print(key, *total(data, key))

    # All pairs together, each deletion in turn, then site-stratified resampling.
    draws = np.random.default_rng(4442).integers(3, size=(10000, 4, 3))
    m = np.stack([(draws == i).sum(axis=2) for i in range(3)], axis=2).reshape(-1, 12)
    weights = np.vstack([np.ones(12), 1-np.eye(12), m])
    common = 100*(weights @ d)/(weights @ n)
    full = 100*(weights @ table(c, "all_lost"))/(weights @ table(c, "all_n"))
    change = 100*(weights @ (table(z, "missing")+table(z, "added")))/(weights @ table(z, "reference"))

    def show(label, x):
        lo, hi = np.percentile(x[13:], [2.5, 97.5])
        print(f"{label} {x[0]:+.4f} pp, 95% [{lo:+.4f}, {hi:+.4f}], "
              f"delete [{min(x[1:13]):+.4f}, {max(x[1:13]):+.4f}]")

    for key, array in (("common", common), ("all current", full), ("clean changes", change)):
        print(key, "rates %", np.round(array[0], 4))
        show(key+" Three - Last", array[:, 2]-array[:, 1])
        show(key+" Three - Current", array[:, 2]-array[:, 0])
        if key == "common":
            show(key+" Last - Current", array[:, 1]-array[:, 0])
    q = weights[:13] @ d
    a, b, h = q.T
    tests = {"half": bool(np.all((b > 0) & (h*2 <= b))), "beats current": bool(np.all(h < a)),
             "sites": int((sites[:, 2] < sites[:, 1]).sum()) >= 3,
             "clean": bool(change[0, 2]-change[0, 1] <= 1),
             "shifted": bool(total(z, "control")[2]-total(z, "control")[0] <= 48)}
    print(tests)
    print("planned prediction", "met" if all(tests.values()) else "failed")
    print("more all-current losses than Current", bool(full[0, 2] > full[0, 0]))


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
