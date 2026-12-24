"""Measure the structure that tools/null_bench.py imitates, and repeat the
bench with real series that cannot answer each other.

Set D to a folder holding S01/sperm-whale-dialogues.csv and
S02/pacific_coda_data.csv (hashes in ../inputs.sha256). No arguments.
Prints counts and rates only."""
import csv
import hashlib
import os
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import null_bench as nb  # noqa: E402

D = Path(os.environ.get("D", "."))
STUDIES = 2000
SLOT, SILENCE, LEAST = 5., 60., 5


def rows(name):
    path = D / name
    want = [s.split()[0] for s in open(HERE.parent / "inputs.sha256")
            if s.split()[1:] == [name]]
    assert hashlib.sha256(path.read_bytes()).hexdigest() in want, name
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def gaps(r):
    v = [float(r[f"ICI{i}"] or 0) for i in range(1, 29)]
    return [g for g in v if g > 0]


def again(two, other):
    """Is this exchange another tag's view of one already kept? At least
    three codas, and half of all, agree in every gap within 2 ms."""
    a, b = ([g for v in e for _, g in v] for e in (two, other))
    hits = sum(any(len(g) == len(h)
                   and max(abs(u - v) for u, v in zip(g, h)) < .002
                   for h in b) for g in a)
    return hits >= max(3, len(a) / 2)


def dialogues():
    """(date, two voices); a silence of a minute ends an exchange."""
    rec = defaultdict(list)
    for r in rows("S01/sperm-whale-dialogues.csv"):
        if gaps(r):
            rec[r["REC"]].append((float(r["TsTo"]), r["Whale"], gaps(r)))
    out, twice = [], 0
    for name in sorted(rec):
        calls = sorted(rec[name])
        cut = [i for i in range(1, len(calls))
               if calls[i][0] - calls[i - 1][0] > SILENCE]
        for a, b in zip([0] + cut, cut + [len(calls)]):
            voice = defaultdict(list)
            for t, w, g in calls[a:b]:
                voice[w].append((t, g))
            two = sorted(voice.values(), key=len)[-2:][::-1]
            if len(two) < 2 or len(two[1]) < LEAST:
                continue
            if any(d == name[2:5] and again(two, o) for d, o in out):
                twice += 1
                continue
            out.append((name[2:5], two))
    return out, twice


