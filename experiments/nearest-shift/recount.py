"""Count assignments that retain the original track by disjoint sign conditions."""
import csv
import gzip
import hashlib
import itertools
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITES = ("BLE2017-501", "BLE2018-384", "BLE2018-508", "BLE2019-705")


def checked_paths():
    paths = [ROOT / "heard-click/results/pairs.csv.gz"]
    paths += [ROOT / "whale-minutes/minutes" / f"{name}.csv.gz" for name in SITES]
    for path, pin in zip(paths, (
        "6cabc2de88b0f0ba42f14802b22ccfe6a77bcaa160528d4260650989b58ef188",
        "e271a7b91bf7e43178fac221d545b9ebdf3e299eb40af7ef279419cce8c5d562",
        "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
        "db63030e7626142b7cd56991885730403dd3489f09484ec1b463cae8ec1e37af",
        "339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367",
    ), strict=True):
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pin:
                raise RuntimeError(f"wrong version of {path.name}")
    return paths


def load():
    pairs, *minutes = checked_paths()
    roster = defaultdict(list)
    dates = set()
    files = set()
    with gzip.open(pairs, "rt") as fp:
        rows = csv.reader(fp)
        next(rows)
        for site, rec, b, a, minute, metres, _, weight, _ in rows:
            roster[site, rec, int(minute), int(b)].append((int(metres), Q(weight), int(a)))
            dates.add(datetime.strptime(rec[:8], "%Y%m%d").date())
            files.add((site, rec))
    groups = {}
    last = -100
    for day in sorted(dates):
        if day.toordinal() > last + 2:
            block = str(day)
        groups[day.isoformat().replace("-", "")] = block
        last = day.toordinal()

    # Offer each fix to all nearby minutes. Minimise age, then fix time.
    location = {}
    for site, path in zip(SITES, minutes):
        with gzip.open(path, "rt") as f:
            table = csv.reader(f)
            next(table)
            for rec, who, t, *_, depth, radius in table:
                if (site, rec) not in files or not depth or not radius:
                    continue
                for m in range(int(t) - 5, int(t) + 6):
                    key = site, rec, m, int(who)
                    offer = abs(int(t) - m), int(t), int(depth), int(radius)
                    if key not in location or offer < location[key]:
                        location[key] = offer

    tasks = defaultdict(list)
    singles = ties = 0
    for (site, rec, m, b), candidates in sorted(roster.items()):
        order = sorted(candidates, key=lambda entry: (entry[0], entry[-1]))
        participants = [b] + [a for _, _, a in order]
        if min(participants) < 0 or len(set(participants)) != len(participants):
            raise RuntimeError("bad roster")
        fixes = {i: location[site, rec, m, i] for i in participants}
        if len(order) < 2:
            singles += 1
        elif order[0][0] == order[1][0]:
            ties += 1
        else:
            tasks[site, rec].append((m, b, order, fixes))
    summary = (sum(map(len, roster.values())), len(roster), len(files),
               len(dates), len(set(groups.values())))
    if summary != (10981, 6489, 448, 61, 41):
        raise RuntimeError(summary)
    print("pairs decisions files dates encounters single tied", *summary, singles, ties)
    return tasks, groups


def minimum(conditions):
    """Minimise the number of satisfied conjunctions by branching on a track."""
    if not conditions:
        return 0
    freq = Counter(abs(x) for term in conditions for x in term)
    track = freq.most_common(1)[0][0]
    best = len(conditions)
    for value in (track, -track):
        fixed = 0
        rest = []
        for term in conditions:
            if -value in term:
                continue
            remaining = term - {value}
            if remaining:
                rest.append(remaining)
            else:
                fixed += 1
        if fixed < best:
            best = min(best, fixed + minimum(rest))
        if best == 0:
            break
    return best


