"""Do the sources in the direction tables of #2762 start where the codas that people marked start? See plan.md.

audit.py CLICKS S28V.xlsx OUT.csv TABLE ...   tables such as 84015_34; OUT.csv gets the located codas
audit.py times LOCATED.csv ANCHORS.csv    the check against the times of #2095 (w04-order-align-anchors.csv)
audit.py crowd CLICKS LOCATED.csv TABLE ...   added after the score: are starts lost beside other sources?
audit.py strict CLICKS LOCATED.csv TABLE ...   added after the second count: does the source begin with the coda?
audit.py pool LOCATED.csv DELAYS.csv   added later: close starts from two directions on every tape with directions
audit.py fix CLICKS S28V.xlsx LOCATED.csv OUT.csv   added after review: the located codas without two wrong places
audit.py power   how often a table of a given quality gets each reading
audit.py test

CLICKS is experiments/watkins-masters/clicks of #2762, S28V.xlsx is rsos211737_si_002.xlsx. Needs openpyxl.
"""

import bisect
import csv
import gzip
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
SURE, FAIR, SLACK = 0.0005, 0.001, 20.0  # s: tolerance per click of anchors and of the rest; disorder allowed in the sheet
SHARE, QUIET, SPREAD = 0.75, 0.3, 0.4  # clicks one source must hold; s of its silence before a start; ms around one delay
TRAIN = 0.6  # s of silence that ends a train in #2762
ENOUGH, CHANCE = 10, 0.2  # located codas a table needs for a reading, and the most of them that may be chance
WRONG = {("84015_12", "19840134")}  # a chance match 2 s before the coda, found by @eugeneasib in #2881, cause by the maintainer
PAIRS = 80  # pairs of starts at 0.15 to 3 s that a test of joint starts needs, see plan.md


def marked(path, tape):
    """Number and gaps (s) of the tape's codas of five or more clicks, in the order of the sheet."""
    import openpyxl

    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("this is not the pinned workbook")
    rows = openpyxl.load_workbook(path, read_only=True)["FULL"].iter_rows(values_only=True)
    head = list(next(rows))
    rec, n, g = (head.index(x) for x in ("REC", "NumClicks", "ICI1"))
    return [(r[0], [float(x) for x in r[g : g + int(r[n]) - 1]]) for r in rows if str(r[rec]) == tape and int(r[n]) >= 5]


def spots(gaps, times, tol):
    """Click numbers at every place where each click falls within tol of its marked time after the first."""
    out = []
    for k, t in enumerate(times):
        idx, s = [k], t
        for g in gaps:
            s += g
            j = bisect.bisect_left(times, s - tol)
            if j == len(times) or times[j] > s + tol:
                break
            idx.append(j)
        else:
            if not out or t - times[out[-1][0]] > 0.01:
                out.append(idx)
    return out


def anchors(codas, times):
    """Codas that fit once within SURE, thinned to the longest chain that keeps the order of the sheet up to SLACK."""
    best = []
    for k, c in enumerate(codas):
        s = spots(c, times, SURE)
        if len(s) == 1:
            t = times[s[0][0]]
            best.append(max((b for b in best if times[b[-1][1][0]] <= t + SLACK), key=len, default=[]) + [(k, s[0])])
    return dict(max(best, key=len, default=[]))


def between(codas, times, chain):
    """The other codas that fit once within FAIR between the anchors around them."""
    keys, out = sorted(chain), {}
    for k, c in enumerate(codas):
        if k in chain or not keys:
            continue
        i = bisect.bisect(keys, k)
        lo = times[chain[keys[i - 1]][0]] - SLACK if i else -math.inf
        hi = times[chain[keys[i]][0]] + SLACK if i < len(keys) else math.inf
        s = [x for x in spots(c, times, FAIR) if lo <= times[x[0]] <= hi]
        if len(s) == 1:
            out[k] = s[0]
    return out


def altered(codas, rng):
    """The same codas with every gap moved by 12 to 30 ms, which are not on the tape."""
    return [[g + rng.choice((-1, 1)) * rng.uniform(0.012, 0.03) for g in c] for c in codas]


