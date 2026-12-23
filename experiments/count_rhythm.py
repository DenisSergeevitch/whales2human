"""Do five-click and six-click codas of one encounter share a rhythm beyond their clan? See count-rhythm-plan.md.

  python -s -E count_rhythm.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv --count | --control | --score

Row rules come unchanged from longer_faster.py (T-1298). Only the Pacific table is scored. Needs NumPy.
--count and --control never compare the two click counts of a real encounter: --control shuffles encounters inside clans first.
"""
import collections
import datetime
import hashlib
import sys

import numpy as np

import longer_faster as lf

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
LEAST, JOIN, DRAWS = 10, 2, 19999
PAIR = (5, 6)


# --- one number per coda, free of tempo and defined for any click count

def last(g):
    return np.log(g[:, -1] / g[:, :-1].mean(1))


def first(g):
    return np.log(g[:, 0] / g[:, 1:].mean(1))


def uneven(g):
    return g.std(1) / g.mean(1)


def tempo(g):
    return np.log(g.mean(1))


def pacific(paths):
    """Clan rows of S02 without later exact copies on the same date."""
    if hashlib.sha256(open(paths[1], "rb").read()).hexdigest() != SHA:
        sys.exit("The Pacific table is not version 2.")
    seen, out = set(), []
    for clan, place, date, gaps in lf.load(paths)[0]:
        key = clan, date, tuple(gaps)
        if clan in CLANS and key not in seen:
            seen.add(key)
            out.append((clan, place, datetime.date(*date), gaps))
    return out


def encounters(rows, join=JOIN):
    """Dates of one clan at most `join` days apart are one encounter: (clan, main place, first date, {clicks: gaps})."""
    days = collections.defaultdict(list)
    for r in rows:
        days[r[0], r[2]].append(r)
    groups, before = [], None
    for clan, date in sorted(days):
        if before is None or before[0] != clan or (date - before[1]).days > join:
            groups.append([])
        groups[-1] += days[clan, date]
        before = clan, date
    out = []
    for g in groups:
        by = collections.defaultdict(list)
        for r in g:
            by[len(r[3]) + 1].append(r[3])
        place = collections.Counter(r[1] for r in g).most_common(1)[0][0]
        out.append((g[0][0], place, g[0][2], {n: np.array(v) for n, v in by.items()}))
    return out


def usable(enc, pair=PAIR, stratum=lambda e: e[0]):
    """Encounters with enough codas of both counts, in strata with at least three of them."""
    keep = [e for e in enc if all(len(e[3].get(n, ())) >= LEAST for n in pair)]
    size = collections.Counter(map(stratum, keep))
    keep = [e for e in keep if size[stratum(e)] >= 3]
    return keep, np.unique([str(stratum(e)) for e in keep], return_inverse=True)[1]


def centred(x, s):
    return x - (np.bincount(s, x) / np.bincount(s))[s]


def link(x, y, s):
    x, y = centred(x, s), centred(y, s)
    return float(x @ y / np.sqrt((x @ x) * (y @ y)))


def shuffles(s, draws, rng):
    """Index arrays that move encounters only inside their stratum."""
    out = np.tile(np.arange(len(s)), (draws, 1))
    for k in np.unique(s):
        at = np.flatnonzero(s == k)
        out[:, at] = at[rng.random((draws, len(at))).argsort(1)]
    return out


def test(x, y, s, rng, draws=DRAWS):
    r, x, y = link(x, y, s), centred(x, s), centred(y, s)
    null = y[shuffles(s, draws, rng)] @ x / np.sqrt((x @ x) * (y @ y))
    return r, (1 + (np.abs(null) >= abs(r) - 1e-12).sum()) / (draws + 1)


def means(enc, form, pair=PAIR):
    return [np.array([form(e[3][n]).mean() for e in enc]) for n in pair]


# --- controls

def damage(g, kind, rng):
    """Gaps of codas g after one wrong mark each."""
    n, k = g.shape
    if kind == "first click missed":
        return g[:, 1:]
    if kind == "last click missed":
        return g[:, :-1]
    if kind == "inner click missed":
        i = rng.integers(k - 1, size=n)
        return np.array([np.r_[a[:j], a[j] + a[j + 1], a[j + 2:]] for a, j in zip(g, i)]).reshape(n, k - 1)
    i, u = rng.integers(k, size=n), rng.random(n)
    return np.array([np.r_[a[:j], a[j] * v, a[j] * (1 - v), a[j + 1:]] for a, j, v in zip(g, i, u)]).reshape(n, k + 1)


