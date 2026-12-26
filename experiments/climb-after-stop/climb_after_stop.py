#!/usr/bin/env python3
"""Climb after a stop: when the depth track of a neighbour that was not sinking ends, does a hunting sperm whale climb in the next two minutes?

    python3 -I experiments/climb-after-stop/climb_after_stop.py design    checksums, units, support and precision. The stops are dealt
                                                                          at random inside each recording: no real score is computed
    python3 -I experiments/climb-after-stop/climb_after_stop.py score     the frozen test, writes results.json, encounters.csv and output.txt

Standard library only. Reads nine tables that are already in this repository (experiments/adeon). Every rule is in plan.md.
"""
import csv
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADEON = HERE.parent / "adeon"
SEASONS = (                                 # name, minute table, pair table
    ("2017-2018", "corrected/season-minutes.csv", "season-pairs.csv"),
    ("2018-2019", "corrected/first-minutes.csv", "first-pairs.csv"),
    ("2019-2020", "corrected/vertical-minutes.csv", "heading-pairs.csv"),
)
SHA256 = {
    "corrected/season-minutes.csv": "10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306",
    "corrected/first-minutes.csv": "0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267",
    "corrected/vertical-minutes.csv": "090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2",
    "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "first-pairs.csv": "f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb",
    "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "corrected/season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44",     # unit checks only
    "corrected/heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",    # unit checks only
    "corrected/vertical-forecasts.csv": "dea95a93535869449cab0834752a74f495b124d1ed64f29826623042e5adeb35",  # unit checks only
}
LANDER = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0)   # m, from experiments/adeon/formation.py
ASCENT = 72.0                               # m in 60 s at 1.2 m/s
K_STAR = ASCENT / 4                         # 18 m: one listener in four on a steady ascent for the last of the two minutes
FAST = 150.0                                # m in a minute: 2.5 m/s, the cap of the tables' own fit
BOOT, ROTATIONS, DEALS, SEED = 4000, 200, 1999, 20261225
P, D, K, M, A, B, Y = range(7)              # columns of one case
FULL, BASE = (P, D, K, M, B, A), (P, D, K, M, B)   # the coefficient of A comes last


class Lcg:
    """64-bit linear congruential generator, written out in plan.md so that a second program can repeat every draw."""

    def __init__(self, seed):
        self.state = seed

    def below(self, n):
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) % 2 ** 64
        return (self.state >> 33) % n


def load():
    """seasons[name] = dict(rec={recording: {whale: {minute: (depth, range)}}}, day, length, pairs={(recording, whale): set of whales})"""
    for name, want in SHA256.items():
        if hashlib.sha256((ADEON / name).read_bytes()).hexdigest() != want:
            sys.exit(f"{name} differs from the version of the plan")
    out = {}
    for season, minutes, pairs in SEASONS:
        rec, day, length, near = {}, {}, {}, {}
        with open(ADEON / minutes, newline="") as f:
            for r in csv.DictReader(f):
                rec.setdefault(r["recording"], {}).setdefault(r["whale"], {})[int(r["minute"])] = (float(r["depth"]), float(r["range"]))
                day[r["recording"]], length[r["recording"]] = r["station_day"], int(r["minutes"])
        with open(ADEON / pairs, newline="") as f:
            for r in csv.DictReader(f):
                w = rec.get(r["recording"], {})
                if r["whale_a"] in w and r["whale_b"] in w:
                    near.setdefault((r["recording"], r["whale_a"]), set()).add(r["whale_b"])
                    near.setdefault((r["recording"], r["whale_b"]), set()).add(r["whale_a"])
        out[season] = dict(rec=rec, day=day, length=length, pairs=near)
    return out


def cases(seasons, rising=0.0):
    """Every case, in the order season, recording, whale, minute. `row` holds (p, D, k, M, A, B, Y); see plan.md."""
    out = []
    for season, _, _ in SEASONS:
        s = seasons[season]
        for name in sorted(s["rec"]):
            whales, n = s["rec"][name], s["length"][name]
            for lis in sorted(whales, key=int):
                d = whales[lis]
                for m in range(2, n - 1):
                    if m - 2 not in d or m - 1 not in d or m + 1 not in d:
                        continue
                    company = [w for w in sorted(s["pairs"].get((name, lis), ()), key=int) if m - 2 in whales[w] and m - 1 in whales[w]]
                    if not company:
                        continue
                    p, y = d[m - 2][0] - d[m - 1][0], d[m - 1][0] - d[m + 1][0]
                    if abs(p) > FAST or abs(y) > 2 * FAST:
                        continue
                    rise = {w: whales[w][m - 2][0] - whales[w][m - 1][0] for w in company}
                    stopped = [w for w in company if m not in whales[w]]
                    up = [w for w in stopped if rise[w] >= rising]
                    heard = 2
                    while m - 1 - heard in d:
                        heard += 1
                    out.append(dict(
                        id=f"{name}|{lis}|{m}", season=season, day=s["day"][name], recording=name, minute=m, length=n,
                        row=(p, d[m - 1][0] / 100, float(len(company)), sum(rise.values()) / len(company), float(bool(up)), float(bool(stopped) and not up), y),
                        strict=d[m][0] - d[m + 1][0] if m in d else None,
                        for_good=any(all(t not in whales[w] for t in range(m, n)) for w in up),
                        new=any(min(whales[w]) in (m, m + 1) for w in whales if w != lis),
                        heard=float(heard),
                        apart=min((abs(d[m - 1][1] - whales[w][m - 1][1]) for w in up), default=None),
                    ))
    return out


