#!/usr/bin/env python3
"""Second count of "climb after a stop", written from plan.md alone. It imports nothing from climb_after_stop.py.

    python3 -I experiments/climb-after-stop/recount.py            counts everything again and compares with results.json
    python3 -I recount.py path/to/experiments/climb-after-stop    the same from a copy of this file kept elsewhere

What differs from the first program: the tables are split by hand (no csv module), depths are whole decimetres, and every
sum of products, every fit, every resample and every p-value is exact (integers and fractions). A float appears only when
a finished number is printed or compared, and for the mean and spread of the decoys and of the deals.
Prints PASS if every number agrees with results.json, else FAIL.
"""
import hashlib
import json
import sys
from decimal import Decimal
from fractions import Fraction
from math import gcd, lcm
from pathlib import Path

HOME = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
TABLES = HOME.parent / "adeon"
YEARS = [
    ("2017-2018", "corrected/season-minutes.csv", "season-pairs.csv",
     "10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306", "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0"),
    ("2018-2019", "corrected/first-minutes.csv", "first-pairs.csv",
     "0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267", "f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb"),
    ("2019-2020", "corrected/vertical-minutes.csv", "heading-pairs.csv",
     "090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2", "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d"),
]
SEED, RESAMPLES, ROTATIONS, DEALS = 20261225, 4000, 200, 1999
K_STAR_DM = 180                                  # 18 m in decimetres
OWN, DEPTH, COMPANY, MOVE, CUE, CONTROL, CLIMB = 0, 1, 2, 3, 4, 5, 6   # the seven numbers of a case
MODEL = [OWN, DEPTH, COMPANY, MOVE, CONTROL, CUE]
WITHOUT_CUE = [OWN, DEPTH, COMPANY, MOVE, CONTROL]