KINDS = "first click missed", "last click missed", "inner click missed", "extra click"


def wrong_counts(enc, s, kind, rate, rng, form=last):
    """Link in a world without one: fives, sixes and sevens come from three different shuffles, then marks go wrong."""
    a, b = PAIR
    p = {n: shuffles(s, 1, rng)[0] for n in range(a - 1, b + 2)}
    out = []
    for n in PAIR:
        source = n - 1 if kind == "extra click" else n + 1
        v = []
        for i in range(len(enc)):
            own = enc[p[n][i]][3][n]
            own = own[rng.random(len(own)) >= rate]
            other = enc[p[source][i]][3].get(source)
            parts = [form(own)]
            if other is not None:
                other = other[rng.random(len(other)) < rate]
                if len(other):
                    parts.append(form(damage(other, kind, rng)))
            v.append(np.concatenate(parts).mean())
        out.append(np.array(v))
    return link(*out, s)


def controls(enc, s, rng):
    x, y = means(enc, last)
    x, y = centred(x, s), centred(y, s)
    y *= np.sqrt((x @ x) / (y @ y))
    print("\nplanted link, share of 1,000 worlds with p <= .05 and the right sign (2,000 shuffles each)")
    for rho in (0, .2, .3, .35, .4, .5):
        found, seen = 0, []
        for _ in range(1000):
            r, p = test(x, rho * x + (1 - rho ** 2) ** .5 * y[shuffles(s, 1, rng)[0]], s, rng, 1999)
            found += p <= .05 and (r > 0 or rho == 0)
            seen.append(r)
        print(f"  planted {rho:.2f}: mean link {np.mean(seen):+.2f}, found {found / 1000:.1%}", flush=True)
    print("\nno link, but wrong click counts: mean link and its 97.5th percentile in 1,000 worlds")
    for kind in KINDS:
        print(f"  {kind:19s}" + "".join(
            f"  {rate:.0%}: {np.mean(v):+.2f} {np.quantile(v, .975):+.2f}"
            for rate in (0, .05, .1, .2) for v in [[wrong_counts(enc, s, kind, rate, rng) for _ in range(1000)]]), flush=True)


# --- the real link

def interval(x, y, s, rng, draws=4000):
    """Encounters redrawn inside clans."""
    v = []
    for _ in range(draws):
        i = np.concatenate([rng.choice(np.flatnonzero(s == k), (s == k).sum()) for k in np.unique(s)])
        v.append(link(x[i], y[i], s[i]))
    return np.nanquantile(v, (.025, .975))


def without(x, z, s):
    """x after the straight-line part of z inside strata is taken off."""
    x, z = centred(x, s), np.column_stack([centred(c, s) for c in z])
    return x - z @ np.linalg.lstsq(z, x, rcond=None)[0]