def stop_minutes(seasons):
    """For the decoys: per recording, the minutes in which the depth track of a whale that is in a listed pair ends, by kind (A, B)."""
    out = {}
    for season, _, _ in SEASONS:
        s = seasons[season]
        for name, whales in s["rec"].items():
            a, b = set(), set()
            for w, d in whales.items():
                if (name, w) in s["pairs"]:
                    for m in range(2, s["length"][name] - 1):
                        if m - 2 in d and m - 1 in d and m not in d:
                            (a if d[m - 2][0] - d[m - 1][0] >= 0 else b).add(m)
            out[name] = (a, b - a)
    return out


def centre(rows, groups):
    """Each row less the mean of its group (its recording, or one group for all)."""
    mean = {}
    for z, g in zip(rows, groups):
        m = mean.setdefault(g, [0.0] * 7 + [0])
        for i in range(7):
            m[i] += z[i]
        m[7] += 1
    return [tuple(z[i] - mean[g][i] / mean[g][7] for i in range(7)) for z, g in zip(rows, groups)]


def moments(rows):
    s = [[0.0] * 7 for _ in range(7)]
    for z in rows:
        for i in range(7):
            zi = z[i]
            if zi:
                for j in range(i, 7):
                    s[i][j] += zi * z[j]
    for i in range(7):
        for j in range(i):
            s[i][j] = s[j][i]
    return s


def add(a, b, sign=1.0):
    return [[a[i][j] + sign * b[i][j] for j in range(7)] for i in range(7)]


def solve(s, cols=FULL):
    """Least squares of Y on `cols` from a matrix of moments of centred rows, or None if the columns do not determine it."""
    n = len(cols)
    a = [[s[i][j] for j in cols] + [s[i][Y]] for i in cols]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(a[r][c]))
        if abs(a[piv][c]) < 1e-9 * max(1.0, abs(s[cols[c]][cols[c]])):
            return None
        a[c], a[piv] = a[piv], a[c]
        for r in range(c + 1, n):
            f = a[r][c] / a[c][c]
            if f:
                for k in range(c, n + 1):
                    a[r][k] -= f * a[c][k]
    b = [0.0] * n
    for c in range(n - 1, -1, -1):
        b[c] = (a[c][n] - sum(a[c][k] * b[k] for k in range(c + 1, n))) / a[c][c]
    return b


def by_group(rows, groups):
    got = {}
    for z, g in zip(rows, groups):
        got.setdefault(g, []).append(z)
    return {g: moments(got[g]) for g in sorted(got)}


def total(per):
    s = [[0.0] * 7 for _ in range(7)]
    for m in per.values():
        s = add(s, m)
    return s


def bootstrap(per, rng, n=BOOT, cols=FULL, which=-1):
    """Percentile interval of one coefficient over groups drawn with replacement. Returns (low, high, valid draws)."""
    names, got = list(per), []
    for _ in range(n):
        s = [[0.0] * 7 for _ in range(7)]
        for _ in names:
            s = add(s, per[names[rng.below(len(names))]])
        b = solve(s, cols)
        if b is not None:
            got.append(b[which])
    got.sort()
    return got[int(0.025 * len(got))], got[math.ceil(0.975 * len(got)) - 1], len(got)


def with_flags(rows, flags):
    return [z[:A] + f + z[Y:] for z, f in zip(rows, flags)]


def deal(rows, recs, rng):
    """The (A, B) flags of the cases of each recording in a random order (Fisher-Yates from the end), recordings in order of first case."""
    flags, at = [z[A:Y] for z in rows], {}
    for i, r in enumerate(recs):
        at.setdefault(r, []).append(i)
    for idx in at.values():
        for i in range(len(idx) - 1, 0, -1):
            j = rng.below(i + 1)
            flags[idx[i]], flags[idx[j]] = flags[idx[j]], flags[idx[i]]
    return flags


def encounters(days):
    """Station-days of one site whose dates are at most two days apart, chained, are one encounter, named after its first day."""
    out, last = {}, {}
    for d in sorted(set(days)):
        site, when = d[:3], date(int(d[3:7]), int(d[7:9]), int(d[9:11]))
        out[d] = last[site][1] if site in last and (when - last[site][0]).days <= 2 else d
        last[site] = (when, out[d])
    return out


