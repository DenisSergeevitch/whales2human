"""Audit directed two-tag links with within-click pulse medians, T-479."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alternating_voices as pulse
import pair_range as timing


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load(root):
    rows = timing.read(root)  # includes the S01 hash check
    pairs, _, marks = timing.link(rows)
    links, _ = timing.direct(pairs, marks)
    s01 = dict(enumerate(table(root/"S01/sperm-whale-dialogues.csv"), 2))
    retag = root/"S19A/roles.csv"
    if sha256(retag.read_bytes()).hexdigest() != pulse.S19A:
        raise ValueError("S19A version mismatch")
    index = defaultdict(list)
    for row in table(retag):
        index[row["REC"], D(row["TsTo"])].append(row)
    reasons, measures = Counter(), {}
    for group in links.values():
        for link in group:
            for j in (link["ra"], link["rb"]):
                assert j not in measures
                row = s01[j]
                hit = index[row["REC"], D(row["TsTo"])]
                measures[j] = (None, None)
                if len(hit) != 1:
                    reasons["multiple" if hit else "missing"] += 1
                elif int(hit[0]["nClicks"]) != int(row["nClicks"]):
                    reasons["count"] += 1
                elif pulse.intervals(row) != pulse.intervals(hit[0]):
                    reasons["intervals"] += 1
                else:
                    measures[j] = pulse.measure(hit[0])
                    reasons["joined"] += 1
    print("S01 views", len(measures), dict(reasons))
    return links, measures


def cuts(values):
    """Pairs of bit sets (predict A, predict B), low spacing assigned A."""
    seen = sum(1 << i for i, v in enumerate(values) if v is not None)
    yield 0, seen
    for t in sorted(set(values) - {None}):
        low = sum(1 << i for i, v in enumerate(values) if v is not None and v <= t)
        yield low, seen ^ low


def rules(xy, kind):
    x, y = zip(*xy)
    if kind in ("A", "B"):
        pairs = set(cuts(x if kind == "A" else y))
    else:
        pairs = {(a & c, b & d) for (a, b), (c, d) in product(cuts(x), cuts(y))}
        if kind == "either":
            pairs |= {(a & d, b & c) for (a, b), (c, d) in product(cuts(x), cuts(y))}
    return pairs | {(b, a) for a, b in pairs}


def best(signs, allowed):
    """Maximize worse recall, then total hits, then A hits. No credit for splits."""
    mask = sum(1 << i for i, s in enumerate(signs) if s == 1)
    a, b = mask.bit_count(), len(signs) - mask.bit_count()
    if not a or not b:
        return None
    scores = (((u & mask).bit_count(), (v & ~mask).bit_count()) for u, v in allowed)
    val, _, i, j = max((min(i*b, j*a), i+j, i, j) for i, j in scores)
    return F(val, a*b), f"{i}/{a} {j}/{b}"


def check_one(i, xy, signs):
    if None in xy[i]:
        return "missing"
    pool = [j for j, pair in enumerate(xy) if j != i and None not in pair]
    groups = [[j for j in pool if signs[j] == s] for s in (1, -1)]
    if not all(groups):
        return "no class"
    centers = [[median(xy[j][k] for j in g) for g in groups] for k in (0, 1)]
    if any(abs(a-b) <= D(".10") for a, b in centers):
        return "close"
    if (centers[0][0] < centers[0][1]) != (centers[1][0] < centers[1][1]):
        return "order"
    diffs = [abs(v-b) - abs(v-a) for v, (a, b) in zip(xy[i], centers)]
    if diffs[0]*diffs[1] <= 0:
        return "tie/split"
    return "supported" if diffs[0]*signs[i] > 0 else "opposed"


def fit(group):
    if len(group) >= 5 and min(sum(r["s"] == s for r in group) for s in (1, -1)) >= 2:
        result = timing.score(group)
        if result["kind"] == "two-way":
            return round(result["r0"], 6), round(result["dr"], 6)
    return None


def audit(bout, xy, details):
    signs = [r["s"] for r in bout]
    base = rules(xy, "joint")
    print("bout", bout[0]["ra"], len(bout))
    for name in ("joint", "A", "B", "either"):
        print(name, best(signs, rules(xy, name)))
    ok = [j for j, pair in enumerate(xy) if None not in pair]
    valid = rules([xy[j] for j in ok], "joint") if ok else set()
    print("complete", len(ok), best([signs[j] for j in ok], valid))
    rotations = [best(signs[k:]+signs[:k], base)[0] for k in range(len(signs))]
    print("shift >= identity", sum(v >= rotations[0] for v in rotations), "/", len(rotations))
    votes = [check_one(i, xy, signs) for i in range(len(bout))]
    supported = [r for r, v in zip(bout, votes) if v == "supported"]
    print("leave-out", dict(Counter(votes)), "by class", dict(Counter(r["s"] for r in supported)),
          "q, change in m", fit(bout), fit(supported))
    if details:
        for r, (x, y), vote in zip(bout, xy, votes):
            print("case", r["ra"], r["rb"], r["s"], x, y, vote)
    drops = []
    for i in range(len(signs)):
        remaining = rules(xy[:i]+xy[i+1:], "joint")
        drops.append(best(signs[:i]+signs[i+1:], remaining)[0])
    print("omit one ceiling", min(drops), max(drops))
    return rotations


def tail(groups):
    # Equal weight for each date, then each bout in the date.
    by_day = [[mean(combo) for combo in product(*v)] for v in groups.values()]
    for key, vals in zip(groups, by_day):
        print("day", key, "mean", vals[0], "tail",
              sum(v >= vals[0] for v in vals), len(vals))
    observed = mean(day[0] for day in by_day)
    scores = Counter(mean(z) for z in product(*by_day))
    print("equal dates", observed, "ties", scores[observed],
          "tail", sum(n for z, n in scores.items() if z >= observed), sum(scores.values()))


def transfer(bouts, values, rest, details):
    def pairs(rs):
        return [(values[r["ra"]][0], values[r["rb"]][0]) for r in rs]
    for subset in (bouts, rest):
        by_parity = [Counter(), Counter()]
        for group in subset:
            xy = pairs(group)
            counts = Counter()
            for i in range(1, len(group)):
                label = "switch" if group[i]["s"] != group[i-1]["s"] else "repeat"
                jump = None
                if None not in xy[i] + xy[i-1]:
                    u, v = (a-b for a, b in zip(xy[i], xy[i-1]))
                    jump = u*v > 0 and min(abs(u), abs(v)) > D(".10")
                if details and jump:
                    print("jump", label, *((r["ra"], r["rb"]) for r in group[i-1:i+1]))
                counts[label, jump] += 1
                by_parity[(i-1) % 2][label, jump] += 1
            if subset is bouts:
                print("adjacent", group[0]["ra"], dict(counts))
        print("two-way" if subset is bouts else "others", "parities", *map(dict, by_parity))
    for train, test in (bouts[:2], bouts[1::-1]):
        votes = Counter()
        for r in test:
            # Withhold the whole test bout. Only append the current pair as query.
            s = [z["s"] for z in train] + [r["s"]]
            vote = check_one(len(train), pairs(train + [r]), s)
            votes[r["s"], vote] += 1
        print("train", train[0]["ra"], "test", test[0]["ra"], dict(votes))


def leverage(group, values):
    """Re-express T-297 as separate delay slopes by direction. Integer ticks."""
    signs = [r["s"] for r in group]
    xy = [(values[r["ra"]][0], values[r["rb"]][0]) for r in group]
    keep = [check_one(i, xy, signs) == "supported" for i in range(len(group))]
    a, b = ([j for j in range(len(group)) if signs[j] == s] for s in (1, -1))
    scale = 1_000_000

    def tick(t):
        z = D(str(t))*scale
        assert z == int(z)
        return int(z)
    ts = [tick(r["ta"]) for r in group]
    ds = [tick(r["tb"])-t for r, t in zip(group, ts)]
    span = ts[-1]-ts[0]

    def line(rows):
        x = [ts[j] for j in rows]
        y = [ds[j] for j in rows]
        n = len(rows)
        slope = F(n*sum(i*j for i, j in zip(x, y))-sum(x)*sum(y),
                  n*sum(i*i for i in x)-sum(x)**2)
        return slope, x[0], x[-1]

    def changes(left, right):
        u, x0, x1 = left
        v, y0, y1 = right
        speed = (u-v)*750/scale
        return speed*span, speed*(max(x1, y1)-min(x0, y0))

    ret = [[j for j in side if keep[j]] for side in (a, b)]
    assert [len(z) for z in ret] == [12, 14]
    ref = changes(*map(line, ret))
    retained = [r for r, ok in zip(group, keep) if ok]
    assert abs(float(ref[1])-timing.score(retained)["dr"]) < 1e-7
    print("retained change fixed, reduced span", *map(float, ref))
    for side, kept in zip((a, b), ret):
        print("direction span s", *((ts[z[-1]]-ts[z[0]])/scale for z in (side, kept)))
    blocks = {tuple(sorted((b+b)[k:k+6])) for k in range(len(b))}
    left = [line(r) for r in combinations(a, 12)]
    counts = Counter()
    common = set(b)
    for omit in combinations(b, 6):
        right = line([j for j in b if j not in omit])
        for al in left:
            fixed, reduced = changes(al, right)
            if fixed <= ref[0]:
                common.intersection_update(omit)
            for mode in (["all", "block"] if omit in blocks else ["all"]):
                counts[mode, "total"] += 1
                counts[mode, "fixed <="] += fixed <= ref[0]
                counts[mode, "reduced <="] += reduced <= ref[1]
                counts[mode, "fixed ties"] += fixed == ref[0]
                counts[mode, "reduced ties"] += reduced == ref[1]
    print("deletion comparison", dict(counts))
    print("common B omissions, A row IDs", [group[i]["ra"] for i in sorted(common)])
    for rows in (group, retained):
        single = [(timing.score(rows[:i]+rows[i+1:])["dr"], r["ra"])
                  for i, r in enumerate(rows)]
        print("single omission range (n, m, A row)", len(rows), min(single), max(single))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    links, values = load(args.root)
    original, rest = [], []
    for mode, label in enumerate(("full", "early")):
        groups = defaultdict(list)
        total = valid = safe = 0
        print(label)
        for key, events in links.items():
            def read_pair(r):
                return values[r["ra"]][mode], values[r["rb"]][mode]
            count = sum(None not in read_pair(r) for r in events)
            total += len(events)
            valid += count
            safe += sum(None not in read_pair(r) and not {2100, 2152} & {r["ra"], r["rb"]}
                        for r in events)
            print(key, len(events), "complete", count)
            for bout in timing.bouts(events):
                if fit(bout) is None:
                    if mode == 0:
                        rest.append(bout)
                    continue
                if mode == 0:
                    original.append(bout)
                assert not any({2100, 2152} & {r["ra"], r["rb"]} for r in bout)
                groups[key[0][:3]].append(audit(bout, list(map(read_pair, bout)), args.details))
        print("directed, complete, complete without warnings", total, valid, safe)
        tail(groups)
    print("post hoc")
    assert [bout[0]["ra"] for bout in original] == [2645, 2695, 3413]
    transfer(original, values, rest, args.details)
    leverage(original[1], values)


if __name__ == "__main__":
    main()