def as_slots(two):
    start = min(v[0][0] for v in two)
    n = int((max(v[-1][0] for v in two) - start) // SLOT) + 1
    out = []
    for v in two:
        z = np.zeros(n)
        z[[int((t - start) // SLOT) for t, _ in v]] = 1
        out.append(z)
    return out


def as_tempo(two):
    return [np.log([sum(g) for _, g in v]) for v in two]


def shape(series):
    """Rate or size by fifths of the exchange, and likeness of neighbours."""
    fifth = [np.concatenate([(z - z.mean())[5 * np.arange(len(z)) // len(z)
                                            == q] for z in series]).mean()
             for q in range(5)]
    lag = [sum((z[k:] - z.mean()) @ (z[:-k] - z.mean()) for z in series)
           / sum(((z - z.mean())**2).sum() * (len(z) - k) / len(z)
                 for z in series) for k in (1, 2, 3)]
    inner = np.sqrt(np.mean(np.concatenate([z - z.mean()
                                            for z in series])**2))
    text = " ".join(f"{v:+.2f}" for v in fifth)
    return (f"mean {np.mean([z.mean() for z in series]):+.2f}, SD between "
            f"{np.std([z.mean() for z in series]):.2f}, inside {inner:.2f}; "
            f"by fifths {text}; lags 1-3 "
            + " ".join(f"{v:.2f}" for v in lag))


def displaced(real):
    """A world maker: the caller of one exchange with a voice from another
    date, both from the start of their exchange. No reaction is possible."""
    dates = np.array([d for d, _ in real])
    number = {d: i for i, d in enumerate(sorted(set(dates)))}
    usual = np.mean([z.mean() for _, two in real for z in two])

    def world(rng, effect=0.):
        while True:
            other = rng.permutation(len(real))
            for i in np.flatnonzero(dates == dates[other]):
                k = rng.integers(len(real))
                other[i], other[k] = other[k], other[i]
            if (dates != dates[other]).all():
                break
        out = []
        for i, j in enumerate(other):
            x, y = real[i][1][rng.integers(2)], real[j][1][rng.integers(2)]
            n = min(len(x), len(y)) - 1
            x, y = x[:n], y[1:n + 1].copy()
            if n < 4:
                continue
            if set(np.unique(x)) <= {0., 1.}:
                y[(x > 0) & (rng.random(n) < effect)] = 1
            else:
                y += effect * (x - usual)
            out.append((number[dates[i]], x, y))
        return out
    return world


def pacific():
    """S02: mean log length of codas per clan and date; dates of one clan at
    one place up to two days apart are one encounter."""
    day = defaultdict(list)
    for r in rows("S02/pacific_coda_data.csv"):
        g = [float(v) for k, v in r.items()
             if k.startswith("ICI") and v not in ("", "NA", "#N/A")]
        if sum(g) > 0 and len(r["date"]) == 10 \
                and r["clan_name"] not in ("", "NA", "#N/A"):
            day[r["clan_name"], r["loc"], date.fromisoformat(r["date"])
                ].append(np.log(sum(g)))
    keys = sorted(k for k in day if len(day[k]) >= 5)
    enc, last, e = [], None, -1
    for k in keys:
        if last is None or k[:2] != last[:2] or (k[2] - last[2]).days > 2:
            e += 1
        enc.append(e)
        last = k
    return np.array(enc), np.array([np.mean(day[k]) for k in keys])


def main():
    real, twice = dialogues()
    per = Counter(d for d, _ in real)
    print(f"S01: {len(real)} exchanges of two voices on {len(per)} dates, "
          f"{sorted(per.values(), reverse=True)} per date; "
          f"{twice} second views left out")
    rng = np.random.default_rng(0)
    for name, of, made in (("calls in 5 s slots", as_slots, nb.exchanges),
                           ("coda length, log s", as_tempo, nb.tempo)):
        series = [z for _, two in real for z in of(two)]
        print(f"\n{name}\n  length, quartiles "
              f"{np.quantile([len(z) for z in series], (.25, .5, .75))}")
        print("  real ", shape(series))
        fake = [z for _ in range(20) for _, *p in made(rng) for z in p]
        print("  made ", shape(fake))
    enc, value = pacific()
    size = np.bincount(enc)
    m = np.bincount(enc, value) / size
    inside = ((value - m[enc])**2).sum() / (len(enc) - len(size))
    print(f"\nS02: {len(enc)} clan-dates in {len(size)} encounters, dates "
          f"per encounter {dict(sorted(Counter(size.tolist()).items()))}; "
          f"SD of dates inside an encounter {inside**.5:.2f}, all "
          f"{value.std():.2f}")

    slots = displaced([(d, as_slots(t)) for d, t in real])
    pace = displaced([(d, as_tempo(t)) for d, t in real])

    def label(rng, effect=0.):
        half = rng.permutation(len(size)) < len(size) // 2
        return enc, half[enc], value + effect * half[enc]

    print(f"\nReal series that cannot answer each other, {STUDIES} studies "
          f"a cell\n{nb.HEAD}")
    worlds = {nb.exchanges: slots, nb.tempo: pace, nb.dated: label}
    for name, world, usual, fixed, effect in nb.BENCH:
        if world in worlds:
            nb.line(name, worlds[world], usual, fixed,
                    .2 if world is nb.dated else effect, STUDIES)

    print("\nRotation inside an exchange, calls: shifts nearer than so many "
          "slots left out.\nAlarms at .05 without and with the true position "
          "in the pool; found at p <= .05")
    for band in (1, 2, 3, 6):
        for keep in (False, True):
            def test(study, rng):
                return nb.rotate(study, rng, band, keep)
            none, some = (nb.pvalues(test, slots, STUDIES, seed, effect=e)
                          for seed, e in ((1, 0.), (2, .25)))
            print(f"  {band} {'with   ' if keep else 'without'} "
                  f"{100*nb.rates(none)[.05][0]:5.1f} "
                  f"{100*nb.rates(some)[.05][0]:5.1f}", flush=True)
    print("\nShuffling coda lengths inside an exchange in blocks: alarms at "
          ".05")
    for block in (1, 2, 4, 8):
        p = nb.pvalues(lambda s, r: nb.shuffle_exchange(s, r, block), pace,
                       STUDIES)
        print(f"  {block} codas {100*nb.rates(p)[.05][0]:5.1f}", flush=True)


if __name__ == "__main__":
    main()