def judge(idx, clicks, by):
    """What the table makes of one located coda."""
    source, n = Counter(clicks[i][1] for i in idx).most_common(1)[0]
    held = n >= SHARE * len(idx)
    times, own = by[source], [clicks[i][0] for i in idx if clicks[i][1] == source]
    k = times.index(own[0])
    first = held and clicks[idx[0]][1] == source and (k == 0 or times[k] - times[k - 1] >= QUIET)
    lo, hi = k, times.index(own[-1])
    while lo and times[lo] - times[lo - 1] < TRAIN:
        lo -= 1
    while hi + 1 < len(times) and times[hi + 1] - times[hi] < TRAIN:
        hi += 1
    whole = n == len(idx) and hi - lo + 1 == n
    d = [clicks[i][2] for i in idx]
    one = sum(abs(x - median(d)) <= SPREAD for x in d) >= SHARE * len(d)
    return {"held by one source": held, "start kept": first, "whole": whole, "one delay": one}


def wilson(k, n, z=1.96):
    p, q = k / n, z * z / n
    m, h = (p + q / 2) / (1 + q), z * math.sqrt(p * (1 - p) / n + q / (4 * n)) / (1 + q)
    return m - h, m + h


def reading(k, n, chance=0.0):
    if n < ENOUGH or chance > CHANCE * n:
        return "NO READING"
    lo, hi = wilson(k, n)
    return "USABLE" if lo > 0.5 else "NOT USABLE" if hi < 0.5 else "UNDECIDED"


def audit(folder, book, name, out):
    with gzip.open(Path(folder) / f"{name}.csv.gz", "rt") as f:
        clicks = sorted((float(r["t_s"]), int(r["source"]), float(r["delay_ms"])) for r in csv.DictReader(f))
    times, by = [c[0] for c in clicks], defaultdict(list)
    for t, s, _ in clicks:
        by[s].append(t)
    names, codas = zip(*marked(book, name.split("_")[0]))
    chain = anchors(codas, times)
    found = {**chain, **between(codas, times, chain)}
    fake = [altered(codas, random.Random(k)) for k in range(10)]
    chance = sum(sum(len(spots(c, times, SURE)) == 1 for c in f) + len(between(f, times, chain)) for f in fake) / 10
    seen = {k: judge(i, clicks, by) for k, i in sorted(found.items())}
    n = len(seen)
    print(f"{name}: marked {len(codas)}, located {n} ({len(chain)} anchors), by chance {chance:.1f}")
    for key in ("held by one source", "start kept", "whole", "one delay"):
        k = sum(s[key] for s in seen.values())
        print(f"  {key:18s} {k:3d} of {n}" + (" = {:.0%} ({:.0%} to {:.0%})".format(k / n, *wilson(k, n)) if n else ""))
    print("  READING:", reading(sum(s["start kept"] for s in seen.values()), n, chance))
    call = []
    for k, s in seen.items():
        t, d = times[found[k][0]], median(clicks[j][2] for j in found[k])
        out.writerow([name, names[k], f"{t:.4f}", f"{d:.2f}", k in chain, *(int(x) for x in s.values())])
        if s["one delay"]:
            call.append((t, d))
    call.sort()
    near = [abs(a[1] - b[1]) >= 1 for i, a in enumerate(call) for b in call[i + 1 :] if 0.15 <= b[0] - a[0] < 3]
    print(f"  marked codas with one delay {len(call)}; pairs of starts at 0.15 to 3 s: {len(near)}, from two directions {sum(near)} (a test needs {PAIRS})")


def power():
    for n in (10, 20, 40, 80):
        for p in (0.3, 0.5, 0.7, 0.8, 0.9):
            chance = defaultdict(float)
            for k in range(n + 1):
                chance[reading(k, n)] += math.comb(n, k) * p**k * (1 - p) ** (n - k)
            print(f"located {n}, starts kept {p:.0%}: " + ", ".join(f"{w} {chance[w]:.0%}" for w in ("USABLE", "UNDECIDED", "NOT USABLE")))


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def times(located, anchors):
    theirs = {r["coda"]: float(r["start_s"]) for r in load(anchors)}
    lag = defaultdict(list)
    for r in load(located):
        if r["coda"] in theirs:
            lag[r["table"]].append(float(r["start_s"]) - theirs[r["coda"]])
    for table, d in lag.items():
        off = [abs(x - median(d)) for x in d]
        k = sum(x <= 1 for x in off)
        print(f"{table}: {len(d)} codas in both, offset {median(d):+.3f} s, within 1 s of it {k} = {k / len(d):.0%}, half within {median(off):.3f} s, worst {max(off):.2f} s")


