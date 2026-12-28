"""How often does the closer of two voices deserve a name? See plan.md."""
import argparse
import hashlib
import runpy
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

data = runpy.run_path(str(Path(__file__).with_name("data.py")))
LAGS = (60, 120, 180)
STEPS = ("queries", "matched", "readable", "three", "angles", "offered")


def angle(a, b):
    return abs((a["way"] - b["way"] + 180000) % 360000 - 180000)


def separate(a, b):
    """Shared channels, but no three compatible with one train shifted in time."""
    d = sorted(x-y for x, y in zip(a["delays"], b["delays"]) if x is not None and y is not None)
    return len(d) >= 4 and all(y-x > 150 for x, y in zip(d, d[2:]))


def parent(groups):
    tally = Counter()
    for (site, t), group in groups.items():
        for i, j in permutations(group, 2):
            sep = angle(i, j)
            if i[site] and j[site] and abs(i[site]-j[site]) >= 100 and sep >= 3000:
                for ch in ("C", "B" if site == "A" else "A"):
                    if i[ch]:
                        tally["far"] += 1
                        tally["far win"] += abs(i[ch]-i[site]) < abs(i[ch]-j[site])
            if i[""] and j[""] and abs(i[""]-j[""]) >= 100 and sep >= 5000:
                for lag in LAGS:
                    for q in groups.get((site, t + lag), []):
                        if q[""] and angle(q, i) <= 2000 and angle(q, j) >= 3000:
                            tally["later"] += 1
                            tally["later win"] += abs(q[""]-i[""]) < abs(q[""]-j[""])
    print("T-2686", dict(tally))
    assert tally == {"far": 922, "far win": 851, "later": 2473, "later win": 2078}


def candidates(groups, q, ch):
    """Choose by geometry and the references. Never compare Q's spacing with them here."""
    site, t = q["site"], q["time"]
    ref = site if ch else ""
    stage, options = 0, []
    for lag in ((0,) if ch else LAGS):
        group = groups.get((site, t - lag), [])
        if ch:
            i = q
        else:
            near = [x for x in group if angle(q, x) <= 2000]
            if len(near) != 1:
                continue
            i = near[0]
            if any(x is not q and angle(i, x) <= 2000 for x in groups[site, t]):
                continue
        stage = max(stage, 1)
        if i[ref] is None:
            continue
        stage = max(stage, 2)
        rivals = [x for x in group if x is not i and x[ref] is not None]
        for j, k in permutations(rivals, 2):
            stage = max(stage, 3)
            a, b = angle(i, j), angle(i, k)
            if min(a, b, angle(j, k)) < 5000:
                continue
            stage = max(stage, 4)
            if min(abs(i[ref]-j[ref]), abs(k[ref]-j[ref])) < 100:
                continue
            stage = 5
            options.append(((lag, a, b, j["line"], k["line"]), (i, j, k)))
    return stage, [triplet for _, triplet in sorted(options, key=lambda item: item[0])]


def measure(q, ch, refs):
    i, j, k = refs
    ref = q["site"] if ch else ""
    pairs = list(combinations(refs, 2))
    row = dict(night=q["night"], key=(q["line"], ch or "pooled", *(x["line"] for x in refs)),
               lag=q["time"]-i["time"], close=abs(i[ref]-k[ref]) < 100,
               wide=min(angle(a, b) for a, b in pairs) >= 20000,
               separate=all(separate(a, b) for a, b in pairs))
    row["pulse"] = tuple(abs(q[ch]-x[ref]) for x in refs)
    if not ch:
        for field in ("gap", "level"):
            row[field] = tuple(abs(q[field]-x[field]) for x in refs)
    return row


def collect(groups, far):
    steps, kept, repeats = Counter(), [], []
    for (site, t), group in groups.items():
        for q in group:
            for ch in (("C", "B" if site == "A" else "A") if far else ("",)):
                if q[ch] is None:
                    continue
                stage, options = candidates(groups, q, ch)
                steps.update(STEPS[:stage+1])
                if options:
                    rows = [measure(q, ch, refs) for refs in options]
                    kept.append(rows[0])
                    repeats.extend(rows)
    print("reach", dict(steps), "distinct query rows", len({r["key"][0] for r in kept}))
    return sorted(kept, key=lambda r: r["key"]), repeats


def scores(rows, field="pulse", radius=100):
    uncut = named = false = both = possible = 0
    for r in rows:
        i, j, k = r[field]
        uncut += i < j
        named += i < j and i <= radius
        false += min(j, k) <= radius
        both += i <= radius < min(j, k)
        possible += i < min(j, k)
    return uncut, named, false, both, possible


def limit(rows, field):
    # Distances are integer thousandths. Keep ties at the first prohibited distance out.
    cutoff = sorted(min(r[field][1:]) for r in rows)[len(rows)//10]
    return cutoff, scores(rows, field, cutoff-1)


def show(label, rows):
    if not rows:
        print(label, 0)
        return
    cutoff, (_, named, false, both, _) = limit(rows, "pulse")
    print(label, len(rows), *scores(rows), cutoff, named, false, both)


def decision(rows):
    _, named, false, _, _ = scores(rows)
    return named*4 >= 3*len(rows) and false*10 <= len(rows)


def ledger(rows):
    for r in rows:
        yield " ".join(map(str, (*r["key"], r["night"], r["lag"], int(r["close"]),
                                 int(r["wide"]), int(r["separate"]), *r["pulse"],
                                 *r.get("gap", ()), *r.get("level", ()))))


def summarize(panel, rows, repeats):
    print("panel N uncut named false both possible strict-limit max-named false-at-limit both-at-limit")
    show(panel, rows)
    show("all-combinations", repeats)
    nights = sorted({r["night"] for r in rows})
    if not nights:
        return "unresolved"
    for field in ("pulse",) if panel == "far" else ("pulse", "gap", "level"):
        cutoff, counts = limit(rows, field)
        print("ceiling", field, cutoff, *counts)
    for flag in ("close", "wide", "separate"):
        for v in (True, False):
            show(f"{flag}={int(v)}", [r for r in rows if r[flag] == v])
    for t in sorted({r["lag"] for r in rows}):
        show(f"lag={t}", [r for r in rows if r["lag"] == t])
    rates, drops = [], []
    for night in nights:
        group = [r for r in rows if r["night"] == night]
        show(night, group)
        rates.append([v/len(group) for v in scores(group)])
        rest = [r for r in rows if r["night"] != night]
        if rest:
            drops.append(rest)
    print("night means", *(round(mean(z), 6) for z in zip(*rates)))
    for rest in drops:
        name, = set(nights) - {r["night"] for r in rest}
        show("omit-"+name, rest)
    top = {"2023-11-25", "2023-12-06", "2023-12-08"}
    show("omit-three", [r for r in rows if r["night"] not in top])
    if len(rows) < 50 or len(nights) < 3:
        return "unresolved"
    return "pass" if decision(rows) and all(map(decision, drops)) else "retire"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups = data["table"]()
    parent(groups)
    for panel in ("later", "far"):
        rows, repeats = collect(groups, panel == "far")
        print(panel, summarize(panel, rows, repeats))
        lines = list(ledger(rows))
        if args.details:
            for line in lines:
                print("case", line)
        print(panel, "ledger", hashlib.sha256("\n".join(lines).encode()).hexdigest())
