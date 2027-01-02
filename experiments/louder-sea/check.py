"""Counts the numbers of ../../theories/current/louder-sea.md again, from all.csv, minutes.csv and singles.csv in this folder: python3 check.py. Needs numpy

all.csv       every sound that both readers are certain is a buzz, once, by place and date: in the originals and in their copies so many dB fainter. `followed`: those on the side of a whale that was followed
minutes.csv   minutes in which a whale was followed at Blake Escarpment, and its buzzes that both readers are certain of, summed up by recorder, date, loudness of its usual clicks and its depth. set: `original`
              recordings, `other` recordings of the same place, and copies of the originals with the whales so many dB fainter
singles.csv   each buzz of the originals in these minutes, and at Jordan Basin of a whale that was followed: is it found again in the copies?"""

import csv
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
NUMBERS = ("minutes", "buzzes", "rows", "original", "less_3", "less_6", "less_9", "less_12", "original_followed", "less_3_followed", "db_over_noise", "clicks")
COPIED = ("20190406", "20200317", "20200503", "20200703")  # a recording that was copied begins or ends on these dates as well, but no minute of it counts there
LEVELS, CLASSES = (3, 6, 9, 12), ("under 15 dB", "15 to 18", "18 to 21", "21 to 24", "24 to 27", "27 or more")


def table(name):
    with open(HERE / name) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k] or 0) if k in NUMBERS else r[k] for r in rows]) for k in rows[0]}


def draws(date):
    """Which class each date is, and 2,000 draws of whole dates, the first column is every date once"""
    names, at = np.unique(date, return_inverse=True)
    rng = np.random.default_rng(5)
    return at, np.c_[np.ones(len(names)), np.stack([np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)) for _ in range(2000)], 1)]


def span(v):
    return v[0], *np.percentile(v[1:], (2.5, 97.5))


def share(top, low, date):
    at, take = draws(date)
    by_date = lambda v: np.bincount(at, v, len(take)) @ take
    return span(by_date(top) / by_date(low))


