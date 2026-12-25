#!/usr/bin/env python3
"""The four rules counted a second time, from the words of plan.md. Shares no line and no function with whose.py, clock.py and pieces.py.

    python3 recount.py near.csv [ENCOUNTER ...]        needs ../hawaii-codas.csv. Encounters: only these; without them all but 19 July 2017
"""
import csv, math, pathlib, random, statistics, string, sys

ABC = string.ascii_uppercase + string.ascii_lowercase + string.digits + "+/"
FOLDER = pathlib.Path(__file__).resolve().parent


def percentile(values, share):
    """Between the two nearest values, in a straight line."""
    v = sorted(values); x = share * (len(v) - 1); k = int(x); return v[k] + (x - k) * (v[min(k + 1, len(v) - 1)] - v[k])


def table():
    everything = []
    for line in csv.DictReader(open(FOLDER.parent / "hawaii-codas.csv")):
        clicks = [float(line["start"])]
        for gap in line["gaps_ms"].split(): clicks.append(clicks[-1] + float(gap) / 1000)
        everything.append(dict(night=line["encounter"], name=line["start"], clicks=clicks, begin=float(line["start"]), stop=float(line["end"]), way=float(line["delay_ms"]), marks=line["flags"].split(), sure=float(line["likely"] or 0), sharp=float(line["sharp_db"] or 0), shaky=float(line["delay_sd_ms"])))
    return everything


def usable(calls):
    """Likely or clear, and the angle can be used."""
    sure = [c for c in calls if "double" not in c["marks"] and c["sure"] >= .5]; loud, steady = percentile([c["sharp"] for c in sure], .1), percentile([c["shaky"] for c in sure], .9)
    return [c for c in calls if "double" not in c["marks"] and (c["sure"] >= .5 or c["sharp"] >= loud and c["shaky"] <= steady) and "endfire" not in c["marks"] and "turning" not in c["marks"]]


def copies(calls):
    """Names of the calls that repeat an earlier one of the same encounter, click by click, at one lag."""
    found = set()
    for new in calls:
        for old in calls:
            if old["night"] != new["night"] or not 0 <= new["begin"] - old["begin"] <= 8 or old is new: continue
            need = max(4, min(len(old["clicks"]), len(new["clicks"])) - 1)
            for lag in (b - a for a in old["clicks"] for b in new["clicks"]):
                if lag > .02 and sum(any(round(abs(b - a - lag), 6) <= .003 for a in old["clicks"]) for b in new["clicks"]) >= need: found.add((new["night"], new["name"])); break
    return found


def sound(path):
    out = {}
    for line in csv.DictReader(open(path)):
        pulses = [ABC.index(c) - 32 for c in line["row"]]; tone = [(64 * ABC.index(a) + ABC.index(b) - 2048) * .005 for a, b in zip(line["tone"][::2], line["tone"][1::2])]; out[line["encounter"], line["start"]] = pulses, tone
    return out


def cosine(a, b): return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def pulses_alike(a, b): return max(cosine(a[2:-2], b[2 + s:len(b) - 2 + s]) for s in (-2, -1, 0, 1, 2))


def favour(ears, new, own, other):
    """Above 0: the new call sounds more like the own earlier one. None: one of the three has no sound."""
    names = [(c["night"], c["name"]) for c in (new, own, other)]
    if any(n not in ears for n in names): return None
    (p, t), (pa, ta), (pb, tb) = (ears[n] for n in names); return (pulses_alike(p, pa) - pulses_alike(p, pb)) / .28 + (cosine(t, ta) - cosine(t, tb)) / .08


def told_apart(rows):
    """Stays against turns inside each encounter, weight n m / (n + m)."""
    top = bottom = 0
    for night in {r["night"] for r in rows}:
        n, m = ([r["last"] for r in rows if r["night"] == night and r["stay"] == s] for s in (True, False))
        if n and m: w = len(n) * len(m) / (len(n) + len(m)); bottom += w; top += w * sum(1 if a > b else .5 if a == b else 0 for a in n for b in m) / len(n) / len(m)
    return top / bottom if bottom else float("nan")


