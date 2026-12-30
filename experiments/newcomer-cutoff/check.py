"""Independent replay of the table comparison in d5bf6589a.

python -IB experiments/newcomer-cutoff/check.py
Uses the pinned derived table in its original order. No tracking code runs.
"""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "newcomer-course"
DAYS = {
    "ble384": """20181125 20181126 20181129 20181218 20190208 20190323
        20190406 20190410 20190411 20190616 20190617 20190826 20191003
        20191004 20191023 20191028 20191030 20191031 20191101 20191102 20191105""",
    "ble501": "20180214 20180331 20180430",
    "ble508": "20180710 20180909 20180910 20180911 20181004 20181006",
    "ble705": """20200113 20200126 20200315 20200317 20200415 20200503
        20200607 20200609 20200615 20200626 20200703 20200706""",
    "sav509": "20190417 20190424 20190611",
}


def read():
    for name, expected in [
        ("whales.csv", "64e8500100623e70b4159d69671172af22b68cccdb6cd3f719c33e9e25dbd25f"),
        ("newcomer_course.py", "63b07ea66b3dd5f345d0e5f515b2731eab9ed2bf9a6a63f77845553f6bba0101"),
    ]:
        if hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() != expected:
            raise ValueError(name)

    def key(r):
        return r["deployment"], r["day"], r["hour"], r["newcomer"]

    blocks = {}
    with (SOURCE / "whales.csv").open(newline="") as stream:
        for k, chunk in groupby(csv.DictReader(stream), key):
            new, *hunters = chunk
            assert k not in blocks and new["role"] == "new" and new["whale"] == k[3]
            assert hunters and all(r["role"] == "hunter" for r in hunters)
            tracks = {}
            for j, rows in groupby(hunters, lambda r: r["whale"]):
                assert j != k[3] and j not in tracks
                tracks[j] = list(rows)
                assert len(tracks[j]) in (1, 2)
                assert len({r["heard_on"] for r in tracks[j]}) == 1
            blocks[k] = new, tracks
    assert {k[:2] for k in blocks} == {(d, v) for d in DAYS for v in DAYS[d].split()}
    return blocks


def components(r):
    angle = math.radians(float(r["bearing"]))
    u, v = math.cos(angle), math.sin(angle)
    a, b = float(r["along"]), float(r["across"])
    x = float(r["error_along"])**2 + (0.05 + float(r["range"])/10000)**2
    y = float(r["error_across"])**2 + 0.05**2
    if abs(a) > 4:
        a, x = 0., 81.
    yield u, v, a, 1/(x+0.40)
    yield -v, u, b, 1/(y+0.40)


def terms(new, hunters):
    # Solve the two normal equations directly, without an optimizer.
    xx = yy = 4.
    xy = xh = yh = 0.
    for r in hunters:
        for x, y, speed, w in components(r):
            xx += w*x*x
            xy += w*x*y
            yy += w*y*y
            xh += x*w*speed
            yh += y*w*speed
    det = xx*yy - xy*xy
    assert det > 0
    e, n = (yy*xh - xy*yh)/det, (xx*yh - xy*xh)/det
    # In each B axis the rotated vector projects to a*cos(theta)+b*sin(theta).
    # Store constant loss, two linear terms and three quadratic terms.
    out = np.zeros(6)
    for x, y, speed, w in components(new):
        a, b = x*e + y*n, -x*n + y*e
        out += w * np.array([speed**2, speed*a, speed*b, a*a, 2*a*b, b*b])
    return out


