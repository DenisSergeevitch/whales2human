import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


s = module("stable", "4c70ddac0130ae502012e769fa32c54840845d096a062f215543e7d112cfb61d")
labels = index(
    "decisions.csv", "42b62ce693707a4fa57bc169dad157447312f6acb6849683758b0c4390d4bd43"
)
tilts = index(
    "tilts.csv", "0ca596154dc99b459938bbad3167e38e8910067aa5306f90eecb2e97e2b68d02"
)


def rawsets(r):
    b = g.group(mod, g.marks(root, r, "B"))
    for key, orientation in [("raw_old", (18.2, 170)), ("raw_new", (24.2, 178))]:
        a = g.group(mod, g.marks(root, r, "A", orientation))
        q = g.pairs(mod, a, b)
        assert str(min(q, default="")) == tilts[r["start_utc"]][key]
        yield key, a, b, q


from collections import Counter
from itertools import product


def near(vals, x):
    v = np.sort(np.asarray(list(vals)))
    return np.searchsorted(v, x - 2000) < np.searchsorted(v, x + 2000, side="right")


def count(a, b, h):
    x, y = np.array(h).T
    return int((near(a, x) & near(b, y)).sum())


def best(scores):
    if not scores:
        return 0, "-"
    k = min(scores, key=lambda k: (-scores[k], k))
    return scores[k], "%s:%s" % k


def edges(q):
    return {key[j : j + 2]: pair[j // 2] for key, pair in q.items() for j in [0, 2]}


def output(name, records):
    with (Path(sys.argv[2]) / name).open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


examples = {
    "2019-10-30T11:05:27Z": [49, 94],
    "2019-10-30T11:07:27Z": [-221, 30, 52, 78],
    "2019-10-31T10:07:27Z": [-26, 132],
    "2019-11-05T18:46:27Z": [511, 750],
    "2019-11-05T18:47:27Z": [512, 665],
}
cross = []
summary = []
for r in g.cases(root):
    t = r["start_utc"]
    a, b, orig = original(r)
    rawtimes = [g.marks(root, r, k)[0] for k in "AB"]
    info = dict(utc=t, A=r["A"], m=r["minute"], B=r["B"], original=int(bool(orig)))
    for name, aa, bb, q in rawsets(r):
        ee = edges(q)
        delays = [s.lag(v) / 1000 for k, v in sorted(ee.items())]
        info[name] = int(bool(q))
        info[name + "_ms"] = " ".join("%.4f" % x for x in delays)
        info[name + "_close"] = ""
        if t in examples:
            print(
                t,
                name,
                "reference",
                examples[t],
                "our lags",
                [round(x, 2) for x in delays],
                "near",
                sum(any(abs(x - y) <= 15 for x in delays) for y in examples[t]),
            )
        if not orig:
            continue
        close = 0
        for j, h in enumerate(orig[min(orig)]):
            n = count(*rawtimes, h)
            scores = {
                (x, y): count(aa[0][x], bb[0][y], h) for x, y in product(aa[0], bb[0])
            }
            ng, kg = best(scores)
            hits = {
                k: len(s.hits(h, z))
                for k, z in ee.items()
                if abs(s.lag(z) - s.lag(h)) <= 15000
            }
            close += bool(hits)
            nq, kq = best(hits)
            assert len(h) >= n >= ng >= nq
            stage = (
                "mark"
                if n < 12
                else "group"
                if ng < 12
                else "selection"
                if nq < 12
                else "retained"
            )
            cause = stage
            if stage == "selection":
                # Post-score breakdown. Only pairs with enough coverage can retain the link.
                cause = "no_passing_peak"
                passed = {
                    (x, y): g.fast_peak(sorted(aa[0][x]), sorted(bb[0][y]), 12, mod)
                    for (x, y), v in scores.items()
                    if v >= 12
                }
                if any(passed.values()):
                    cause = "other_lag_or_hits"
                if any(
                    z and abs(s.lag(z) - s.lag(h)) <= 15000 and len(s.hits(h, z)) >= 12
                    for z in passed.values()
                ):
                    cause = "outside_quartet"
            cross.append(
                dict(
                    utc=t,
                    vertical=name,
                    link=j + 1,
                    original_pair="%s:%s" % min(orig)[2 * j : 2 * j + 2],
                    ms=s.lag(h) / 1000,
                    n=len(h),
                    redetected=n,
                    grouped=ng,
                    best_group=kg,
                    linked=nq,
                    best_edge=kq,
                    stage=stage,
                    detail=cause,
                )
            )
        info[name + "_close"] = close
    summary.append(info)
output("crosswalk.csv", cross)
output("exchange.csv", summary)
print(
    "vertical date links pairs redetected mark_loss group_loss selection_loss retained shared gained delays_both_one_none"
)
for key in ("raw_old", "raw_new"):
    for date in [""] + sorted(set(r["utc"][:10] for r in summary)):
        v = [r for r in cross if r["vertical"] == key and r["utc"].startswith(date)]
        d = [r for r in summary if r["utc"].startswith(date)]
        c = Counter(r["stage"] for r in v)
        h = Counter(r[key + "_close"] for r in d if r[key] and r["original"])
        print(
            key,
            date or "all",
            len(v),
            sum(r["n"] for r in v),
            sum(r["redetected"] for r in v),
            *[c[k] for k in ("mark", "group", "selection", "retained")],
            sum(h.values()),
            sum(r[key] for r in d if not r["original"]),
            h[2],
            h[1],
            h[0],
        )
assert len(summary) == 228 and len(cross) == 572

for key in ("raw_old", "raw_new"):
    print(
        key, sorted(Counter(r["detail"] for r in cross if r["vertical"] == key).items())
    )