class Draws:
    def __init__(self, seed):
        self.s = seed

    def __call__(self, n):
        self.s = (self.s * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        return (self.s >> 33) % n


def read(name, want):
    raw = (TABLES / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != want:
        sys.exit(f"FAIL: {name} is not the version of the plan")
    text = raw.decode("utf-8")
    if '"' in text:
        sys.exit(f"FAIL: {name} has quoted fields, this reader does not handle them")
    lines = [x for x in text.replace("\r", "").split("\n") if x]
    head = lines[0].split(",")
    for line in lines[1:]:
        cells = line.split(",")
        if len(cells) != len(head):
            sys.exit(f"FAIL: a row of {name} has {len(cells)} cells")
        yield dict(zip(head, cells))


def decimetres(text):
    q = Decimal(text) * 10
    if q != q.to_integral_value():
        sys.exit(f"FAIL: depth {text} has more than one decimal")
    return int(q)


def day_number(text):
    """Days since a fixed day for a date YYYYMMDD (civil calendar, own arithmetic)."""
    y, m, d = int(text[:4]), int(text[4:6]), int(text[6:8])
    y -= m <= 2
    era, yoe = y // 400, y % 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    return era * 146097 + yoe * 365 + yoe // 4 - yoe // 100 + doy


def load():
    """Per season: depth[(recording, whale)] = {minute: dm}, reach[(recording, whale)] = metres, day, minutes, mates."""
    out = []
    for season, minutes, pairs, h1, h2 in YEARS:
        depth, reach, day, length, whales, mates = {}, {}, {}, {}, {}, {}
        for r in read(minutes, h1):
            w = int(r["whale"])
            if str(w) != r["whale"]:
                sys.exit("FAIL: whale number not plain")
            depth.setdefault((r["recording"], w), {})[int(r["minute"])] = decimetres(r["depth"])
            reach.setdefault((r["recording"], w), {})[int(r["minute"])] = Fraction(Decimal(r["range"]))
            day[r["recording"]], length[r["recording"]] = r["station_day"], int(r["minutes"])
            whales.setdefault(r["recording"], set()).add(w)
        for r in read(pairs, h2):
            a, b = int(r["whale_a"]), int(r["whale_b"])
            if (r["recording"], a) in depth and (r["recording"], b) in depth:
                mates.setdefault((r["recording"], a), set()).add(b)
                mates.setdefault((r["recording"], b), set()).add(a)
        out.append(dict(name=season, depth=depth, reach=reach, day=day, length=length, whales=whales, mates=mates))
    return out


def find_cases(data, rising_dm=0):
    found = []
    for season in data:
        depth = season["depth"]
        for rec in sorted(season["whales"]):
            n = season["length"][rec]
            for me in sorted(season["whales"][rec]):
                d = depth[(rec, me)]
                for s in range(2, n - 1):
                    if not (s - 2 in d and s - 1 in d and s + 1 in d):
                        continue
                    company = [w for w in sorted(season["mates"].get((rec, me), ())) if s - 2 in depth[(rec, w)] and s - 1 in depth[(rec, w)]]
                    if not company:
                        continue
                    own, climb = d[s - 2] - d[s - 1], d[s - 1] - d[s + 1]
                    if abs(own) > 1500 or abs(climb) > 3000:
                        continue
                    rise = {w: depth[(rec, w)][s - 2] - depth[(rec, w)][s - 1] for w in company}
                    gone = [w for w in company if s not in depth[(rec, w)]]
                    level = [w for w in gone if rise[w] >= rising_dm]
                    run = 2
                    while s - 1 - run in d:
                        run += 1
                    found.append(dict(
                        key=f"{rec}|{me}|{s}", season=season["name"], day=season["day"][rec], rec=rec, minute=s, length=n,
                        own=own, depth=d[s - 1], company=len(company), move_sum=sum(rise.values()),
                        cue=int(bool(level)), control=int(bool(gone) and not level), climb=climb,
                        one_minute=d[s] - d[s + 1] if s in d else None,
                        for_good=any(all(t not in depth[(rec, w)] for t in range(s, n)) for w in level),
                        beside_new=any(min(depth[(rec, w)]) in (s, s + 1) for w in season["whales"][rec] if w != me),
                        run=run,
                        apart=min((abs(season["reach"][(rec, me)][s - 1] - season["reach"][(rec, w)][s - 1]) for w in level), default=None),
                    ))
    return found


def name_encounters(days):
    by_site = {}
    for d in set(days):
        by_site.setdefault(d[:3], []).append((day_number(d[3:11]), d))
    out = {}
    for site, items in by_site.items():
        items.sort()
        for i, (num, d) in enumerate(items):
            out[d] = out[items[i - 1][1]] if i and num - items[i - 1][0] <= 2 else d
    return out


def numbers(cases, scale):
    """Seven whole numbers a case. The company's mean last climb is move_sum / company; times `scale` it is whole."""
    return [[c["own"], c["depth"], c["company"], c["move_sum"] * (scale // c["company"]), c["cue"], c["control"], c["climb"]] for c in cases]


def products(vectors, centre, group):
    """{group: 7 x 7 whole numbers} = q^2 x the sums of products of the columns less the mean of their centring unit."""
    size, total = {}, {}
    for v, c in zip(vectors, centre):
        size[c] = size.get(c, 0) + 1
        t = total.setdefault(c, [0] * 7)
        for i in range(7):
            t[i] += v[i]
    q = lcm(*size.values())
    cell = {}
    for v, c, g in zip(vectors, centre, group):
        n, s, p = cell.setdefault((g, c), [0, [0] * 7, [[0] * 7 for _ in range(7)]])
        cell[(g, c)][0] = n + 1
        for i in range(7):
            vi = v[i]
            s[i] += vi
            if vi:
                row = p[i]
                for j in range(i, 7):
                    row[j] += vi * v[j]
    out = {}
    for (g, c), (n, s, p) in cell.items():
        m = out.setdefault(g, [[0] * 7 for _ in range(7)])
        f, t = q // size[c], total[c]
        for i in range(7):
            for j in range(i, 7):
                m[i][j] += q * q * p[i][j] - q * f * (t[i] * s[j] + t[j] * s[i]) + n * f * f * t[i] * t[j]
    for m in out.values():
        for i in range(7):
            for j in range(i):
                m[i][j] = m[j][i]
    return out


def plus(a, b, sign=1):
    return [[a[i][j] + sign * b[i][j] for j in range(7)] for i in range(7)]


def summed(parts):
    m = [[0] * 7 for _ in range(7)]
    for p in parts.values():
        m = plus(m, p)
    return m


def fit(m, cols=MODEL, y=CLIMB, need=0):
    """Exact least squares from whole sums of products: fractions for the coefficients from position `need` on (None before
    it), or None if the columns do not determine the fit. Fraction-free elimination: every division below is exact."""
    n = len(cols)
    a = [[m[i][j] for j in cols] + [m[i][y]] for i in cols]
    before = 1
    for c in range(n):
        row = next((r for r in range(c, n) if a[r][c]), None)
        if row is None:
            return None
        a[c], a[row] = a[row], a[c]
        top, pivot = a[c], a[c][c]
        for r in range(c + 1, n):
            low, f = a[r], a[r][c]
            a[r] = [0] * (c + 1) + [(low[k] * pivot - f * top[k]) // before for k in range(c + 1, n + 1)]
        before = pivot
    b = [None] * n
    for c in range(n - 1, need - 1, -1):
        b[c] = Fraction(a[c][n] - sum(a[c][k] * b[k] for k in range(c + 1, n)), a[c][c])
    return b


def lighter(parts):
    """The same matrices divided by the largest whole number that divides every entry. A fit does not change."""
    g = gcd(*(x for m in parts.values() for row in m for x in row))
    return {k: [[x // g for x in row] for row in m] for k, m in parts.items()} if g > 1 else parts


def resample(parts, seed, cols=MODEL, y=CLIMB, which=(-1,)):
    """Percentile interval over groups drawn with replacement, for the coefficients at `which`. [(low, high)], valid."""
    parts = lighter(parts)
    names, draw, got = sorted(parts), Draws(seed), []
    flat = [[x for row in parts[g] for x in row] for g in names]
    need = min(w % len(cols) for w in which)
    for _ in range(RESAMPLES):
        count = [0] * len(names)
        for _ in names:
            count[draw(len(names))] += 1
        s = [0] * 49
        for k, times in enumerate(count):
            if times:
                s = [x + times * z for x, z in zip(s, flat[k])]
        b = fit([s[7 * i:7 * i + 7] for i in range(7)], cols, y, need)
        if b is not None:
            got.append([b[w] for w in which])
    n, out = len(got), []
    for k in range(len(which)):
        v = sorted(g[k] for g in got)
        out.append((v[int(Fraction(25, 1000) * n)], v[-((-975 * n) // 1000) - 1]))
    return out, n


def estimate(vectors, recs, groups, seed, cols=MODEL, y=CLIMB, cue=CUE):
    parts = products(vectors, recs, groups)
    b = fit(summed(parts), cols, y)
    if b is None:
        return None
    (interval,), valid = resample(parts, seed, cols, y)
    return dict(estimate=b[-1] / 10, low=interval[0] / 10, high=interval[1] / 10, cases=len(vectors), a=sum(v[cue] for v in vectors),
                groups=len(parts), valid_resamples=valid)


def spread(values):
    """Mean and standard deviation in metres. Taken in floats: a sum of 1,999 unlike fractions has a huge denominator."""
    v = [float(x) / 10 for x in values]
    mean = sum(v) / len(v)
    return mean, (sum((x - mean) ** 2 for x in v) / (len(v) - 1)) ** 0.5


def main():
    data = load()
    cases = find_cases(data)
    scale = lcm(*{c["company"] for c in cases})
    vec = numbers(cases, scale)
    recs = [c["rec"] for c in cases]
    enc = name_encounters(c["day"] for c in cases)
    groups = [enc[c["day"]] for c in cases]
    mine = {}

    # the cases
    mine["cases"] = len(cases)
    mine["a"], mine["b"] = sum(c["cue"] for c in cases), sum(c["control"] for c in cases)
    mine["encounters"] = len(set(groups))
    mine["ids_sha256"] = hashlib.sha256("\n".join(f"{c['key']}|{c['cue']}{c['control']}" for c in cases).encode()).hexdigest()
    print(f"cases {mine['cases']}, A {mine['a']}, B {mine['b']}, encounters {mine['encounters']}, station-days {len({c['day'] for c in cases})}, "
          f"recordings {len(set(recs))}, listeners {len({(c['rec'], c['key'].split('|')[1]) for c in cases})}")

    # the estimate and its interval
    parts = products(vec, recs, groups)
    whole = summed(parts)
    coef = fit(whole)
    beta = coef[-1]
    (ia, ib), valid = resample(parts, SEED, which=(-1, MODEL.index(CONTROL)))
    mine.update(estimate=beta / 10, low=ia[0] / 10, high=ia[1] / 10, valid_resamples=valid,
                b_estimate=coef[MODEL.index(CONTROL)] / 10, b_low=ib[0] / 10, b_high=ib[1] / 10)
    print(f"beta {float(beta) / 10:+.6f} m ({float(ia[0]) / 10:+.6f} to {float(ia[1]) / 10:+.6f}), {valid} resamples; "
          f"B {float(mine['b_estimate']):+.6f} ({float(ib[0]) / 10:+.6f} to {float(ib[1]) / 10:+.6f})")

    # decoy stops from another station-day
    stops, pools_by, where = {}, {}, {}
    for season in data:
        for rec in sorted(season["whales"]):
            a, b = set(), set()
            for w in season["whales"][rec]:
                if (rec, w) in season["mates"]:
                    d = season["depth"][(rec, w)]
                    for m in range(2, season["length"][rec] - 1):
                        if m - 2 in d and m - 1 in d and m not in d:
                            (a if d[m - 2] - d[m - 1] >= 0 else b).add(m)
            stops[rec] = (a, b - a)
            where[rec] = (season["name"], season["day"][rec][:3], season["length"][rec], season["day"][rec])
            pools_by.setdefault(where[rec][:3], []).append(rec)
    with_case = sorted(set(recs), key=lambda r: (where[r][0], r))
    pool = {r: [x for x in pools_by[where[r][:3]] if where[x][3] != where[r][3]] for r in with_case}
    draw, got, sizes, skipped = Draws(SEED + 1), [], [], 0
    for _ in range(ROTATIONS):
        donor = {r: pool[r][draw(len(pool[r]))] for r in with_case if pool[r]}
        keep = [i for i, c in enumerate(cases) if c["rec"] in donor]
        dv = []
        for i in keep:
            a, b = stops[donor[cases[i]["rec"]]]
            dv.append(vec[i][:CUE] + [int(cases[i]["minute"] in a), int(cases[i]["minute"] in b), vec[i][CLIMB]])
        z = fit(summed(products(dv, [recs[i] for i in keep], ["all"] * len(keep))), need=5)
        if z is None:
            skipped += 1
        else:
            got.append(z[-1])
            sizes.append(sum(v[CUE] for v in dv))
    mean, sd = spread(got)
    mine["decoys"] = dict(rotations=len(got), skipped=skipped, mean=mean, sd=sd, low=min(got) / 10, high=max(got) / 10,
                          at_or_above=sum(v >= beta for v in got), p=Fraction(1 + sum(v >= beta for v in got), 1 + len(got)),
                          mean_decoy_a=Fraction(sum(sizes), len(sizes)))
    q = mine["decoys"]
    print(f"decoys: {q['rotations']} rotations, {float(q['mean_decoy_a']):.1f} decoy A, mean {mean:+.4f}, sd {sd:.4f}, {q['at_or_above']} at or above, p {float(q['p']):.4f}")

    # the flags dealt again inside each recording. Only the products of a flag with the other five columns change.
    q2 = lcm(*{recs.count(r) for r in set(recs)}) ** 2
    seats = {}
    for i, r in enumerate(recs):
        seats.setdefault(r, []).append(i)
    others = [OWN, DEPTH, COMPANY, MOVE, CLIMB]
    real = {f: [sum(v[f] * v[x] for v in vec) for x in others] for f in (CUE, CONTROL)}
    draw, got = Draws(SEED + 2), []
    for _ in range(DEALS):
        flags = [(v[CUE], v[CONTROL]) for v in vec]
        for idx in seats.values():
            for i in range(len(idx) - 1, 0, -1):
                j = draw(i + 1)
                flags[idx[i]], flags[idx[j]] = flags[idx[j]], flags[idx[i]]
        m = [row[:] for row in whole]
        for k, f in enumerate((CUE, CONTROL)):
            dealt = [0] * 5
            for v, fl in zip(vec, flags):
                if fl[k]:
                    for n, x in enumerate(others):
                        dealt[n] += v[x]
            for n, x in enumerate(others):
                m[f][x] = m[x][f] = whole[f][x] + q2 * (dealt[n] - real[f][n])
        got.append(fit(m, need=5)[-1])
    mean, sd = spread(got)
    mine["deals"] = dict(deals=DEALS, mean=mean, sd=sd, low=min(got) / 10, high=max(got) / 10, at_or_above=sum(v >= beta for v in got),
                         p=Fraction(1 + sum(v >= beta for v in got), 1 + DEALS))
    q = mine["deals"]
    print(f"deals: mean {mean:+.4f}, sd {sd:.4f}, {q['at_or_above']} at or above, p {float(q['p']):.4f}")

    # each encounter left out, and its forecast from the others
    def squared_error(m, b, cols):
        return m[CLIMB][CLIMB] - 2 * sum(b[i] * m[c][CLIMB] for i, c in enumerate(cols)) + sum(
            b[i] * b[j] * m[c][e] for i, c in enumerate(cols) for j, e in enumerate(cols))

    left, e0, e1 = [], Fraction(0), Fraction(0)
    for g in sorted(parts):
        rest = plus(whole, parts[g], -1)
        b1, b0 = fit(rest), fit(rest, WITHOUT_CUE)
        left.append(b1[-1])
        e0, e1 = e0 + squared_error(parts[g], b0, WITHOUT_CUE), e1 + squared_error(parts[g], b1, MODEL)
    mine["left_out"] = dict(low=min(left) / 10, high=max(left) / 10, above_zero=sum(v > 0 for v in left), encounters=len(left))
    mine["forecast"] = dict(sse_without=e0 / q2 / 100, sse_with=e1 / q2 / 100, gain=1 - e1 / e0)
    print(f"left out: {float(min(left)) / 10:+.4f} to {float(max(left)) / 10:+.4f}, {mine['left_out']['above_zero']} above 0; "
          f"forecast gain {100 * float(mine['forecast']['gain']):+.5f}%")

    # without the heaviest encounter, and by season
    load_a = {}
    for c, g in zip(cases, groups):
        load_a[g] = load_a.get(g, 0) + c["cue"]
    heavy = min(load_a, key=lambda g: (-load_a[g], g))

    def part(keep, seed, change=lambda i: vec[i], cols=MODEL, y=CLIMB, centre=None, group=None):
        k = [i for i in range(len(cases)) if keep(cases[i])]
        return estimate([change(i) for i in k], [(centre or recs)[i] for i in k], [(group or groups)[i] for i in k], seed, cols, y)

    mine["without_heaviest"] = dict(part(lambda c: enc[c["day"]] != heavy, SEED + 3), left_out=heavy)
    mine["seasons"] = {s[0]: part(lambda c, s=s: c["season"] == s[0], SEED + 4 + n) for n, s in enumerate(YEARS)}
    for label, q in [("without " + heavy, mine["without_heaviest"])] + list(mine["seasons"].items()):
        print(f"{label}: {float(q['estimate']):+.4f} ({float(q['low']):+.4f} to {float(q['high']):+.4f}), {q['a']} A in {q['cases']} cases, {q['groups']} groups")

    confirmed = (ia[0] > 0 and mine["decoys"]["p"] < Fraction(25, 1000) and mine["deals"]["p"] < Fraction(25, 1000)
                 and all(q is not None and q["estimate"] > 0 for q in mine["seasons"].values())
                 and mine["without_heaviest"]["estimate"] > 0 and mine["forecast"]["gain"] > 0)
    mine["verdict"] = "CONFIRMED" if confirmed else "REFUTED" if ia[1] < K_STAR_DM else "INCONCLUSIVE"
    print("verdict", mine["verdict"])

    # the fourteen readings without a vote, seeds S+10 on in the order of the plan
    everyone = lambda c: True
    side, seed = {}, SEED + 10
    side["any_stop"] = part(everyone, seed, lambda i: vec[i][:CUE] + [vec[i][CUE] + vec[i][CONTROL], 0, vec[i][CLIMB]], [OWN, DEPTH, COMPANY, MOVE, CUE])
    c18 = find_cases(data, 180)
    side["rising_18"] = estimate(numbers(c18, scale), [c["rec"] for c in c18], [enc[c["day"]] for c in c18], seed + 1)
    side["pooled"] = part(everyone, seed + 2, centre=["all"] * len(cases))
    side["station_days"] = part(everyone, seed + 3, group=[c["day"] for c in cases])
    side["raw"] = part(everyone, seed + 4, cols=[CONTROL, CUE])
    side["strict"] = part(lambda c: c["one_minute"] is not None, seed + 5, lambda i: vec[i][:CLIMB] + [cases[i]["one_minute"]])
    side["before"] = part(everyone, seed + 6, cols=[DEPTH, COMPANY, MOVE, CONTROL, CUE], y=OWN)
    side["for_good"] = part(lambda c: not c["cue"] or c["for_good"], seed + 7)
    side["no_new"] = part(lambda c: not (c["cue"] and c["beside_new"]), seed + 8)
    side["heard"] = part(everyone, seed + 9, lambda i: vec[i][:COMPANY] + [cases[i]["run"]] + vec[i][MOVE:])
    side["short"] = part(lambda c: c["length"] <= 5, seed + 10)
    side["long"] = part(lambda c: c["length"] > 5, seed + 11)
    gaps = sorted(c["apart"] for c in cases if c["cue"])
    median = gaps[len(gaps) // 2]
    side["near"] = part(lambda c: not c["cue"] or c["apart"] <= median, seed + 12)
    side["far"] = part(lambda c: not c["cue"] or c["apart"] > median, seed + 13)
    for k, q in side.items():
        print(f"  {k}: {float(q['estimate']):+.4f} ({float(q['low']):+.4f} to {float(q['high']):+.4f}), {q['a']} A in {q['cases']} cases, {q['groups']} groups")

    lost = {"A": [0, 0], "B": [0, 0], "N": [0, 0]}
    for season in data:
        for (rec, me), d in season["depth"].items():
            for s in range(2, season["length"][rec] - 1):
                if s - 2 in d and s - 1 in d:
                    company = [w for w in season["mates"].get((rec, me), ()) if s - 2 in season["depth"][(rec, w)] and s - 1 in season["depth"][(rec, w)]]
                    gone = [w for w in company if s not in season["depth"][(rec, w)]]
                    if company:
                        kind = "N" if not gone else "A" if any(season["depth"][(rec, w)][s - 2] >= season["depth"][(rec, w)][s - 1] for w in gone) else "B"
                        lost[kind][0] += 1
                        lost[kind][1] += s + 1 not in d
    print("  no depth in minute s+1: " + ", ".join(f"{lost[k][1]} of {lost[k][0]} ({k})" for k in "ABN"))

    # compare with the first program
    file = HOME / "results.json"
    if not file.exists():
        print("no results.json beside this program: nothing to compare with")
        return
    theirs, bad, checked = json.loads(file.read_text()), [], [0]

    def same(label, a, b):
        checked[0] += 1
        if isinstance(a, (Fraction, float)) and not isinstance(b, str):
            ok = abs(float(a) - b) <= 1e-6 * max(1.0, abs(b))
        else:
            ok = a == b
        if not ok:
            bad.append(f"{label}: here {float(a) if isinstance(a, Fraction) else a}, there {b}")

    p = theirs["primary"]
    for k in ("cases", "a", "b", "encounters", "ids_sha256", "estimate", "low", "high", "valid_resamples"):
        same("primary " + k, mine[k], p[k])
    for k in ("estimate", "low", "high"):
        same("sinking stop " + k, mine["b_" + k], p["sinking_stop"][k])
    for block in ("decoys", "deals", "left_out", "forecast", "without_heaviest"):
        for k, v in mine[block].items():
            same(f"{block} {k}", v, theirs[block][k])
    for s, q in mine["seasons"].items():
        for k, v in q.items():
            same(f"{s} {k}", v, theirs["seasons"][s][k])
    same("verdict", mine["verdict"], theirs["verdict"])
    there = theirs["sensitivity"][0] if isinstance(theirs["sensitivity"], list) else theirs["sensitivity"]
    for name, q in side.items():
        for k, v in q.items():
            same(f"{name} {k}", v, there[name][k])
    same("median range difference", median, there["median_range_difference_m"])
    for k, t in (("A", "after_a"), ("B", "after_b"), ("N", "otherwise")):
        same("no depth " + t, lost[k], there["no_depth_in_minute_after"][t])
    for line in bad:
        print("DIFFERENT  " + line)
    print(f"{checked[0] - len(bad)} of {checked[0]} numbers agree with results.json")
    print("PASS" if not bad else "FAIL")
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