def ratio(k, of="buzzes", more=None):
    """Buzzes in an hour of real whales for one of the copies, among minutes of the same recorder and class of loudness. One ratio for all classes: the one at which as many buzzes of real whales are hoped for as were seen"""
    group = np.char.add(np.char.add(m["recorder"], " "), m["loudness"])
    if more is not None:
        group = np.char.add(np.char.add(group, " "), more)
    k = k & (m["loudness"] != CLASSES[-1])
    k &= np.isin(group, np.intersect1d(group[k & real], group[k & ~real]))
    at, take = draws(m["date"][k])
    kinds, g = np.unique(group[k], return_inverse=True)

    def sums(v, side):
        out = np.zeros((len(kinds), len(take)))
        np.add.at(out, (g[side], at[side]), v[k][side])
        return out @ take
    r = real[k]
    hr, hc, br, bc = sums(m["minutes"] / 60, r), sums(m["minutes"] / 60, ~r), sums(m[of], r), sums(m[of], ~r)
    use = (hr > 0) & (hc > 0)
    low, high, seen = np.full(2001, -6.), np.full(2001, 6.), np.where(use, br, 0).sum(0)
    for _ in range(40):
        q = np.exp((low + high) / 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            hoped = np.where(use, (br + bc) * q * hr / (q * hr + hc), 0).sum(0)
        low, high = np.where(hoped < seen, (low + high) / 2, low), np.where(hoped < seen, high, (low + high) / 2)
    v = span(np.exp((low + high) / 2))
    return "{:.2f} ({:.2f} to {:.2f})".format(*v) + f", real {m[of][k & real].sum():.0f} in {m['minutes'][k & real].sum() / 60:.0f} h, copies {m[of][k & ~real].sum():.0f} in {m['minutes'][k & ~real].sum() / 60:.0f} h"


percent = lambda v: "{:.0%} ({:.0%} to {:.0%})".format(*v)
e, m, s = table("all.csv"), table("minutes.csv"), table("singles.csv")
print("Every sound that both readers call a buzz, once")
for place in ("Blake Escarpment", "Jordan Basin"):
    k = e["place"] == place
    for db in LEVELS if place[0] == "B" else (3,):
        print(f"   {place}, {db} dB less: {e[f'less_{db}'][k].sum():.0f} of {e['original'][k].sum():.0f}, {percent(share(e[f'less_{db}'][k], e['original'][k], e['date'][k]))}, {np.sum(e['original'][k] > 0)} dates with a buzz in the originals")
    print(f"   {place}, 3 dB less, whales that were followed: {e['less_3_followed'][k].sum():.0f} of {e['original_followed'][k].sum():.0f}, {percent(share(e['less_3_followed'][k], e['original_followed'][k], e['date'][k]))}")
first = m["set"] == "original"
print(f"Blake Escarpment, originals: {m['buzzes'][first].sum():.0f} buzzes in {m['minutes'][first].sum() / 60:.0f} h of following on {len(set(m['date'][first]))} dates")
for db in LEVELS:
    k = m["set"] == f"less {db} dB"
    both = first | k
    n, h = m["buzzes"][both], m["minutes"][both]
    c, o = k[both], first[both]
    left = share(n * c, n * o, m["date"][both])
    at, take = draws(m["date"][both])
    by_date = lambda v: np.bincount(at, v, len(take)) @ take
    hour = span(by_date(n * c) / by_date(h * c) / (by_date(n * o) / by_date(h * o)))
    loud = [f"{(n * c)[m['loud_recording'][both] == x].sum() / (n * o)[m['loud_recording'][both] == x].sum():.0%}" for x in ("no", "yes")]
    print(f"   {db} dB less: {(n * c).sum():.0f} buzzes, {percent(left)}, in an hour of following {percent(hour)}. To put it right by {1 / left[0]:.1f} ({1 / left[2]:.1f} to {1 / left[1]:.1f}), "
          f"formula for a layer {10 ** (db / 10):.1f}, for the whole volume {10 ** (db * .15):.1f}. Loudest whale of the recording under 30 dB {loud[0]}, 30 or more {loud[1]}")
blake = s["place"] == "Blake Escarpment"
print("Single buzzes found again")
for db in LEVELS:
    yes = (s[f"again_{db}"] == "yes")[blake]
    print(f"   {db} dB less: {yes.sum()} of {len(yes)}, {percent(share(yes * 1., np.ones(len(yes)), s['date'][blake]))}. By their level: " + ", ".join(
        f"{name} dB {yes[q].sum()} of {q.sum()}, {yes[q].mean():.0%}" for name, a, b in (("under 11", 0, 11), ("11 to 13", 11, 13), ("13 to 16", 13, 16), ("16 or more", 16, 99)) for q in [(s["db_over_noise"][blake] >= a) & (s["db_over_noise"][blake] < b)]))
yes = (s["again_3"] == "yes")[~blake]
print(f"Jordan Basin, 3 dB less: {yes.sum()} of {len(yes)} found again, {percent(share(yes * 1., np.ones(len(yes)), s['date'][~blake]))}, foretold " + ", ".join(
    f"{name} {s['foretold_' + k][~blake].astype(float).sum():.0f}" for name, k in (("by level and clicks", "both"), ("by the level", "level"), ("by the clicks", "clicks"))))
real = np.isin(m["set"], ("original", "other"))
asked = real | np.isin(m["set"], ("less 6 dB", "less 12 dB"))
own = (m["set"] == "other") | (asked & (m["loud_itself"] == "yes"))
print("Real whales for one from the copies with 6 and 12 dB less, buzzes in an hour, same recorder and loudness, under 27 dB")
print("   PLANNED:", ratio(asked))
print("   only other recordings, and copies of whales that were loud themselves:", ratio(own))
print("   the same, only real ones of dates without a counted minute of the originals:", ratio(own & ~(real & np.isin(m["date"], m["date"][first]))))
print("   the same, and without the first and last date of every recording that was copied:", ratio(own & ~(real & np.isin(m["date"], [*m["date"][first], *COPIED]))))
print("   like depth of the whale as well, unknown depth as a class of its own:", ratio(asked, more=m["depth"]))
known = m["depth"] != "unknown"
share_of = lambda k: m["minutes"][k & ~known & (m["loudness"] != CLASSES[-1])].sum() / m["minutes"][k & (m["loudness"] != CLASSES[-1])].sum()
print("   like depth, only minutes with a known depth:", ratio(asked & known, more=m["depth"]) + f". The depth is unknown in {share_of(asked & real):.0%} of the real minutes and in {share_of(asked & ~real):.0%} of the copies")
print("   the same minutes, whatever the depth:", ratio(asked & known))
print("   without copies to which a recording with quick clicks was added:", ratio(asked & (m["quick_clicks_added"] != "yes")))
print("   all rows of the rule, whatever the readers say:", ratio(asked, "rows"))
print("   only minutes of 21 to 27 dB:", ratio(asked & np.isin(m["loudness"], ("21 to 24", "24 to 27"))))
for c in CLASSES[:-1]:
    print(f"   each class of loudness, no vote, {c.removesuffix(' dB')} dB:", ratio(asked & (m["loudness"] == c)))
