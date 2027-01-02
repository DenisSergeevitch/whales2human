"""Does a whale click differently when another whale hunts beside it? The same whale, alone and in company, within three hours. See company-plan.md.

    python3 company.py development     2022
    python3 company.py power           how sure the test would be. The sign of every week is drawn, so the answer stays hidden
    python3 company.py test            the planned score, once"""
import csv
import gzip
import sys

import numpy as np

import who as W
from way import TRACKS

TEST = ("2023", "2024", "georges2022", "georges2023", "georges2024", "jordan2023", "wilkinson2024", "basin2023", "jordan2022", "wilkinson2023", "basin2021")
HOURS = 0.2, 3.0                     # between the two recordings
APART, OVER = 15.0, 60.0             # company: degrees away, and seconds in which both click
LIMIT = {"pace": 0.08, "level": 2.0}  # a change below this is called none: 8% of the interval, 2 dB
UNIT = {"pace": "log interval", "level": "dB"}
FEW = 100, 10                        # whales and weeks needed


def load(name):
    """who.load with the loudness, and 1 in company, 0 alone, -1 neither for every whale"""
    d = W.load(name)
    folder = W.HERE.parent / "aeon"
    rows = [r for r in csv.DictReader(open(folder / W.PACE[name][0])) if r["station_day"][:-8] == W.PACE[name][1]]
    num = lambda k: np.array([float(r[k]) if r[k] else np.nan for r in rows])
    d["level"], start, end = num("snr") + num("noise"), num("start"), num("end")
    heard = {}
    for r in csv.DictReader(gzip.open(folder / TRACKS[W.PACE[name][0]], "rt")):
        if r["tilt"] == "0" and r["station_day"][:-8] == W.PACE[name][1]:
            heard.setdefault(r["recording"], {}).setdefault(int(r["whale"]), []).append(float(r["bearing"]))
    of = {}
    for n, r in enumerate(d["rec"]):
        of.setdefault(r, []).append(n)
    d["with"] = np.full(len(rows), -1)
    for n, r in enumerate(rows):
        other = [m for m in of[r["recording"]] if m != n]
        if any(abs((d["bearing"][m] - d["bearing"][n] + 180) % 360 - 180) >= APART and min(end[m], end[n]) - max(start[m], start[n]) >= OVER for m in other):
            d["with"][n] = 1
        elif not other and len(heard[r["recording"]]) == 1:
            d["with"][n] = 0
    return d


def pairs(names):
    """whale in company, the same whale alone within the hours: company less alone, weight, week, and 1 if the company came later"""
    out = {k: [] for k in ("pace", "level", "whale", "week", "later", "name")}
    for name in names:
        d = load(name)
        i, j, dt, one, kind = W.relate(d)
        m = ~one & (dt > HOURS[0]) & (dt < HOURS[1]) & (kind == 1) & (d["with"][i] + d["with"][j] == 1) & (d["with"][i] >= 0) & (d["with"][j] >= 0)
        i, j = i[m], j[m]
        c, a = np.where(d["with"][i] == 1, i, j), np.where(d["with"][i] == 1, j, i)
        for k, v in (("pace", d["pace"][c] - d["pace"][a]), ("level", d["level"][c] - d["level"][a]), ("whale", [f"{name} {x}" for x in c]), ("week", d["week"][c]), ("later", c == i), ("name", [name] * len(c))):
            out[k].append(np.array(v))
    out = {k: np.concatenate(v) for k, v in out.items()}
    n = np.unique(out["whale"], return_inverse=True)[1]
    return dict(out, share=1 / np.bincount(n)[n])


def change(v, w, week, reps=4000):
    """mean, every whale in company counts once, whole weeks drawn"""
    g = np.unique(week, return_inverse=True)[1]
    n, m = np.bincount(g, w * v), np.bincount(g, w)
    r = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    return n.sum() / m.sum(), np.percentile(n[r].sum(1) / m[r].sum(1), [2.5, 97.5])


def verdict(k, q, whales, weeks):
    if whales < FEW[0] or weeks < FEW[1]:
        return "no verdict"
    moved, small = q[0] > 0 or q[1] < 0, q[0] > -LIMIT[k] and q[1] < LIMIT[k]
    return ("CHANGES, but by less than the limit" if small else "CHANGES") if moved else "NO CHANGE beyond the limit" if small else "open"


def say(label, p, k, m=None):
    m = np.ones(len(p["pace"]), bool) if m is None else m
    if m.sum() < 5:
        return print(f"  {label:46s} {k:5s} too few, {m.sum()} pairs")
    e, q = change(p[k][m], p["share"][m], p["week"][m])
    whales, weeks = len(set(p["whale"][m])), len(set(p["week"][m]))
    print(f"  {label:46s} {k:5s} {e:+.3f} ({q[0]:+.3f} to {q[1]:+.3f}) {UNIT[k]}, {m.sum()} pairs, {whales} whales in company, {weeks} weeks")
    return q, whales, weeks


def main(what):
    p = pairs(("2022",) if what == "development" else TEST if what == "test" else TEST[:8])
    if what == "power":
        rng, weeks = np.random.default_rng(5), np.unique(p["week"], return_inverse=True)[1]
        print(len(p["pace"]), "pairs,", len(set(p["whale"])), "whales in company,", weeks.max() + 1, "weeks")
        for k in LIMIT:
            for true in (0, .5, 1, 1.5, 2):
                out = []
                for _ in range(300):
                    v = p[k] * rng.choice([-1, 1], weeks.max() + 1)[weeks] + true * LIMIT[k]
                    out.append(verdict(k, change(v, p["share"], p["week"], 1000)[1], 999, 99))
                print(f"  {k}, true change {true * LIMIT[k]:.3f}:", ", ".join(f"{x} {out.count(x) / 300:.0%}" for x in sorted(set(out))))
        return
    for k in LIMIT:
        print("  ->", k, verdict(k, *say("IN COMPANY LESS ALONE", p, k)))
    for k in LIMIT:
        say("company in the later recording", p, k, p["later"])
        say("company in the earlier recording", p, k, ~p["later"])
        for n in dict.fromkeys(p["name"]):
            if what == "test":
                say(n, p, k, p["name"] == n)


if __name__ == "__main__":
    main(sys.argv[1])