def score(rows, rng):
    enc, s = usable(encounters(rows))
    clan = np.array([e[0] for e in enc])
    x, y = means(enc, last)
    r, p = test(x, y, s, rng)
    lo, hi = interval(x, y, s, rng)
    print(f"\nPRIMARY last gap, fives against sixes: {len(enc)} encounters, link {r:+.3f} ({lo:+.2f} to {hi:+.2f}), p {p:.5f}")
    ok = {"primary": p <= .05 and r > 0}
    print(f"  clans left in: {link(x, y, np.zeros_like(s)):+.3f}")
    for c in np.unique(clan):
        i = clan == c
        print(f"  {c:5s}{i.sum():3d} encounters {link(x[i], y[i], 0 * s[i]):+.2f}   spread of fives {x[i].std(ddof=1):.3f}, sixes {y[i].std(ddof=1):.3f}")

    one = []
    for i in range(len(enc)):
        k = np.arange(len(enc)) != i
        one.append((*test(x[k], y[k], s[k], rng, 4999), i))
    low, worst = min(one), max(one, key=lambda t: t[1])
    print(f"\nwithout one encounter: lowest link {low[0]:+.3f} (without {enc[low[2]][0]} {enc[low[2]][2]}), highest p {worst[1]:.4f}")
    ok["one encounter"] = worst[1] <= .05 and low[0] > 0
    clans = []
    for c in np.unique(clan):
        k = clan != c
        clans.append(test(x[k], y[k], s[k], rng))
        print(f"without {c:5s} {clans[-1][0]:+.3f}, p {clans[-1][1]:.4f}")
    ok["one clan"] = all(a > 0 and b <= .05 for a, b in clans)

    def again(name, enc, s, key=None):
        r, p = test(*means(enc, last), s, rng)
        print(f"{name}: {len(enc)} encounters, {r:+.3f}, p {p:.4f}")
        if key:
            ok[key] = r > 0 and p <= .05

    print()
    again("shuffled inside clan and place", *usable(encounters(rows), stratum=lambda e: e[:2]), "place")
    again("dates up to 30 days apart joined", *usable(encounters(rows, 30)), "30 days")
    fast = means(enc, tempo)
    a, b = test(without(x, fast, s), without(y, fast, s), s, rng)
    print(f"tempo of both counts taken off: {a:+.3f}, p {b:.4f}")
    ok["tempo"] = a > 0 and b <= .05

    print("\nagainst worlds with no link and wrong click counts (4,999 each)")
    for rate in (.05, .1, .2):
        for kind in KINDS:
            v = np.array([wrong_counts(enc, s, kind, rate, rng) for _ in range(4999)])
            q = (1 + (v >= r - 1e-12).sum()) / 5000
            print(f"  {rate:.0%} {kind:19s} mean link {v.mean():+.2f}, p {q:.4f}")
            if rate == .05:
                ok["wrong counts"] = ok.get("wrong counts", True) and q <= .025

    print("\nREADING:", "shared rhythm beyond clan" if all(ok.values()) else
          "a link that does not stand: " + ", ".join(k for k, v in ok.items() if not v) if ok["primary"] else
          "no link shown" + (", a link of .45 or more is unlikely" if hi < .45 else ", a link of .45 stays possible"))

    print("\nSECONDARY, no part in the reading")
    for name, form in (("first gap", first), ("unevenness", uneven), ("tempo, known to be shared", tempo)):
        r2, p2 = test(*means(enc, form), s, rng)
        print(f"  {name}: {r2:+.3f}, p {p2:.4f}")
    a, b = means(enc, last)[0], means(enc, first)[1]
    print("  last gap of fives against first gap of sixes: %+.3f, p %.4f" % test(a, b, s, rng))
    for pair in ((4, 5), (6, 7), (7, 8), (5, 7)):
        e2, s2 = usable(encounters(rows), pair)
        print("  last gap, %d against %d: %d encounters" % (*pair, len(e2)) + ", %+.3f, p %.4f" % test(*means(e2, last, pair), s2, rng))
    print("\nencounters: clan, place, first date, fives, sixes, mean last-gap ratio of each")
    for e, a, b in zip(enc, x, y):
        print(f"  {e[0]:5s}{e[1]:5s}{e[2]}  {len(e[3][5]):4d}{len(e[3][6]):5d}  {np.exp(a):.2f}  {np.exp(b):.2f}")


def main():
    rows = pacific(sys.argv[1:4])
    rng = np.random.default_rng(lf.SEED)
    base = encounters(rows)
    enc, s = usable(base)
    if "--count" in sys.argv:
        print(len(rows), "codas,", len(base), "encounters")
        for name, args in (("5 and 6", {}), ("4 and 5", {"pair": (4, 5)}), ("6 and 7", {"pair": (6, 7)}), ("7 and 8", {"pair": (7, 8)}),
                           ("5 and 7", {"pair": (5, 7)}), ("5 and 6 inside clan and place", {"stratum": lambda e: e[:2]})):
            e2 = usable(base, **args)[0]
            print(f"  {name}: {len(e2)}", dict(collections.Counter(e[0] for e in e2)))
        e2 = usable(encounters(rows, 30))[0]
        print("  5 and 6, dates up to 30 days joined:", len(e2), dict(collections.Counter(e[0] for e in e2)))
        print("  fives", sum(len(e[3][5]) for e in enc), "sixes", sum(len(e[3][6]) for e in enc))
        for n in PAIR:
            v = np.array([last(e[3][n]).mean() for e in enc])
            within = np.mean([last(e[3][n]).var(ddof=1) / len(e[3][n]) for e in enc])
            print(f"  {n} clicks: spread of encounter means inside clans {centred(v, s).std():.3f}, from sampling alone about {within ** .5:.3f}")
    if "--control" in sys.argv:
        controls(enc, s, rng)
    if "--score" in sys.argv:
        score(rows, rng)


if __name__ == "__main__":
    main()
