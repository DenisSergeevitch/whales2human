import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


def turn(g):
    k = g.index(min(g))
    return (0 < k < len(g)-1 and 4 * max(g) >= 5 * min(g)
            and all(a > b for a, b in zip(g[:k], g[1:]))
            and all(a < b for a, b in zip(g[k:], g[k+1:])))


from itertools import accumulate, pairwise


def move(g, j, step):
    h = list(g)
    if j:
        h[j-1] += step
    if j < len(g):
        h[j] -= step
    return h


def verify(t, j, step):
    times = list(t)
    times[j] += step
    v = [b-a for a,b in pairwise(times)]
    signs = "".join("-" if b<a else "+" if b>a else "=" for a,b in pairwise(v))
    return (4*max(v) >= 5*min(v) and signs.startswith("-") and signs.endswith("+")
            and "+-" not in signs and "=" not in signs)


def limits(g, bound):
    original = turn(g)
    t = list(accumulate(g, initial=0))
    possible = sure = original
    inner_loss = False
    for j in range(len(t)):
        for s in range(-bound, bound+1):
            h = move(g, j, s)
            if min(h) <= 0:
                continue
            yes = turn(h)
            assert verify(t, j, s) == yes
            possible |= yes
            sure &= yes
            inner_loss |= original and not yes and 0 < j < len(g)
    return 1, sure, original, possible, inner_loss


def total(rows):
    return tuple(map(sum, zip(*rows)))


for ocean in ["gulf", "pacific"]:
    data = catalogue(ocean)
    keep = [r for r in data if r["grade"] == "clear" and 6 <= r["n"] <= 8]
    print("excluded by grade or length", len(data)-len(keep))
    print("columns: n, guaranteed, observed, possible, loss possible from interior")
    for bound in [5, 10]:
        example = {}
        by_n, by_day = defaultdict(list), defaultdict(list)
        for row in keep:
            values = limits(row["g"], bound)
            example.setdefault(values[1:4], row["coda"])
            by_n[row["n"]].append(values)
            by_day[row["block"]].append(values)
        print("steps", bound, "example IDs by guarantee/observed/possible", example)
        for n, rows in sorted(by_n.items()):
            print(n, total(rows))
        days = {b: total(z) for b,z in sorted(by_day.items())}
        print("blocks", " ".join(b+"="+"/".join(map(str,v)) for b,v in days.items()))
        result = total(days.values())
        _, lo, obs, *_ = result
        rates = [((lo-v[1])/(obs-v[2]), d) for d,v in days.items()]
        print("all", result, "share", round(lo/obs, 6), "omit range", min(rates), max(rates))