def decision(item, p, upper):
    m, b, order, fixes = item
    d, weight, a = order[0]
    _, _, bz, br = fixes[b]
    edge = 1 if upper else -1

    def square(track, distance, endpoint, sb, st):
        # Infer the original horizontal dot product and rescale both vectors.
        _, _, z, r = fixes[track]
        height = (z - bz)**2
        twice_dot = r*r + br*br + height - Q(max(0, 2*distance + endpoint), 2)**2
        u, v = 100 + sb*p, 100 + st*p
        return 4 * ((r*v)**2 + (br*u)**2 - u*v*twice_dot + 10000*height)

    # Fix B and its printed nearest. Avoiding a switch then imposes a
    # separate sign constraint (or none, or impossibility) on each rival.
    keep = []
    example = None
    for sb, sa in itertools.product((-1, 1), repeat=2):
        incumbent = square(a, d, edge, sb, sa)
        conditions = {sb*(b+1), sa*(a+1)}
        possible = True
        for e, _, c in order[1:]:
            staying = []
            for sc in (-1, 1):
                rival = square(c, e, -edge, sb, sc)
                if not upper and sb == sa == sc:
                    # Restore scale on the vertical component.
                    extra = 4*((100 + sb*p)**2 - 10000)
                    if (rival + extra*(fixes[c][2] - bz)**2 <
                            incumbent + extra*(fixes[a][2] - bz)**2):
                        raise RuntimeError("isotropic control changed")
                if rival > incumbent or (not upper and rival == incumbent):
                    staying.append(sc)
                elif example is None:
                    example = (m, b, a, c, d, e, 100+sb*p, 100+sa*p,
                               100+sc*p, incumbent, rival)
            if not staying:
                possible = False
            elif len(staying) == 1:
                conditions.add(staying[0]*(c+1))
        if possible:
            keep.append(frozenset(conditions))
    return keep, example


def count(entries, p, upper):
    constraints = []
    switch = Q(0)
    low = high = active = 0
    w_different = w_shared = Q(0)
    witness = None
    for item in entries:
        keep, example = decision(item, p, upper)
        witness = witness or example
        probability = 1 - sum(Q(1, 2**len(term)) for term in keep)
        if not probability:
            continue
        active += 1
        constraints.extend(keep)
        # All high meets a conjunction exactly when every literal is positive.
        flip_high = int(all(min(term) < 0 for term in keep))
        flip_low = int(all(max(term) > 0 for term in keep))
        high += flip_high
        low += flip_low
        switch += probability
        w_different += item[2][0][1] * probability
        w_shared += item[2][0][1] * Q(flip_low + flip_high, 2)
    worst = active - minimum(constraints)
    if not p and not upper and (switch or worst):
        raise RuntimeError("zero control changed")
    return (switch, Q(low+high, 2), worst, max(low, high),
            w_different, w_shared, witness)


def aggregate(records):
    return tuple(map(sum, zip(*records)))


def difference(data):
    return [(data[1]-data[4])*100/data[0], (data[2]-data[3])*100/data[0]]


def decimals(values):
    return [format(float(x), ".6f") for x in values]


def report(tasks, groups, p, name):
    by_date = defaultdict(list)
    by_site = defaultdict(list)
    mass = []
    witness = None
    for (site, rec), items in tasks.items():
        if name == "clean" and site in SITES[:2]:
            continue
        if name == "current":
            items = [q for q in items if all(f[0] == 0 for f in q[3].values())]
        if not items:
            continue
        left = count(items, p, False)
        right = count(items, p, True)
        if witness is None and left[-1] is not None:
            witness = (site, rec, *left[-1])
        values = [len(items)]
        for pair in zip(left[:4], right[:4]):
            values.extend(pair)
        by_date[groups[rec[:8]]].append(values)
        by_site[site].append(values)
        mass.append([sum(q[2][0][1] for q in items), left[4], right[4], left[5], right[5]])
    group_totals = {k: aggregate(v) for k, v in by_date.items()}
    all_data = aggregate(aggregate(v) for v in by_site.values())
    print("test", p, name, "files", len(mass), "groups", len(by_date),
          *all_data, *decimals(difference(all_data)))
    if p != 15 or name != "all":
        return
    for k in sorted(by_site):
        print("recorder", k, *aggregate(by_site[k]))
    for k in sorted(group_totals):
        print("encounter", k, *group_totals[k])
    print("witness", *(witness if witness else ("none",)))
    wt = aggregate(mass)
    print("weights", *wt, *decimals(v * 100/wt[0] for v in wt[1:]))
    contrasts = [difference(v) for v in group_totals.values()]
    print("equal", *decimals(sum(col)/len(contrasts) for col in zip(*contrasts)))
    leave = []
    if len(contrasts) > 1:
        for drop in group_totals:
            kept = aggregate(v for k, v in group_totals.items() if k != drop)
            leave.append(difference(kept))
        print("omissions", *decimals(v for col in zip(*leave) for v in [min(col), max(col)]))
    result = "inconclusive"
    if len(contrasts) >= 5 and all_data[0] >= 100:
        if difference(all_data)[1] < 10:
            result = "failed"
        elif all(v[0] >= 10 for v in leave + [difference(all_data)]):
            result = "supported"
    print("verdict", result)


if __name__ == "__main__":
    queries, encounters = load()
    print("columns N E_low E_high common_low common_high max_low max_high common_max_low common_max_high")
    for params in [(0, "all"), (5, "all"), (10, "all"), (15, "all"),
                   (15, "clean"), (15, "current")]:
        report(queries, encounters, *params)