def right(rows): return statistics.mean(1. if r["score"] > 0 else .5 if r["score"] == 0 else 0. for r in rows)


def three(rows): return told_apart(rows), right(rows), statistics.mean((r["stay"] if r["last"] >= -1.5 else not r["stay"]) - r["stay"] for r in rows)


def spread(rows, part, what, times=1000):
    heaps = {}
    for r in rows: heaps.setdefault(part(r), []).append(r)
    heaps = list(heaps.values()); lot = random.Random(7); drawn = [what([r for _ in heaps for r in lot.choice(heaps)]) for _ in range(times)]; return [tuple(percentile([d[k] for d in drawn if d[k] == d[k]], q) for q in (.025, .975)) for k in range(len(drawn[0]))]


def main(near, only):
    calls = table(); echo = copies(calls); ears = sound(near); good = [c for c in usable(calls) if (c["night"], c["name"]) not in echo]; night, stretch = (lambda r: r["night"]), (lambda r: (r["night"], int(r["at"] // 300)))
    print(f"{len(calls)} calls, {len(good)} taken, {len(echo)} copies in the whole table"); rows, late = [], []; silent = 0
    for new in good:
        if (new["night"] not in only) if only else new["night"] == "2017-07-19": continue
        ago = lambda c: new["begin"] - c["stop"]; before = [c for c in good if c["night"] == new["night"] and c["stop"] < new["begin"]]; other = [c for c in before if abs(c["way"] - new["way"]) >= 1 and ago(c) <= 300]
        if not other: continue
        b = max(other, key=lambda c: c["stop"]); same = [c for c in before if abs(c["way"] - new["way"]) <= .3 and ago(c) <= 300]; own, older = [c for c in same if ago(c) <= 120], [c for c in same if c["stop"] < b["begin"]]
        for heap, list_ in ((own, rows), (older, late)):
            if not heap: continue
            a = max(heap, key=lambda c: c["stop"]); s = favour(ears, new, a, b)
            if s is None: silent += list_ is rows; continue
            stay = a["stop"] > b["stop"]; list_.append(dict(night=new["night"], at=new["begin"], score=s, stay=stay, last=s if stay else -s, name=new["name"]))
    x = three(rows); e, f = (spread(rows, p, three) for p in (night, stretch)); turns = sum(not r["stay"] for r in rows)
    print(f"{len(rows)} cases, {turns} turns, {len({r['night'] for r in rows})} encounters, {len({r['night'] for r in rows if not r['stay']})} with a turn; {silent} cases without sound")
    for k, (words, unit) in enumerate((("1  stays told from turns", 1), ("2  right whale, of 100", 100), ("3  more by the check, of 100", 100))): print(f"rule {words}: {unit * x[k]:.2f}, encounters drawn {unit * e[k][0]:.2f} to {unit * e[k][1]:.2f}, stretches of five minutes drawn {unit * f[k][0]:.2f} to {unit * f[k][1]:.2f}")
    print(f"right in {sum(r['score'] > 0 for r in rows if not r['stay'])} of {turns} turns and {sum(r['score'] > 0 for r in rows if r['stay'])} of {len(rows) - turns} stays")
    e, f = (spread(late, p, lambda q: (right(q),))[0] for p in (night, stretch)); known = {(r["night"], r["name"]) for r in rows if not r["stay"]}; new = [r for r in late if (r["night"], r["name"]) not in known]
    print(f"rule 4  the clock points to the other whale: {sum(r['score'] > 0 for r in late)} of {len(late)} right, {100 * right(late):.2f} of 100, encounters drawn {100 * e[0]:.2f} to {100 * e[1]:.2f}, stretches drawn {100 * f[0]:.2f} to {100 * f[1]:.2f}; without the turns {sum(r['score'] > 0 for r in new)} of {len(new)}")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
