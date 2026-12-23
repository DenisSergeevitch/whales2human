"""T-240 and T-250 to T-274: post hoc sensitivity checks of the score on the six later dates of S01.

Usage: python3 -s experiments/s01_later_dates.py PATH/sperm-whale-dialogues.csv PATH/DominicaCodas.csv
Needs NumPy. Imports the 21 scorers unchanged. Fits on the seven development dates, as they do, and scores the later dates
five ways. Published: six dates. Two checks on calendar gaps alone: without 1 April 2015, one day after 31 March, and those
five dates with dates at most three days apart joined. Two on who was recorded: six dates joined by the unit of their codas,
or by an identified whale in common. A group counts once, by the mean of its cases. None of them defines an encounter: a gap
in days does not say whether the same whales were met, and one unit or whale can be met again in another year.
"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from importlib import import_module
from pathlib import Path

import numpy as np

import final_slowdown

SERIES = """change_following count_direction cross_transition ending_following fast_invites floor_holding interrupted_yields
matched_repeats opener_invites opening_pause_invites quick_answer_quick_return rare_answers_rare rare_invites regular_invites
regularity_following speedup_invites stereotyped_run switch_contagion tempo_following long_coda_long_pause""".split()
LATER = dict(sw091b=date(2015, 4, 1), sw097a=date(2015, 4, 7), sw100b=date(2015, 4, 10),
             sw115b=date(2016, 4, 24), sw133b=date(2016, 5, 12), sw134a=date(2016, 5, 13))


def series_gains(name, path):
    """Per-case gain on each later date, by the module's own functions."""
    m = import_module(name)
    recs = m.read(path)
    freq = m.frequencies(recs)
    dev, later = (m.collect(recs, tags, freq, Counter()) for tags in (m.DEV, m.LATER))
    out = {}
    for t in m.LATER:
        both = dev + [c for c in later if c["tag"] == t]
        old, new = np.arange(len(dev)), np.arange(len(dev), len(both))
        if len(new):
            out[t] = m.losses(both, old, new) - m.losses(both, old, new, m.cue_values(both))
    return out


def slowdown_gains(path):
    m = final_slowdown
    recs = m.read(path)
    dev, later = (m.cases(recs, tags, 2.0, defaultdict(int)) for tags in (m.DEV, set(m.LATER)))
    (B, A, y), (Bl, Al, yl) = m.design(dev), m.design(later)
    gain = (m.fit(B, y)[0](Bl) - yl) ** 2 - (m.fit(A, y)[0](Al) - yl) ** 2
    tag = np.array([c["tag"] for c in later])
    return {t: gain[tag == t] for t in m.LATER if (tag == t).any()}


def line(groups):
    g = [float(np.mean(x)) for x in groups]
    return f"{np.mean(g):+.5f} {sum(x > 0 for x in g)}/{len(g)}"


def recorded(path):
    """{date: units} and {date: identified whales} of the codas in DominicaCodas.csv. IDN 0 is an unidentified whale."""
    units, whales = defaultdict(Counter), defaultdict(Counter)
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
            units[date(y, m, d)][r["Unit"]] += 1
            if r["IDN"] != "0":
                whales[date(y, m, d)][r["IDN"]] += 1
    return units, whales


def joined(gains, together):
    """Cases of each group of dates. Two dates are in one group if they are together, directly or through others."""
    groups = []
    for t in gains:
        near = [g for g in groups if any(together(LATER[t], LATER[o]) for o in g)]
        groups = [g for g in groups if g not in near] + [[o for g in near for o in g] + [t]]
    return [np.concatenate([gains[t] for t in g]) for g in groups]


def main():
    path = Path(sys.argv[1])
    units, whales = recorded(sys.argv[2])
    first = [date.fromisoformat(d) for d in final_slowdown.DEV.values()]
    print("date, codas by unit, codas by identified whale (* also on a development date)")
    for d in sorted({*first, *LATER.values()}):
        old = set() if d in first else {k for x in first for k in (*units[x], *whales[x])}
        print(" ", d, "development" if d in first else "later      ", *(
            ", ".join(f"{k}{'*' * (k in old)} {n}" for k, n in sorted(c[d].items())) + end for c, end in ((units, " |"), (whales, ""))))
    rules = dict(gap=lambda a, b: abs((a - b).days) <= 3, unit=lambda a, b: bool(units[a].keys() & units[b].keys()),
                 whale=lambda a, b: bool(whales[a].keys() & whales[b].keys()))
    print(f"\n{'scorer':28}{'six dates':>15}{'no 1 April':>15}{'and 3-day gap':>15}{'by unit':>15}{'by whale':>15}   cases, gain on each date")
    for name in ["final_slowdown", *SERIES]:
        g = slowdown_gains(path) if name == "final_slowdown" else series_gains(name, path)
        five = {t: x for t, x in g.items() if t != "sw091b"}
        rows = (g.values(), five.values(), joined(five, rules["gap"]), joined(g, rules["unit"]), joined(g, rules["whale"]))
        print(f"{name:28}" + "".join(f"{line(r):>15}" for r in rows) + "   "
              + " ".join(f"{t} {len(x)} {x.mean():+.5f}" for t, x in g.items()))


if __name__ == "__main__":
    main()