def crowd(folder, located, *tables):
    """Kept starts by how many clicks of other directions lie within 1 s of the start of the coda."""
    cells = defaultdict(list)
    for name in tables:
        with gzip.open(Path(folder) / f"{name}.csv.gz", "rt") as f:
            clicks = [(float(r["t_s"]), float(r["delay_ms"])) for r in csv.DictReader(f)]
        rows = [r for r in load(located) if r["table"] == name]
        near = [sum(abs(t - float(r["start_s"])) < 1 and abs(d - float(r["delay_ms"])) >= 1 for t, d in clicks) for r in rows]
        for r, n in zip(rows, near):
            cells[name, n > 0].append(int(r["start_kept"]))
            cells["all", n > 0].append(int(r["start_kept"]))
    for name in (*tables, "all"):
        print(name + ": " + ", ".join(f"{w} {sum(cells[name, x])} of {len(cells[name, x])} kept" for x, w in ((False, "alone"), (True, "beside others"))))


def strict(folder, located, *tables):
    """Starts kept if the coda's first click is the very first of the source that holds it."""
    for name in tables:
        by = defaultdict(list)
        with gzip.open(Path(folder) / f"{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                by[r["source"]].append(float(r["t_s"]))
        firsts = {f"{min(v):.4f}" for v in by.values()}
        rows = [r for r in load(located) if r["table"] == name]
        begins = {r["start_s"] for r in rows if r["start_kept"] == "1"} & firsts
        k, n = sum(r["start_kept"] == "1" and r["start_s"] in firsts for r in rows), len(rows)
        easy = sum(b - a >= QUIET for v in by.values() for a, b in zip(sorted(v), sorted(v)[1:])) + len(by)
        lo, hi = wilson(k, n)
        print(f"{name}: {k} of {n} = {k / n:.0%} ({lo:.0%} to {hi:.0%}), {reading(k, n)}; sources {len(by)}, {len(begins)} begin with a placed coda; {easy / sum(map(len, by.values())):.0%} of all clicks follow {QUIET} s of silence")


def one_clock(a, b):
    """84015 has one clock for all channels. Elsewhere channels 1-2 share one, and so do 3-4 (#2762)."""
    side = [x[5:].strip("CHLR") in ("1", "2", "12") for x in (a, b)]
    return a.startswith("84015") or side[0] == side[1]


def pool(located, delays):
    """DELAYS.csv is watkins-pair-delays.csv of @ponikarovskii, see #2095. A coda needs one delay on a pair with one clock."""
    views = defaultdict(dict)
    for r in load(located):
        if r["one_delay"] == "1":
            views[r["table"][:5], r["table"]][r["coda"]] = (float(r["start_s"]), float(r["delay_ms"]))
    for r in load(delays):
        if r["sd_ms"] and float(r["sd_ms"]) <= 0.3 and one_clock(r["channel_a"], r["channel_b"]):
            views[r["tape"], r["channel_a"] + r["channel_b"]][r["coda"]] = (float(r["start_s"]), float(r["delay_ms"]))
    codas, near = defaultdict(set), defaultdict(set)
    for (tape, _), view in views.items():
        codas[tape] |= set(view)
        c = sorted((t, d, k) for k, (t, d) in view.items())
        near[tape] |= {(a[2], b[2]) for i, a in enumerate(c) for b in c[i + 1 :] if 0.15 <= b[0] - a[0] < 3 and abs(a[1] - b[1]) >= 1}
    for tape in sorted(codas):
        print(f"{tape}: codas with a direction {len(codas[tape])}, pairs of starts at 0.15 to 3 s from two directions {len(near[tape])}")
    print(f"all {len(codas)} tapes: {sum(map(len, codas.values()))} codas, {sum(map(len, near.values()))} pairs (a test needs {PAIRS})")


def doubles(found):
    """Pairs of located codas that share clicks, with the number shared."""
    keys = sorted(found)
    return [(a, b, n) for i, a in enumerate(keys) for b in keys[i + 1 :] if (n := len(set(found[a]) & set(found[b])))]


def fix(folder, book, located, out):
    """Counts one set of clicks once, for the coda that fits it as an anchor, and drops the places in WRONG."""
    rows, drop = load(located), set(WRONG)
    for name in dict.fromkeys(r["table"] for r in rows):
        with gzip.open(Path(folder) / f"{name}.csv.gz", "rt") as f:
            times = sorted(float(r["t_s"]) for r in csv.DictReader(f))
        names, codas = zip(*marked(book, name.split("_")[0]))
        chain = anchors(codas, times)
        found = {**chain, **between(codas, times, chain)}
        for a, b, n in doubles(found):
            same = found[a] == found[b]
            if same:
                drop.add((name, str(names[a if b in chain else b])))
            print(f"{name}: {names[a]} and {names[b]} share {n} of {len(found[a])} and {len(found[b])} clicks" + (", counted once" if same else ", left as they are"))
    kept = [r for r in rows if (r["table"], r["coda"]) not in drop]
    assert len(rows) - len(kept) == len(drop)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(kept)
    for name in sorted({t for t, _ in drop}):
        for word, part in (("planned", rows), ("corrected", kept)):
            v = [int(r["start_kept"]) for r in part if r["table"] == name]
            print(f"{name} {word}: " + "start kept {} of {} = {:.0%} ({:.0%} to {:.0%}), ".format(sum(v), len(v), sum(v) / len(v), *wilson(sum(v), len(v))) + reading(sum(v), len(v)))


def test():
    rng, coda = random.Random(1), [0.2, 0.2, 0.15, 0.15]
    codas = [[g * rng.uniform(0.7, 1.3) for g in coda] for _ in range(30)]
    clicks = [(20.0 * k + sum(c[:i]), k, 5.0) for k, c in enumerate(codas) for i in range(5)]
    noise = [(rng.uniform(0, 600), 1000 + i, rng.uniform(-40, 40)) for i in range(600)]
    clicks = sorted(clicks + noise)
    times, by = [c[0] for c in clicks], defaultdict(list)
    for t, s, _ in clicks:
        by[s].append(t)
    chain = anchors(codas, times)
    found = {**chain, **between(codas, times, chain)}
    assert len(found) == 30 and all(abs(times[i[0]] - 20 * k) < 1e-6 for k, i in found.items())
    assert all(all(judge(i, clicks, by).values()) for i in found.values())
    assert not doubles(found) and doubles({0: [1, 2, 3], 1: [1, 2, 3], 2: [3, 4]}) == [(0, 1, 3), (0, 2, 1), (1, 2, 1)]
    split = [(t, s if n % 2 else s + 500, d) for n, (t, s, d) in enumerate(clicks)]
    by = defaultdict(list)
    for t, s, _ in split:
        by[s].append(t)
    assert not any(judge(i, split, by)["whole"] for i in found.values())
    assert reading(2, 73) == "NOT USABLE" and reading(70, 73) == "USABLE" and reading(5, 9) == reading(20, 20, 5) == "NO READING" and reading(6, 12) == "UNDECIDED"
    assert one_clock("90040CH1", "90040CH2") and one_clock("90033C34L", "90033C34R") and one_clock("84015hi1", "84015hi4")
    assert not one_clock("90040CH1", "90040CH3") and not one_clock("90033C12L", "90033C34L")
    print("self-tests pass")


if __name__ == "__main__":
    if sys.argv[1:] in (["test"], ["power"]):
        globals()[sys.argv[1]]()
    elif sys.argv[1:2] in (["times"], ["crowd"], ["strict"], ["pool"], ["fix"]):
        globals()[sys.argv[1]](*sys.argv[2:])
    elif len(sys.argv) > 4:
        with open(sys.argv[3], "w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow("table,coda,start_s,delay_ms,anchor,held,start_kept,whole,one_delay".split(","))
            for table in sys.argv[4:]:
                audit(sys.argv[1], sys.argv[2], table, out)
    else:
        sys.exit(__doc__)
