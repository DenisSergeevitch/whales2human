"""Cross-extraction agreement on exact click pairs in a fixed panel."""

import csv
import hashlib
import importlib.util
import sys
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])
code = root / "regroup.py"
if (
    hashlib.sha256(code.read_bytes()).hexdigest()
    != "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
):
    raise ValueError(code)
spec = importlib.util.spec_from_file_location("regroup", code)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
mod = g.original(root)


def table(name, digest):
    g.checked(root / name, digest)
    with (root / name).open() as f:
        rows = list(csv.DictReader(f))
    indexed = {v["utc"]: v for v in rows}
    assert len(indexed) == len(rows)
    return indexed


def thresholds(tails):
    days = sorted({x[:10] for x in tails})
    mids = {}
    for day in days:
        rs = [
            r for t, r in tails.items() if t[:10] == day and r["echo_ratio"] and r["direct_ratio"]
        ]
        if rs:
            mids[day] = (
                sum(median(float(r[k + "_ratio"]) for r in rs) for k in ("echo", "direct")) / 2
            )
    assert len(mids) == 9  # complete ERA5 coverage in T-3246
    return {d: median(mids[k] for k in mids if k != d) for d in days}


def hits(x, y):
    """Indices in original matched list x with a unique greedy mate in y."""
    i = j = 0
    keep = set()
    while i < len(x) and j < len(y):
        a, b = x[i][0] - y[j][0], x[i][1] - y[j][1]
        if abs(a) <= 2000 and abs(b) <= 2000:
            keep.add(i)
            i += 1
            j += 1
        elif (a if abs(a) > 2000 else b) < 0:
            i += 1
        else:
            j += 1
    return keep


def lag(series):
    return median(a - b for a, b in series)


def associate(reference, observed, control):
    if control == "swap":
        observed = tuple(
            [(x[0], y[1]) for x, y in zip(s, t)] for s, t in zip(observed, observed[::-1])
        )
    med = [lag(s) for s in observed]
    if control in (10, -10):
        observed = tuple(
            sorted(
                ((x + control * mod.US) % mod.MIN, (y + control * mod.US) % mod.MIN) for x, y in s
            )
            for s in observed
        )
    ok = []
    for perm in [(0, 1), (1, 0)]:
        if any(abs(lag(s) - med[j]) > 15000 for s, j in zip(reference, perm)):
            continue
        common = [hits(s, observed[j]) for s, j in zip(reference, perm)]
        if min(map(len, common)) >= 12:
            ok.append((common, perm))
    return ok[0] if len(ok) == 1 else None


def compare(reference, old, new, control=0):
    if not (reference and old and new):
        return [0, 0, 0, 0, 0, "", ""]
    one, two = [associate(reference, x, control) for x in (old, new)]
    if one is None or two is None:
        return [0, 0, 0, 0, 0, "", ""]
    first, second = [[s[i] for i in sorted(a & b)] for a, b, s in zip(one[0], two[0], reference)]
    shared = mod.shared(first, second)
    passed = min(len(first), len(second)) >= 12 and shared >= 3
    return [1, len(first), len(second), shared, int(passed), one[1][0], two[1][0]]


def synthetic():
    rng = np.random.default_rng(3063)
    left, right = {}, {}
    for j, offset in enumerate((80000, -30000)):
        ts = [
            int(t + 10_000_000 * i)
            for i in range(6)
            for t in np.sort(rng.choice(8_000_000, 6, replace=False) + 1_000_000)
        ]
        left[j] = {t: (60 * j, 0) for t in ts}
        right[j] = {t - offset: (60 * j, 0) for t in ts}
    a, b = mod.active(left, 0), mod.active(right, 0)
    q = g.pairs(mod, a, b)
    key = min(q)
    train = q[key]
    early = mod.quartets(a, b, True)
    assert key == min(early) and mod.late(key, early[key], a, b)
    u, v = map(mod.split_bins, train)
    assert mod.contrast(u, v) and mod.cones(key, u, v, a, b)["cone10"]
    assert abs(lag(train[0]) - lag(train[1])) == 110000
    assert compare(train, train, train)[4] and not any(
        compare(train, train, train, k)[4] for k in [10, -10, "swap"]
    )
    assert hits([(0, 0)], [(2000, -2000)]) == {0}
    assert hits([(0, 0)], [(2001, 0)]) == set()
    assert hits([(0, 0), (1, 1)], [(1, 1)]) == {0}
    print("synthetic two-path observations: pass with clear tail flag, three controls rejected")


