"""Counts the numbers of ../../theories/failed/turn-to-hunter.md again from minutes.csv, without the internet: python3 check.py (needs numpy)

minutes.csv: how the bearing of a neighbour B moves in the minute and a half before and after a moment, degrees a minute, plus is towards A. "buzz": A has made a quick run of clicks, like a buzz. "calm": nobody has, and A clicks on.
"silent": A falls silent for 10 to 40 s without a buzz. had_it_turned: the same after the moment if B had turned straight to A after 10 s and swum on at 1.4 m/s. Written by the program of the count"""

import csv
import pathlib

import numpy as np

WIDER, FEW = 1.28, .2  # intervals by days are too narrow where a few days hold most cases (T-2716). Of a full turn of every neighbour
rows = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "minutes.csv")))
calm, silent, buzzes = ([r for r in rows if r["what"] == w] for w in ("calm", "silent", "buzz"))
of = lambda lines, name: np.array([float(r[name]) for r in lines])
day = lambda lines: np.array([f"{r['recorder']} {r['recording'][:8]}" for r in lines])
kind = lambda lines: np.array([int(r["kind"]) for r in lines])  # early or late in the recording, A and B close or far


def toward(lines, after="after"):
    """In two ways: less what B did before, and less the part of it that whales keep in calm minutes"""
    return np.c_[of(lines, after) - of(lines, "before"), of(lines, after) - keep * of(lines, "before")]


def less_calm(h, c):
    n, m = h[..., 2], c[..., 2]
    everywhere = c[..., :2].sum(-2, keepdims=True) / m.sum(-1)[..., None, None]
    mean = np.where(m[..., None] > 0, c[..., :2] / np.maximum(m, 1)[..., None], everywhere)
    return (h[..., :2].sum(-2) - (n[..., None] * mean).sum(-2)) / n.sum(-1)[..., None]


def judge(lines, x, y=None, times=4000):
    """As a share of a full turn, against calm minutes of the same kind. 95% by drawing days, made wider"""
    d, base = day(lines), day(calm)
    days = sorted({*d, *base})
    number = {q: k for k, q in enumerate(days)}
    s = np.zeros((len(days), 2, 4, 3))
    for k, (names, what, v) in enumerate(((d, kind(lines), x), (base, kind(calm), plain if y is None else y))):
        np.add.at(s, ([number[q] for q in names], k, what), np.c_[v, np.ones(len(v))])
    b = s[draw.integers(len(days), size=(times, len(days)))].sum(1)
    b = b[b[:, 0, :, 2].sum(1) > 0]
    middle = less_calm(*s.sum(0)) / full
    low, high = np.percentile(less_calm(b[:, 0], b[:, 1]), [2.5, 97.5], axis=0) / full
    return np.c_[middle, middle - WIDER * (middle - low), middle + WIDER * (high - middle)]


def say(name, lines, x):
    v = judge(lines, x)
    print(f"   {name}: {len(lines)} on {len(set(day(lines)))} days. After less before {v[0, 0]:.0%} ({v[0, 1]:.0%} to {v[0, 2]:.0%}), beyond what is kept {v[1, 0]:.0%} ({v[1, 1]:.0%} to {v[1, 2]:.0%})")
    return v


draw = np.random.default_rng(1)
keep = np.sum(of(calm, "before") * of(calm, "after")) / np.sum(of(calm, "before") ** 2)
plain = toward(calm)
full = (toward(calm, "had_it_turned") - plain)[:, 0].mean()
print(f"{len(calm)} calm minutes on {len(set(day(calm)))} days: {keep:.0%} of a way is kept. Had every B turned straight to A: {full:+.2f} degrees a minute more")
print(f"{len({r['buzz'] for r in buzzes})} buzzes of A with {len(buzzes)} neighbours B, {np.mean([r['recorder'].startswith('BLE') for r in buzzes]):.0%} at Blake Escarpment. Shares of a full turn of every neighbour towards A:")
say("A falls silent for 10 to 40 s without a buzz", silent, toward(silent))
x, got = toward(buzzes), {}
known = lambda r: r["metres"] != ""
for name, ok in (("All", lambda r: True), ("no buzz of any whale in the 95 s before", lambda r: r["first_heard"] == "yes"), ("both readers call it certain, and A's usual clicks stop", lambda r: r["both_say_buzz"] == r["a_stops"] == "yes"),
                 ("both readers call it certain", lambda r: r["both_say_buzz"] == "yes"), ("15 to 45 degrees apart", lambda r: int(r["kind"]) % 2 == 0), ("45 to 120 degrees apart", lambda r: int(r["kind"]) % 2 == 1),
                 ("1,000 m apart or less, where it is known", lambda r: known(r) and float(r["metres"]) <= 1000), ("more than 1,000 m", lambda r: known(r) and float(r["metres"]) > 1000),
                 ("Blake Escarpment", lambda r: r["recorder"].startswith("BLE")), ("elsewhere", lambda r: not r["recorder"].startswith("BLE"))):
    k = np.array([ok(r) for r in buzzes])
    got[name] = say(name, [r for r, q in zip(buzzes, k) if q], x[k])
way = [np.c_[of(k, "before"), of(k, "before")] for k in (buzzes, calm)]
v = judge(buzzes, *way)[0]
print(f"   The 90 s before the buzz, against calm minutes: {v[0]:.0%} ({v[1]:.0%} to {v[2]:.0%})")
cut = lambda lines, name: np.clip(of(lines, name), -5, 5)
kept = np.sum(cut(calm, "before") * cut(calm, "after")) / np.sum(cut(calm, "before") ** 2)
v = judge(buzzes, *(np.c_[cut(k, "after") - cut(k, "before"), cut(k, "after") - kept * cut(k, "before")] for k in (buzzes, calm)))
print(f"   All, with every reading beyond 5 degrees a minute cut to 5, by which calm minutes keep {kept:.0%}: after less before {v[0, 0]:.0%} ({v[0, 1]:.0%} to {v[0, 2]:.0%}), beyond what is kept {v[1, 0]:.0%} ({v[1, 1]:.0%} to {v[1, 2]:.0%})")
first, *pure = list(got.values())[:3]
low, high, sign = first[:, 1].min(), first[:, 2].max(), np.array([v[:, 0] for v in pure])
print("By the plan:", "on balance they turn towards it" if low > 0 and (sign > 0).all() else "on balance they turn away from it" if high < 0 and (sign < 0).all() else "no prompt turning towards it on balance" if high < FEW else "cannot be told")