def unit_checks(seasons, say):
    """Units and signs of every column this test inherits. Uses no stop and no case."""
    ok = True

    def check(label, passed, detail):
        nonlocal ok
        ok &= passed
        say(f"  {'PASS' if passed else 'FAIL'}  {label}: {detail}")

    seen, steps = {}, {}
    for season, _, _ in SEASONS:
        s = seasons[season]
        depth = [(v[0], LANDER[s["day"][n][:3]]) for n, w in s["rec"].items() for d in w.values() for v in d.values()]
        far = [v[1] for w in s["rec"].values() for d in w.values() for v in d.values()]
        below = sum(z > lander + 40 for z, lander in depth)
        check(f"{season} depth is metres below the surface", all(0 < z < 1000 for z, _ in depth) and below <= 0.01 * len(depth),
              f"{min(z for z, _ in depth):.1f} to {max(z for z, _ in depth):.1f} m, {below} of {len(depth)} more than 40 m below the lander's depth")
        check(f"{season} range is metres, at most 3,500", all(0 < r <= 3500 for r in far), f"{min(far):.0f} to {max(far):.0f} m")
        check(f"{season} minute index below the length of the recording",
              all(0 <= m < s["length"][n] for n, w in s["rec"].items() for d in w.values() for m in d), f"lengths {sorted(set(s['length'].values()))} minutes")
        step = sorted(abs(d[m + 1][0] - d[m][0]) for w in s["rec"].values() for d in w.values() for m in d if m + 1 in d)
        steps[season] = step[len(step) // 2]
        fast = sum(v > FAST for v in step)
        check(f"{season} depth changes by less than {FAST:.0f} m a minute (2.5 m/s)", fast <= 0.01 * len(step),
              f"{fast} of {len(step)} steps are larger (largest {step[-1]:.1f} m), median {steps[season]:.1f} m. Cases with such a step are left out")
        for n in s["day"].values():
            seen.setdefault(n, set()).add(season)
    check("no station-day in two seasons", all(len(v) == 1 for v in seen.values()), f"{len(seen)} station-days")
    check("median step of a minute alike in the three seasons (within a factor 1.5)", max(steps.values()) <= 1.5 * min(steps.values()),
          ", ".join(f"{k} {v:.1f} m" for k, v in steps.items()))

    # windows against minutes: 30 s windows in 2019-2020 (minute k is windows 2k and 2k+1), 60 s windows in 2017-2018 (minute k is window k)
    for season, table, per in (("2017-2018", "corrected/season-windows.csv", 1), ("2019-2020", "corrected/heading-windows.csv", 2)):
        win = {}
        with open(ADEON / table, newline="") as f:
            for r in csv.DictReader(f):
                win.setdefault((r["recording"], r["whale"]), {})[int(r["window"])] = float(r["depth"])
        best = {}
        for trial in (1, 2):                                  # windows per minute
            diff = []
            for n, w in seasons[season]["rec"].items():
                for whale, d in w.items():
                    x = win.get((n, whale), {})
                    for m, v in d.items():
                        if all(trial * m + i in x for i in range(trial)):
                            diff.append(abs(sum(x[trial * m + i] for i in range(trial)) / trial - v[0]))
            diff.sort()
            best[trial] = (diff[len(diff) // 2], len(diff))
        check(f"{season} a window is {60 // per} s and a minute 60 s", best[per][0] < 15 and best[per][0] < 0.5 * best[3 - per][0],
              f"median |window depth - minute depth| {best[per][0]:.1f} m with {per} window(s) a minute ({best[per][1]} minutes), {best[3 - per][0]:.1f} m with {3 - per}")

    # speed x time against the change of depth: last_rate is m/s, positive down, over the 60 s before `second` (6 s left out)
    pairs, rec = [], seasons["2019-2020"]["rec"]
    with open(ADEON / "corrected/vertical-forecasts.csv", newline="") as f:
        for r in csv.DictReader(f):
            d, m = rec.get(r["recording"], {}).get(r["whale"], {}), int(r["second"]) // 60
            if m - 2 in d and m - 1 in d and m in d:
                pairs.append((float(r["last_rate"]) * 60, (d[m][0] - d[m - 2][0]) / 2, float(r["depth_m"]), d[m - 1][0]))
    sab, saa, sbb = (sum(x[i] * x[j] for x in pairs) for i, j in ((0, 1), (0, 0), (1, 1)))
    clear = [x for x in pairs if abs(x[0]) >= 30]
    same = sum(x[0] * x[1] > 0 for x in clear)
    check("2019-2020 rate x 60 s against the change of depth a minute", same >= 0.85 * len(clear) and 0.5 < sab / saa and sbb / sab < 2,
          f"same sign in {same} of {len(clear)} rows with 0.5 m/s or more. Change of depth = {sab / saa:.3f} to {sbb / sab:.3f} x rate x 60 s "
          f"(regressed either way, {len(pairs)} rows). 1 is expected; 0.5 or 2 if a minute were 30 or 120 s, negative if depth were height")
    off = sorted(abs(x[2] - x[3]) for x in pairs)
    check("2019-2020 depth_m of the forecast table against the minute table", off[len(off) // 2] < 15, f"median difference {off[len(off) // 2]:.1f} m")
    return ok


def support(cs, say):
    enc = encounters(c["day"] for c in cs)
    a, b = [c for c in cs if c["row"][A]], [c for c in cs if c["row"][B]]
    say(f"  cases {len(cs)}: {len(a)} after the stop of a neighbour that was not sinking (A), {len(b)} after the stop of a sinking one (B), {len(cs) - len(a) - len(b)} without a stop")
    say(f"  encounters {len({enc[c['day']] for c in cs})}, with A {len({enc[c['day']] for c in a})}; station-days {len({c['day'] for c in cs})}, with A {len({c['day'] for c in a})}")
    say(f"  recordings {len({c['recording'] for c in cs})}, with A {len({c['recording'] for c in a})}; listeners (recording and whale) {len({c['id'].rsplit('|', 1)[0] for c in cs})}")
    both = {}
    for c in cs:
        both.setdefault(c["recording"], set()).add(c["row"][A])
    mixed = {r for r, v in both.items() if len(v) == 2}
    say(f"  recordings that hold A and other cases: {len(mixed)}, with {sum(c['recording'] in mixed for c in a)} A cases, in {len({enc[c['day']] for c in cs if c['recording'] in mixed})} encounters")
    for season, _, _ in SEASONS:
        x = [c for c in cs if c["season"] == season]
        say(f"  {season}: cases {len(x)}, A {sum(c['row'][A] for c in x):.0f}, B {sum(c['row'][B] for c in x):.0f}, "
            f"encounters {len({enc[c['day']] for c in x})}, with A {len({enc[c['day']] for c in x if c['row'][A]})}")
    sites, count = {}, {}
    for c in a:
        sites[c["day"][:3]] = sites.get(c["day"][:3], 0) + 1
        count[enc[c["day"]]] = count.get(enc[c["day"]], 0) + 1
    say("  A by site: " + ", ".join(f"{k} {v}" for k, v in sorted(sites.items())))
    top = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))
    say("  heaviest encounters by A: " + ", ".join(f"{k} {v}" for k, v in top[:5]) + f" ({100 * top[0][1] / len(a):.0f}% in the first)")
    return top[0][0], enc


def design():
    lines = []

    def say(text=""):
        print(text)
        lines.append(text)

    seasons = load()
    say("Design run for experiments/climb-after-stop. The stops are dealt at random inside each recording. No real score is computed.")
    say()
    say(f"Checksums of {len(SHA256)} tables: PASS")
    say()
    say("Units and signs")
    ok = unit_checks(seasons, say)
    say(f"  all checks: {'PASS' if ok else 'FAIL'}")
    cs = cases(seasons)
    say()
    say("Support")
    _, enc = support(cs, say)
    rows, recs, groups = [c["row"] for c in cs], [c["recording"] for c in cs], [enc[c["day"]] for c in cs]
    y = sorted(z[Y] for z in rows)
    mean = sum(y) / len(y)
    sd = math.sqrt(sum((v - mean) ** 2 for v in y) / (len(y) - 1))
    say()
    say("Outcome of all cases together, with and without a stop (climb over two minutes, m)")
    say(f"  mean {mean:+.1f}, sd {sd:.1f}, quartiles {y[len(y) // 4]:+.1f} / {y[len(y) // 2]:+.1f} / {y[3 * len(y) // 4]:+.1f}; "
        f"climbing {sum(v > 0 for v in y)}, sinking {sum(v < 0 for v in y)}, level {sum(v == 0 for v in y)}; climbs of 36 m or more {sum(v >= 36 for v in y)}")
    say()
    say(f"Precision with the stops dealt at random inside each recording (seed {SEED}, 100 deals, {BOOT // 4} resamples of encounters each)")
    rng = Lcg(SEED)
    stats = {k: [] for k in ("none", "half", "full", "drop")}
    for _ in range(100):
        flags = deal(rows, recs, rng)
        idx = [i for i, f in enumerate(flags) if f[0]]
        for i in range(len(idx) - 1, 0, -1):                 # a random order of the dealt A cases, for the planted climbs
            j = rng.below(i + 1)
            idx[i], idx[j] = idx[j], idx[i]
        for label, share, drop in (("none", 0.0, 0), ("half", 0.125, 0), ("full", 0.25, 0), ("drop", 0.25, 1)):
            climbers = set(idx[:round(share * len(idx))])
            lost = set(idx[:round(share * len(idx) / 2)]) if drop else set()
            keep = [i for i in range(len(rows)) if i not in lost]
            planted = [rows[i][:A] + flags[i] + (rows[i][Y] + (ASCENT if i in climbers else 0.0),) for i in keep]
            per = by_group(centre(planted, [recs[i] for i in keep]), [groups[i] for i in keep])
            beta = solve(total(per))[-1]
            lo, hi, _ = bootstrap(per, rng, BOOT // 4)
            stats[label].append((beta, lo, hi))
    half = sorted((hi - lo) / 2 for _, lo, hi in stats["none"])
    b = [x[0] for x in stats["none"]]
    m = sum(b) / len(b)
    say(f"  coefficient of the dealt A: mean {m:+.2f} m, sd {math.sqrt(sum((v - m) ** 2 for v in b) / (len(b) - 1)):.2f} m")
    say(f"  half-width of the 95% interval: median {half[50]:.2f} m, 90th percentile {half[90]:.2f} m, largest {half[-1]:.2f} m")
    say(f"  K* = {K_STAR:.1f} m, half of it {K_STAR / 2:.1f} m; median half-width / (K*/2) = {half[50] / (K_STAR / 2):.2f}")
    say()
    say("What the interval alone would say (of 100 deals each)")
    say("  planted                                                          above 0   ends below K*   neither   mean coefficient")
    for label, text in (("none", "nothing"), ("half", "1 in 8 dealt A: the listener climbs 72 m more (K*/2)"),
                        ("full", "1 in 4 dealt A: the listener climbs 72 m more (K*)"),
                        ("drop", "1 in 4 climbs 72 m more, half of these lose their depth")):
        above = sum(lo > 0 for _, lo, _ in stats[label])
        below = sum(hi < K_STAR and lo <= 0 for _, lo, hi in stats[label])
        say(f"  {text:<62} {above:>8} {below:>13} {100 - above - below:>10} {sum(x[0] for x in stats[label]) / 100:>+12.2f} m")

    heavy = sorted({g: sum(z[A] for z, h in zip(rows, groups) if h == g) for g in set(groups)}.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    k = [i for i, g in enumerate(groups) if g != heavy]
    say()
    say(f"The same without the heaviest encounter, {heavy} ({len(k)} cases, {sum(rows[i][A] for i in k):.0f} A; seed {SEED + 50}, 100 deals)")
    rng, less = Lcg(SEED + 50), {"none": [], "full": []}
    for _ in range(100):
        flags = deal([rows[i] for i in k], [recs[i] for i in k], rng)
        idx = [n for n, f in enumerate(flags) if f[0]]
        for i in range(len(idx) - 1, 0, -1):
            j = rng.below(i + 1)
            idx[i], idx[j] = idx[j], idx[i]
        for label, share in (("none", 0.0), ("full", 0.25)):
            climbers = set(idx[:round(share * len(idx))])
            planted = [rows[i][:A] + flags[n] + (rows[i][Y] + (ASCENT if n in climbers else 0.0),) for n, i in enumerate(k)]
            per = by_group(centre(planted, [recs[i] for i in k]), [groups[i] for i in k])
            lo, hi, _ = bootstrap(per, rng, BOOT // 4)
            less[label].append((lo, hi))
    half = sorted((hi - lo) / 2 for lo, hi in less["none"])
    say(f"  half-width: median {half[50]:.2f} m, 90th percentile {half[90]:.2f} m, largest {half[-1]:.2f} m")
    for label, text in (("none", "nothing planted"), ("full", "1 in 4 dealt A climbs 72 m more (K*)")):
        above = sum(lo > 0 for lo, _ in less[label])
        below = sum(hi < K_STAR and lo <= 0 for lo, hi in less[label])
        say(f"  {text}: interval above 0 in {above}, ends below K* in {below}, neither in {100 - above - below}")

    say()
    say(f"The whole frozen rule on 20 dealt worlds each (seeds {SEED + 100} on; {BOOT // 10} resamples, {ROTATIONS // 4} decoy rotations and 199 deals a world, to save time)")
    decoy = donors(seasons, cs)
    for label, share in (("nothing planted", 0.0), ("1 in 4 dealt A climbs 72 m more (K*)", 0.25)):
        verdicts = {"CONFIRMED": 0, "REFUTED": 0, "INCONCLUSIVE": 0}
        for w in range(20):
            rng = Lcg(SEED + 100 + w)
            flags = deal(rows, recs, rng)
            idx = [i for i, f in enumerate(flags) if f[0]]
            for i in range(len(idx) - 1, 0, -1):
                j = rng.below(i + 1)
                idx[i], idx[j] = idx[j], idx[i]
            climbers = set(idx[:round(share * len(idx))])
            world = [z[:A] + f + (z[Y] + (ASCENT if i in climbers else 0.0),) for i, (z, f) in enumerate(zip(rows, flags))]
            verdicts[rule(cs, world, enc, decoy, SEED + 200 + 10 * w, BOOT // 10, ROTATIONS // 4, 199)[0]["verdict"]] += 1
        say(f"  {label}: " + ", ".join(f"{k} {v}" for k, v in verdicts.items()))
    (HERE / "design.txt").write_text("\n".join(lines) + "\n")


def report(rows, recs, groups, seed, cols=FULL, n=BOOT):
    per = by_group(centre(rows, recs), groups)
    b = solve(total(per), cols)
    if b is None:
        return None
    lo, hi, valid = bootstrap(per, Lcg(seed), n, cols)
    return dict(estimate=b[-1], low=lo, high=hi, cases=len(rows), a=int(sum(z[A] for z in rows)), groups=len(per), valid_resamples=valid)


def donors(seasons, cs):
    """What the decoys need: stop minutes per recording, the pool of each case recording, the day of each recording, the order of the draws."""
    pools = {}
    for season, _, _ in SEASONS:
        s = seasons[season]
        for name in sorted(s["rec"]):
            pools.setdefault((season, s["day"][name][:3], s["length"][name]), []).append(name)
    key = {c["recording"]: (c["season"], c["day"][:3], c["length"]) for c in cs}
    day_of = {name: s["day"][name] for s in seasons.values() for name in s["rec"]}
    return stop_minutes(seasons), {n: [x for x in pools[key[n]] if day_of[x] != day_of[n]] for n in key}, sorted(key, key=lambda n: (key[n][0], n))


def rule(cs, rows, enc, decoy, seed=SEED, boot=BOOT, rotations=ROTATIONS, deals=DEALS):
    """The frozen readings on `rows` (the cases of `cs`, with their real flags and climbs or with dealt and planted ones)."""
    recs, groups, out = [c["recording"] for c in cs], [enc[c["day"]] for c in cs], {}
    per = by_group(centre(rows, recs), groups)
    whole = total(per)
    coef = solve(whole)
    beta = coef[-1]
    lo, hi, valid = bootstrap(per, Lcg(seed), boot)
    blo, bhi, _ = bootstrap(per, Lcg(seed), boot, which=FULL.index(B))
    out["primary"] = dict(estimate=beta, low=lo, high=hi, k_star=K_STAR, cases=len(cs), a=int(sum(z[A] for z in rows)), b=int(sum(z[B] for z in rows)),
                          encounters=len(per), valid_resamples=valid, sinking_stop=dict(estimate=coef[FULL.index(B)], low=blo, high=bhi),
                          coefficients=dict(zip(("last_climb", "depth_100m", "company", "company_last_climb", "stop_of_sinking", "stop_of_not_sinking"), coef)))

    # decoys: the stop minutes of another recording of the same season, site and length, on another station-day
    stops, pool, order = decoy
    rng, got, sizes, skipped = Lcg(seed + 1), [], [], 0
    for _ in range(rotations):
        donor = {name: pool[name][rng.below(len(pool[name]))] if pool[name] else None for name in order}
        keep = [i for i, c in enumerate(cs) if donor[c["recording"]]]
        flags = [(float(cs[i]["minute"] in stops[donor[cs[i]["recording"]]][0]), float(cs[i]["minute"] in stops[donor[cs[i]["recording"]]][1])) for i in keep]
        z = solve(moments(centre(with_flags([rows[i] for i in keep], flags), [recs[i] for i in keep])))
        if z is None:
            skipped += 1
            continue
        got.append(z[-1])
        sizes.append(sum(f[0] for f in flags))
    dm = sum(got) / len(got)
    out["decoys"] = dict(rotations=len(got), skipped=skipped, mean=dm, sd=math.sqrt(sum((v - dm) ** 2 for v in got) / (len(got) - 1)),
                         low=min(got), high=max(got), at_or_above=sum(v >= beta for v in got),
                         p=(1 + sum(v >= beta for v in got)) / (1 + len(got)), mean_decoy_a=sum(sizes) / len(sizes))

    # the stops dealt again inside each recording
    rng = Lcg(seed + 2)
    got = [solve(moments(centre(with_flags(rows, deal(rows, recs, rng)), recs)))[-1] for _ in range(deals)]
    dm = sum(got) / len(got)
    out["deals"] = dict(deals=deals, mean=dm, sd=math.sqrt(sum((v - dm) ** 2 for v in got) / (len(got) - 1)), low=min(got), high=max(got),
                        at_or_above=sum(v >= beta for v in got), p=(1 + sum(v >= beta for v in got)) / (1 + deals))

    # each encounter left out, and the forecast of each encounter from the others
    def sse(m, b, cols):
        return m[Y][Y] - 2 * sum(b[i] * m[c][Y] for i, c in enumerate(cols)) + sum(b[i] * b[j] * m[c][e] for i, c in enumerate(cols) for j, e in enumerate(cols))

    left, sse0, sse1, table = [], 0.0, 0.0, {}
    for g, m in per.items():
        rest = add(whole, m, -1.0)
        b1, b0 = solve(rest), solve(rest, BASE)
        e0, e1 = sse(m, b0, BASE), sse(m, b1, FULL)
        left.append(b1[-1])
        sse0, sse1 = sse0 + e0, sse1 + e1
        table[g] = (b1[-1], e0, e1)
    out["left_out"] = dict(low=min(left), high=max(left), above_zero=sum(v > 0 for v in left), encounters=len(left))
    out["forecast"] = dict(sse_without=sse0, sse_with=sse1, gain=1 - sse1 / sse0)

    count = {}
    for z, g in zip(rows, groups):
        count[g] = count.get(g, 0) + z[A]
    heavy = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    k = [i for i, g in enumerate(groups) if g != heavy]
    out["without_heaviest"] = dict(report([rows[i] for i in k], [recs[i] for i in k], [groups[i] for i in k], seed + 3, n=boot), left_out=heavy)
    out["seasons"] = {}
    for n, (season, _, _) in enumerate(SEASONS):
        k = [i for i, c in enumerate(cs) if c["season"] == season]
        out["seasons"][season] = report([rows[i] for i in k], [recs[i] for i in k], [groups[i] for i in k], seed + 4 + n, n=boot)

    confirmed = (lo > 0 and out["decoys"]["p"] < 0.025 and out["deals"]["p"] < 0.025 and all(q is not None and q["estimate"] > 0 for q in out["seasons"].values())
                 and out["without_heaviest"]["estimate"] > 0 and out["forecast"]["gain"] > 0)
    out["verdict"] = "CONFIRMED" if confirmed else "REFUTED" if hi < K_STAR else "INCONCLUSIVE"
    return out, table


def score():
    seasons = load()
    cs = cases(seasons)
    rows, recs = [c["row"] for c in cs], [c["recording"] for c in cs]
    lines = []

    def say(text=""):
        print(text)
        lines.append(text)

    say("Climb after a stop: frozen score")
    say()
    _, enc = support(cs, say)
    groups = [enc[c["day"]] for c in cs]
    out, per_encounter = rule(cs, rows, enc, donors(seasons, cs))
    out["primary"]["ids_sha256"] = hashlib.sha256("\n".join(f"{c['id']}|{int(c['row'][A])}{int(c['row'][B])}" for c in cs).encode()).hexdigest()
    q = out["primary"]
    say()
    say(f"Extra climb over two minutes after the stop of a neighbour that was not sinking: {q['estimate']:+.3f} m (95% {q['low']:+.3f} to {q['high']:+.3f}), "
        f"K* = {K_STAR:.1f} m, {q['valid_resamples']} resamples of {q['encounters']} encounters")
    say(f"  after the stop of a sinking neighbour: {q['sinking_stop']['estimate']:+.3f} m ({q['sinking_stop']['low']:+.3f} to {q['sinking_stop']['high']:+.3f})")
    say("  other coefficients: " + ", ".join(f"{k} {v:+.4f}" for k, v in list(q["coefficients"].items())[:4]))
    q = out["decoys"]
    say(f"Decoy stops from other station-days, {q['rotations']} rotations ({q['skipped']} skipped), {q['mean_decoy_a']:.1f} decoy A cases on average: "
        f"mean {q['mean']:+.3f}, sd {q['sd']:.3f}, range {q['low']:+.3f} to {q['high']:+.3f}; {q['at_or_above']} at or above the real one, p = {q['p']:.4f}")
    q = out["deals"]
    say(f"Stops dealt again inside each recording, {q['deals']} deals: mean {q['mean']:+.3f}, sd {q['sd']:.3f}, range {q['low']:+.3f} to {q['high']:+.3f}; "
        f"{q['at_or_above']} at or above the real one, p = {q['p']:.4f}")
    q = out["left_out"]
    say(f"Each encounter left out: {q['low']:+.3f} to {q['high']:+.3f}, {q['above_zero']} of {q['encounters']} above 0")
    q = out["forecast"]
    say(f"Forecast of each encounter from the others: squared error {q['sse_without']:.1f} without A, {q['sse_with']:.1f} with it, gain {100 * q['gain']:+.4f}%")
    q = out["without_heaviest"]
    say(f"Without the encounter {q['left_out']}: {q['estimate']:+.3f} ({q['low']:+.3f} to {q['high']:+.3f}), {q['a']} A in {q['cases']} cases, {q['groups']} encounters")
    for season, q in out["seasons"].items():
        say(f"{season}: no estimate" if q is None else f"{season}: {q['estimate']:+.3f} ({q['low']:+.3f} to {q['high']:+.3f}), {q['a']} A in {q['cases']} cases, {q['groups']} encounters")
    say()
    say(f"Verdict by the frozen rule: {out['verdict']}")
    table = []
    for g, (e, e0, e1) in per_encounter.items():
        mine = [c for c in cs if enc[c["day"]] == g]
        ya, yo = [c["row"][Y] for c in mine if c["row"][A]], [c["row"][Y] for c in mine if not c["row"][A]]
        table.append((g, len({c["day"] for c in mine}), len(mine), len(ya), int(sum(c["row"][B] for c in mine)),
                      sum(ya) / len(ya) if ya else None, sum(yo) / len(yo) if yo else None, e, e0, e1))

    say()
    say("Checks without a vote")
    side, seed = out["sensitivity"] = {}, [SEED + 10]

    def more(label, name, r, rc, gr, cols=FULL):
        q = side[name] = report(r, rc, gr, seed[0], cols)
        seed[0] += 1
        if q is None:
            say(f"  {label}: no estimate")
        else:
            say(f"  {label}: {q['estimate']:+.3f} ({q['low']:+.3f} to {q['high']:+.3f}), {q['a']} A in {q['cases']} cases, {q['groups']} groups")

    def subset(label, name, keep, change=lambda i: rows[i], cols=FULL):
        k = [i for i in range(len(cs)) if keep(cs[i])]
        more(label, name, [change(i) for i in k], [recs[i] for i in k], [groups[i] for i in k], cols)

    more("every stop as one cue, sinking or not", "any_stop", [z[:A] + (z[A] + z[B], 0.0, z[Y]) for z in rows], recs, groups, (P, D, K, M, A))
    cs18 = cases(seasons, 18.0)
    more("the neighbour rose by 18 m or more in its last minute", "rising_18", [c["row"] for c in cs18], [c["recording"] for c in cs18], [enc[c["day"]] for c in cs18])
    more("between and within recordings together (one mean for all)", "pooled", rows, ["all"] * len(rows), groups)
    more("station-days drawn in place of encounters", "station_days", rows, recs, [c["day"] for c in cs])
    more("no own history and no company (stops alone)", "raw", rows, recs, groups, (B, A))
    subset("one minute, from the stop minute to the next", "strict", lambda c: c["strict"] is not None, lambda i: rows[i][:Y] + (cs[i]["strict"],))
    more("the minute before the stop (had the climb begun?)", "before", [z[:Y] + (z[P],) for z in rows], recs, groups, (D, K, M, B, A))
    subset("stops for the rest of the recording only", "for_good", lambda c: not c["row"][A] or c["for_good"])
    subset("without A beside a new track (a track that may only have broken)", "no_new", lambda c: not (c["row"][A] and c["new"]))
    more("with the minutes the listener has been heard in place of the company", "heard", [z[:K] + (c["heard"],) + z[M:] for z, c in zip(rows, cs)], recs, groups)
    subset("recordings of 4 or 5 minutes", "short", lambda c: c["length"] <= 5)
    subset("recordings of 9 or 18 minutes", "long", lambda c: c["length"] > 5)
    gaps = sorted(c["apart"] for c in cs if c["row"][A])
    med = side["median_range_difference_m"] = gaps[len(gaps) // 2]
    subset(f"stopped whale at most {med:.0f} m nearer or farther from the recorder than the listener", "near", lambda c: not c["row"][A] or c["apart"] <= med)
    subset(f"stopped whale more than {med:.0f} m nearer or farther", "far", lambda c: not c["row"][A] or c["apart"] > med)

    # how often the listener is lost after a stop: all listeners with company, whether or not they have a depth afterwards
    lost = {k: [0, 0] for k in "ABN"}
    for season, _, _ in SEASONS:
        s = seasons[season]
        for name, whales in s["rec"].items():
            for lis, d in whales.items():
                for m in range(2, s["length"][name] - 1):
                    if m - 2 in d and m - 1 in d:
                        company = [w for w in s["pairs"].get((name, lis), ()) if m - 2 in whales[w] and m - 1 in whales[w]]
                        stopped = [w for w in company if m not in whales[w]]
                        if company:
                            kind = "N" if not stopped else "A" if any(whales[w][m - 2][0] - whales[w][m - 1][0] >= 0 for w in stopped) else "B"
                            lost[kind][0] += 1
                            lost[kind][1] += m + 1 not in d
    side["no_depth_in_minute_after"] = dict(after_a=lost["A"], after_b=lost["B"], otherwise=lost["N"])
    say("  listener has no depth in minute s+1: " + ", ".join(f"{lost[k][1]} of {lost[k][0]} {t} ({100 * lost[k][1] / lost[k][0]:.1f}%)"
                                                               for k, t in (("A", "after A"), ("B", "after B"), ("N", "otherwise"))))

    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    with open(HERE / "encounters.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("encounter", "station_days", "cases", "a", "b", "mean_climb_after_a_m", "mean_climb_otherwise_m", "estimate_without_this_encounter",
                    "squared_error_without_a", "squared_error_with_a"))
        for g, nd, n, na, nb, ya, yo, e, e0, e1 in table:
            w.writerow((g, nd, n, na, nb, "" if ya is None else f"{ya:.2f}", "" if yo is None else f"{yo:.2f}", f"{e:.4f}", f"{e0:.1f}", f"{e1:.1f}"))
    (HERE / "output.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("design", "score"):
        sys.exit(__doc__)
    design() if sys.argv[1] == "design" else score()