def picked(q):
    return q[min(q)] if q else None


def run():
    synthetic()
    tails = table("minutes.csv", "9546f68095c0495cad92f721739698684199f4ccd8d9b234bf908ac5b6313dc8")
    tilts = table("tilts.csv", "0ca596154dc99b459938bbad3167e38e8910067aa5306f90eecb2e97e2b68d02")
    cut = thresholds(tails)
    rows = []
    a, b = [mod.load(root, k)[2] for k in [mod.A, mod.B]]
    for r in g.cases(root):
        t = r["start_utc"]
        original = g.pairs(
            mod, mod.active(a[r["A"]], g.offset(r, "A")), mod.active(b[r["B"]], g.offset(r, "B"))
        )
        assert str(min(original, default="")) == r["group"]
        raw_b = g.group(mod, g.marks(root, r, "B"))
        raw = [
            g.pairs(mod, g.group(mod, g.marks(root, r, "A", orient)), raw_b)
            for orient in [(18.2, 170), (24.2, 178)]
        ]
        for key, z in zip(("raw_old", "raw_new"), raw):
            assert str(min(z, default="")) == tilts[t][key]
        s = tails[t]
        assert int(s["raw"]) == bool(raw[0])
        if raw[0]:
            for lab, link in zip(("first", "second"), picked(raw[0])):
                assert len(link) == int(s[lab + "_marks"])
        complete = bool(s["first_ratio"] and s["second_ratio"])
        clear = complete and max(float(s[k + "_ratio"]) for k in ("first", "second")) <= cut[t[:10]]
        full = r["triple10"] == "True"
        bounded = full and abs(float(r["d_ms"])) <= 2 * 280 / 1.5 + 10
        trains = list(map(picked, [original, *raw]))
        uq, n1, n2, bins, agree, old, new = compare(*trains)
        base = bool(bounded and agree)
        accepted = base and clear
        neg = [int(bounded and clear and compare(*trains, control=k)[4]) for k in [10, -10, "swap"]]
        rows.append(
            dict(
                utc=t,
                A=r["A"],
                m=r["minute"],
                B=r["B"],
                original=int(bool(original)),
                triple10=int(full),
                bounded=int(bounded),
                all_three=int(all(trains)),
                unique_map=uq,
                match1=n1,
                match2=n2,
                bins=bins,
                agreement=agree,
                old_first=old,
                new_first=new,
                pre_veto=int(base),
                tail_clear=int(clear) if complete else "",
                accepted=int(accepted),
                depth=int(accepted and r["order"] == "True"),
                plus=neg[0],
                minus=neg[1],
                swap=neg[2],
                example=s["priority"] == "1" or s["anomaly"] == "1",
            )
        )
    with Path(sys.argv[2]).open("w", newline="") as f:
        out = csv.DictWriter(f, rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    keys = "original triple10 bounded all_three unique_map agreement pre_veto accepted depth plus minus swap".split()
    print("date n", *keys)
    days = sorted({r["utc"][:10] for r in rows})
    ratios = []
    total = sum(r["accepted"] for r in rows)
    for day in ["all", *days]:
        batch = [r for r in rows if day == "all" or r["utc"][:10] == day]
        print(day, len(batch), *[sum(r[k] for r in batch) for k in keys])
        if day != "all":
            ratios.append((total - sum(r["accepted"] for r in batch)) / (len(rows) - len(batch)))
    for label in ["agreement", "pre_veto", "accepted", "depth"]:
        kept = [r for r in rows if r[label]]
        print(
            label,
            "minutes, recording pairs, dates",
            len(kept),
            len({(r["A"], r["B"]) for r in kept}),
            len({r["utc"][:10] for r in kept}),
        )
    print("omission rate range", round(min(ratios), 5), round(max(ratios), 5))
    print("examples: utc, triple10, agreement, clear, accepted")
    for r in rows:
        if r["example"]:
            print(*(r[k] for k in ("utc", "triple10", "agreement", "tail_clear", "accepted")))


if __name__ == "__main__":
    run()
