"""A cross-deployment test on attributed series. See caller-transfer-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np

FILES = {
    "S19A/retagged.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S182C/clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
}
DEV = {"106", "114", "119", "061", "078", "085", "090"}


def load(path):
    for item, digest in FILES.items():
        p = path / item
        assert sha256(p.read_bytes()).hexdigest() == digest, item
        with p.open(encoding="utf-8-sig", newline="") as src:
            yield list(csv.DictReader(src))


def date(tag):
    # Day-of-year prefixes are distinct across years in this release.
    return tag[2:5]


def disputed(focal):
    by_date = defaultdict(list)
    drop = set()
    for r in focal:
        n = int(r["nClicks"])
        if n > 41:  # no full gap list in this export
            drop.add(r["codaNUM2018"])
            continue
        gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, n)]
        by_date[date(r["Tag"]), n].append((r["Tag"], r["codaNUM2018"], gaps))
    for calls in by_date.values():
        for (u, a, g), (v, b, h) in combinations(calls, 2):
            if u != v and all(abs(x-y) <= Decimal(".002") for x, y in zip(g, h)):
                drop.update((a, b))
    return drop


def features(data):
    rows, meta, spectra = load(data)
    focal = [r for r in rows if r["Focal"] == "1.0" and r["Whale"] == "1"]
    drop = disputed(focal)
    md = {r["codanum"]: r for r in meta}
    spec = {(r["codanum"], int(r["clicknum"])): r for r in spectra}
    assert len(spec) == len(spectra) and len(md) == len(meta)
    multiplicity = Counter(r["codaNUM2018"] for r in rows)
    bins = [f for f in list(spectra[0])[2:] if 1000 <= float(f) <= 10000]
    print("input rows", len(rows), "focal", len(focal), "disputed IDs", len(drop),
          "metadata", len(md), "spectra", len(spec), "bins", len(bins))
    flags = Counter()
    tags = defaultdict(list)
    names = {}
    for r in sorted(focal, key=lambda x: (x["Tag"], Decimal(x["TsTo"]))):
        num, tag, name = r["codaNUM2018"], r["Tag"], r["Name"]
        m = md.get(num)
        if num in drop:
            flags["disputed"] += 1
        elif multiplicity[num] != 1 or not m:
            flags["no-unique-metadata"] += 1
        elif name in ("", "UNID") or m["focal"] != "True" or m["whale"] != name:
            flags["unverified-name"] += 1
        elif abs(Decimal(m["Duration"])-Decimal(r["Duration"])) > Decimal(".001"):
            flags["duration"] += 1
        elif int(r["nClicks"]) < 3 or not all((num, k) in spec for k in (1, 2, 3)):
            flags["short"] += 1
        else:
            pulse = [float(r[f"IPI{k}"] or 0) for k in (1, 2, 3)]
            s = np.array([[float(spec[num, i][f]) for f in bins] for i in (1, 2, 3)])
            if not all(1 <= i <= 7 for i in pulse):
                flags["invalid-ipi"] += 1
                continue
            if not np.all(np.isfinite(s) & (s > 0)):
                flags["invalid-spectrum"] += 1
                continue
            spec_mean = np.log(s).mean(axis=0)
            vector = np.r_[np.median(pulse), spec_mean-spec_mean.mean()]
            tags[tag].append((num, vector))
            assert names.setdefault(tag, name) == name
            flags["ok"] += 1
    print("exclusion in order", dict(flags))
    print("by deployment", " ".join(f"{t[2:]}:{names[t]}={len(v)}" for t,v in tags.items()))
    return {t: v for t, v in tags.items() if len(v) >= 5}, names


def gallery(train, names):
    pool = defaultdict(list)
    counts = Counter()
    for t, x in train.items():
        pool[names[t]].append(np.median([v for _, v in x], axis=0))
        counts[names[t]] += len(x)
    keys = sorted(pool)
    proto = np.array([np.median(pool[k], axis=0) for k in keys])
    return keys, proto, min(keys, key=lambda k: (-counts[k], k))


def classify(vec, proto):
    delta = np.abs(vec-proto)
    ipi = delta[:, 0] / .1
    spec = np.sqrt(np.mean(delta[:, 1:]**2, axis=1))
    for metric, dist in (("ipi", ipi), ("spectrum", spec), ("combined", np.hypot(ipi, spec))):
        first, second = np.argsort(dist, kind="stable")[:2]
        margin = dist[second] - dist[first]
        accept = delta[first, 0] <= .05 and margin > .5
        yield metric, first, bool(accept), float(margin), float(delta[first, 0])


def evaluate(tags, names, forward):
    for test, calls in tags.items():
        day = date(test)
        if forward and day in DEV:
            continue
        train = {t:v for t,v in tags.items() if (date(t) in DEV if forward else date(t) != day)}
        keys, proto, common = gallery(train, names)
        actual = names[test]
        for j in range(0, len(calls)-4, 5):
            block = calls[j:j+5]
            centers = [("one", num, v) for num,v in block]
            centers.append(("five", ",".join(num for num,_ in block),
                            np.median([v for _,v in block], axis=0)))
            for size, nums, vec in centers:
                for method, first, accept, margin, gap in classify(vec, proto):
                    yield dict(panel="later" if forward else "loo", tag=test, day=day,
                               name=actual, ids=nums, unit=size, method=method, known=actual in keys,
                               predicted=keys[first], right=keys[first] == actual, gate=accept,
                               chance=1/len(keys), majority=actual == common, margin=margin, gap=gap,
                               ipi=vec[0], gallery=",".join(keys))


def ratio(a, b):
    return f"{a}/{b}" if b else "-"


def summarize(all_rows, panel):
    macro = {}
    for size in ("one", "five"):
        for method in ("ipi", "spectrum", "combined"):
            rows = [r for r in all_rows if r["unit"] == size and r["method"] == method]
            known = [r for r in rows if r["known"]]
            other = [r for r in rows if not r["known"]]
            days = sorted({r["day"] for r in known})
            hits = {d:np.mean([r["right"] for r in known if r["day"]==d]) for d in days}
            macro[size,method] = hits
            print(panel,size,method,"top1", ratio(sum(r["right"] for r in known),len(known)),
                  "date",round(np.mean(list(hits.values())),4),
                  "chance",round(np.mean([r["chance"] for r in known]),4),
                  "common",sum(r["majority"] for r in known),
                  "open correct/wrong/refused",sum(r["gate"] and r["right"] for r in known),
                  sum(r["gate"] and not r["right"] for r in known),sum(not r["gate"] for r in known),
                  "false accepts",ratio(sum(r["gate"] for r in other),len(other)))
            if size == "five" and method == "combined":
                print("days in/out",len(days),len({r["day"] for r in other}))
                for tag in sorted({r["tag"] for r in rows}):
                    x = [r for r in rows if r["tag"] == tag]
                    print(panel,tag,x[0]["name"],"in" if x[0]["known"] else "out",len(x),
                          "gallery",len(x[0]["gallery"].split(",")),
                          "pred",dict(Counter(r["predicted"] for r in x)),
                          "accepted",dict(Counter(r["predicted"] for r in x if r["gate"])))
                for name in sorted({r["name"] for r in known}):
                    x=[r for r in known if r["name"]==name]
                    print("animal",name,len(x),sum(r["right"] for r in x),sum(r["right"] and r["gate"] for r in x))
    for alt in (("one","combined"),("five","ipi")):
        scores = macro["five","combined"]
        diff = [scores[d]-macro[alt][d] for d in scores]
        if len(diff)>1:
            omit = [(sum(diff)-x)/(len(diff)-1) for x in diff]
            print("combined five minus", *alt, "mean/min-omit/max-omit",
                  *(round(v,5) for v in (np.mean(diff),min(omit),max(omit))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--out",type=Path,help="Local predictions, keep outside the repository")
    args = parser.parse_args()
    tags,names = features(args.data)
    print("eligible",len(tags),"names",len({names[t] for t in tags}),
          "dates",len({date(t) for t in tags}),"tail",sum(len(v)%5 for v in tags.values()))
    out = []
    for forward in (False,True):
        rows = list(evaluate(tags,names,forward))
        summarize(rows,rows[0]["panel"])
        out.extend(rows)
    if args.out:
        with args.out.open("w",newline="") as dst:
            writer = csv.DictWriter(dst,fieldnames=list(out[0]))
            writer.writeheader()
            writer.writerows(out)


if __name__ == "__main__":
    main()