def cohort(blocks, development):
    selected = {k: r for k, r in blocks.items() if (k[0] == "ble384") == development}
    days = sorted({(k[0][:3], k[1]) for k in selected})
    runs, prev = {}, None
    for site, day in days:
        when = date.fromisoformat(day)
        if prev is None or prev[0] != site or (when - prev[1]).days > 2:
            root = site + day
        runs[site, day] = root
        prev = site, when
    original, paired = {}, {}
    counts, daily = Counter(), defaultdict(Counter)
    for k, (new, tracks) in selected.items():
        all_rows, near, early = [], [], []
        for pair in tracks.values():
            counts["tracks"] += 1
            valid = []
            for r in pair:
                sep = abs((float(r["bearing"]) - float(new["bearing"]) + 180) % 360 - 180)
                if float(r["heard_on"]) < 30:
                    counts["short rows"] += 1
                elif sep < 12:
                    counts["close rows"] += 1
                else:
                    valid.append(r)
            all_rows.extend(valid)
            if len(pair) == 1:
                counts["singleton tracks"] += 1
            elif len(valid) < 2:
                counts["rejected doubles"] += 1
            else:
                counts["paired tracks"] += 1
                near.append(pair[0])
                early.append(pair[1])
        daily[k[:2]]["blocks"] += 1
        if all_rows:
            original[k] = terms(new, all_rows)
        else:
            counts["no original"] += 1
        if near:
            daily[k[:2]]["retained"] += 1
            paired[k] = np.stack([original[k], terms(new, near+early), terms(new, near), terms(new, early)])
        else:
            counts["all singles" if all(len(p)==1 for p in tracks.values()) else "no valid pair"] += 1
    print("blocks, original, paired, days, runs", len(selected), len(original), len(paired), len(days), len(set(runs.values())))
    print("selection", dict(counts))
    print("retained/blocks", " ".join(f"{k[1]}={v['retained']}/{v['blocks']}" for k,v in sorted(daily.items())))
    return original, paired, runs


def positive(x):
    if np.any(x <= 0):
        raise ValueError("nonpositive denominator")
    return x


def stats(terms, scale):
    zero, cross, _, square, _, _ = np.moveaxis(terms, -1, 0)
    slope = cross / positive(square)
    saving = 100 * (2*scale*cross - scale**2*square) / positive(zero)
    return np.stack((slope, saving), axis=-1)


def contrast(totals, scale):
    x = stats(totals, scale)
    return np.concatenate((x, x[..., 2:3, :] - x[..., 3:4, :]), axis=-2)


def fmt(x):
    return " ".join(f"{v:+.8f}" for v in np.ravel(x))


def report(name, data, scale):
    original, paired, runs = data
    print(name, "original slope & saving", fmt(stats(sum(original.values()), scale)))
    group = defaultdict(list)
    for k, scores in paired.items():
        group[runs[k[0][:3], k[1]]].append(scores)
    keys = sorted(group)
    records = np.stack([sum(group[k]) for k in keys])
    total = records.sum(axis=0)
    observed = contrast(total, scale)
    print("paired B, paired dates, runs", len(paired), len({k[:2] for k in paired}), len(keys))
    rng = np.random.default_rng(3175)
    draws = rng.integers(len(keys), size=(10000, len(keys)))
    bootstrap = contrast(records[draws].sum(axis=1), scale)
    limits = np.percentile(bootstrap, [2.5, 97.5], axis=0, method="linear")
    # Rotate entire runs, keeping the rotations identical between arms.
    theta = np.random.default_rng(0).uniform(0, 2*np.pi, size=draws.shape)
    c, s = np.cos(theta), np.sin(theta)
    for j, label in enumerate(("all hunters", "both fits", "near", "early", "near-early")):
        print(label, "slope saving%, low, high", fmt(observed[j]), fmt(limits[:,j]))
        if j in (2, 3):
            _, a, b, xx, xy, yy = records[:, j].T
            rotated = (c@a + s@b) / positive((c*c)@xx + (c*s)@xy + (s*s)@yy)
            print(" rotation p", fmt((1 + sum(rotated >= observed[j,0])) / 10001))
    print("omit run: n omitted, early slope & saving, near slope & saving, paired differences")
    for key, record in zip(keys, records):
        x = contrast(total-record, scale)
        print(key, len(group[key]), fmt(x[[3,2,4]]))
    print("heaviest by cases", max(keys, key=lambda k:len(group[k])))
    for j in (2, 3):
        idx = np.argmax(records[:, j, 3])
        print("heaviest slope denominator", ("near","early")[j-2], keys[idx], fmt(records[idx,j,3]/total[j,3]))
    changes = {}
    for k, values in paired.items():
        diff = values[2] - values[3]
        changes[k] = 2*scale*diff[1] - scale**2*diff[3]
    for choose in (min, max):
        k = choose(changes, key=changes.get)
        print("extreme near advantage", k, fmt(changes[k]))


if __name__ == "__main__":
    table = read()
    development = cohort(table, True)
    test = cohort(table, False)
    pooled = sum(test[0].values())
    if (len(test[0]), len({k[:2] for k in test[0]}), round(pooled[1]/positive(pooled[3]), 2)) != (120, 24, 0.94):
        raise ValueError("original result not reproduced")
    fit = sum(development[0].values())
    fixed = fit[1]/positive(fit[3])
    report("development", development, fixed)
    report("test", test, fixed)
