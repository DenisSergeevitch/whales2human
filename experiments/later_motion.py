"""T-276. Transfer of the fixed #18 forecast. Run with a data directory."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

FILES = {n: h for h, n in (s.split() for s in
         Path(__file__).with_name("later-motion.sha256").read_text().splitlines())}
TRAIN = dict(zip("106a 114b 119a 061b 078a 085a 090a".split(),
                 (30655, 23390, 33470, 26830, 35600, 34260, None)))
TEST = "091a 097a 100b 115b 133b 134a".split()
BUMP = np.log(1.25)


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(name)
    return path


class Call(NamedTuple):
    line: int
    wearer: bool
    times: tuple
    gaps: tuple


def calls(root):
    result = defaultdict(list)
    with checked(root, "sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            gaps = tuple(Decimal(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
            assert all(g > 0 for g in gaps) and int(r["Whale"]) >= 1
            times = tuple(accumulate(gaps, initial=Decimal(r["TsTo"])))
            result[r["REC"][2:6]].append(Call(i, r["Whale"] == "1", times, gaps[:4]))
    return result


def same(a, b):
    return len(b.gaps) == 4 and max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) <= Decimal(".002")


def openings(group, counts):
    previous = []
    last = -12
    counts["clicks"] = sum(len(c.times) for c in group)
    counts["wearer"] = sum(c.wearer for c in group)
    counts["short"] = sum(not c.wearer and len(c.times) < 5 for c in group)
    for c in sorted((c for c in group if len(c.times) >= 5),
                    key=lambda c: (c.times[4], c.line)):
        a, b = c.times[0], c.times[4]
        previous.append(c)
        if c.wearer:
            continue
        if any(abs(t-u) <= Decimal(".005") for other in group if c != other
               for t in other.times if a-1 <= t <= b for u in c.times[:5]):
            counts["conflict"] += 1
        elif any(abs(d.times[0]-a) <= 1 and same(c, d) for d in previous[:-1]):
            counts["copy"] += 1
        elif b-last < 12:
            counts["close"] += 1
        else:
            last = b
            yield c, [sum(d.wearer == w and a-21 <= d.times[0] < a-1
                          for d in group) for w in (True, False)]


class Event(NamedTuple):
    tag: str
    line: int
    fast: bool
    unique: bool
    deep: bool
    features: list
    target: float


def windows(tag, all_calls, root, grid=False):
    name, = [n for n in FILES if n[5:9] == tag]
    data = loadmat(checked(root, name), squeeze_me=True,
                   variable_names=["A", "fs", "p", "pitch"])
    fs = Decimal(str(data["fs"]))
    assert data["A"].shape == (len(data["p"]), 3)
    assert data["pitch"].shape == data["p"].shape
    if grid:
        assert fs == Decimal("12.5")
        ids = np.arange(0, len(data["p"])*4, 5)//4
        for k in ["A", "p", "pitch"]:
            data[k] = data[k][ids]
        fs = Decimal(10)

    def offset(s):
        return int(Decimal(s)*fs+Decimal(".5"))

    stop = int((TRAIN[tag]-30)*fs) if TRAIN.get(tag) else len(data["p"])
    x = np.column_stack((np.linalg.norm(data["A"], axis=1),
                         data["p"], data["pitch"]))[:stop]
    other = [c for k in all_calls if k != tag and k[:3] == tag[:3]
             for c in all_calls[k] if c.wearer]
    count = Counter()
    for c, hist in openings(all_calls[tag], count):
        a, b = int(c.times[0]*fs), int(c.times[4]*fs)
        variants = []
        for shift in (0, -offset(.5), offset(.5)):
            i, j = a+shift, b+shift
            p, q, r, s = (i-offset(t) for t in (21, 11, 6, 1))
            if p < 0 or j+offset(11) > len(x):
                break
            sd = [x[p:q, 0].std(), x[q:s, 0].std(),
                  x[j+offset(1):j+offset(11), 0].std()]
            pose = [*x[q:r, 1:].mean(axis=0), *x[r:s, 1:].mean(axis=0)]
            if min(sd) <= 0 or not np.isfinite(sd+pose).all():
                break
            variants.append(Event(tag, c.line, sum(c.gaps) < Decimal(".5"),
                                  not any(same(c, d) for d in other), x[i, 1] > 5,
                                  [*np.log(sd[:2]), *pose, *hist], np.log(sd[2])))
        if len(variants) == 3:
            count["kept"] += 1
            yield variants
        else:
            count["missing"] += 1
    print(tag, fs, len(all_calls[tag]), dict(count))


def predict(train, test):
    x = np.array([e.features for e in train])
    y = np.array([e.target for e in train])
    def transform(z):
        return (z-x.mean(0))/x.std(0)
    z = transform(x)
    coef = np.linalg.solve(z.T@z + 10*np.eye(z.shape[1]), z.T@(y-y.mean()))
    return y.mean() + transform(np.array([e.features for e in test]))@coef


def scores(rows, forecast, name, details=False):
    if not rows:
        print(name, "empty")
        return
    actual = np.array([e.target for e in rows])
    fast = np.array([e.fast for e in rows])
    errors = actual-forecast
    base, fixed = errors**2, (errors-BUMP*fast)**2
    if details:
        for e, y, b, f in zip(rows, forecast, base, fixed):
            print("row", e.tag, e.line, int(e.fast), int(e.unique), int(e.deep),
                  int(e.features[1] > e.features[0]), y, e.target, b-f)
    by_date, all_dates = [], []
    for k in dict.fromkeys(e.tag for e in rows):
        day = np.array([e.tag == k for e in rows])
        chosen = day & fast
        all_dates.append([base[day].mean(), fixed[day].mean()])
        if not chosen.any():
            print(name, k, day.sum(), "no fast")
            continue
        residual = errors[day]
        gains = 2*BUMP*residual-BUMP**2
        flags = fast[day]
        null = np.mean([gains[np.roll(flags, j)].mean()
                        for j in range(1, len(flags))] or [gains.mean()])
        by_date.append([base[chosen].mean(), fixed[chosen].mean(), null])
        print(name, k, day.sum(), chosen.sum(), (base[chosen] > fixed[chosen]).sum(),
              *np.round(by_date[-1], 7))
    print(name, "all", *np.round(np.mean(all_dates, axis=0), 8))
    if not by_date:
        return
    b, f, null = np.array(by_date).T
    gain = b-f
    drops = [np.delete(gain, i).mean() for i in range(len(gain))] if len(gain)>1 else []
    print(name, "fast", fast.sum(), "wins", (base > fixed).sum(),
          *np.round([b.mean(), f.mean(), gain.mean(), null.mean()], 8),
          "drop", min(drops, default=None), max(drops, default=None))


def audit(root, rows, pred, path, by_tag=False):
    """Keep the original forecasts. Check role labels only after scoring."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        raise ValueError("Expected S19A retagged CSV")

    def key(r):
        if by_tag:
            return r["REC"][:6], int(r["nClicks"])
        times = tuple(round(Decimal(r[k])*1000000)
                      for k in ("TsTo", "ICI1", "ICI2", "ICI3", "ICI4"))
        return r["REC"], int(r["nClicks"]), times

    matches = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"][2:] in TEST and int(r["nClicks"]) >= 5:
                matches[key(r)].append((line, r))
    with checked(root, "sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        original = dict(enumerate(csv.DictReader(f), 2))
    supported = []
    counts = Counter()
    for i, e in enumerate(rows):
        r = original[e.line]
        found = matches[key(r)]
        if by_tag:
            fields = ["TsTo"] + [f"ICI{j}" for j in range(1, int(r["nClicks"]))]
            found = [(line, q) for line, q in found if q["Tag"] == r["REC"][:6]
                     and all(abs(Decimal(q[k])-Decimal(r[k])) <= Decimal(".000001")
                             for k in fields)]
        if len(found) != 1:
            status = "ambiguous" if found else "missing"
        else:
            flag = found[0][1]["Focal"]
            status = {"": "blank", "0.0": "nonfocal", "1.0": "focal"}[flag]
        counts[status] += 1
        if status == "nonfocal":
            supported.append(i)
        if "--rows" in sys.argv:
            print("tag_match" if by_tag else "match", e.line, status,
                  *(line for line, _ in found))
    prefix = "tag_" if by_tag else ""
    print(prefix+"attribution", {k: counts[k] for k in
                          ("missing", "ambiguous", "blank", "focal", "nonfocal")})
    for label, idx in (("supported", supported),
                       ("screened", [i for i in supported if rows[i].unique])):
        label = prefix+label
        scores([rows[i] for i in idx], pred[idx], label)
        mixed = {rows[i].tag for i in idx if not rows[i].fast}
        varying = [i for i in idx if rows[i].tag in mixed]
        scores([rows[i] for i in varying], pred[varying], label+"_mixed")


def main(root):
    table = calls(root)
    train = list(zip(*(v for k in TRAIN for v in windows(k, table, root))))
    dev = train[0]
    assert len(dev) == 376
    loo = np.concatenate([predict([e for e in dev if e.tag != k],
                                  [e for e in dev if e.tag == k]) for k in TRAIN])
    scores(dev, loo, "development")
    if "--development" in sys.argv:
        return
    test = list(zip(*(v for k in TEST for v in windows(k, table, root))))
    for label, fit, rows in zip(("test", "earlier", "later"), train, test):
        pred = predict(fit, rows)
        scores(rows, pred, label, label == "test" and "--rows" in sys.argv)
        if label == "test":
            for name, keep in (("unique", lambda e: e.unique), ("deep", lambda e: e.deep),
                               ("not_rising", lambda e: e.features[1] <= e.features[0])):
                idx = [i for i, e in enumerate(rows) if keep(e)]
                scores([rows[i] for i in idx], pred[idx], name)
    remapped = {v[0].line: v[0] for k in TEST[-2:]
                for v in windows(k, table, root, grid=True)}
    assert set(remapped) == {e.line for e in test[0] if e.tag in TEST[-2:]}
    rows = [remapped.get(e.line, e) for e in test[0]]
    scores(rows, predict(dev, rows), "grid")
    if "--roles" in sys.argv:
        path = Path(sys.argv[sys.argv.index("--roles")+1])
        audit(root, test[0], predict(dev, test[0]), path)
        audit(root, test[0], predict(dev, test[0]), path, by_tag=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
