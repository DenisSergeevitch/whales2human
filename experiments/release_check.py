"""Post-review sensitivity check for both T-225 analyses, on pinned S01 only."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
import json
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat_bounds as bounds


# Suspected releases in file seconds, experiments/dive.py at 76e9ce9.
# The pressure analysis there also uses a 30 s safety margin.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
         "sw119a": 33470, "sw119b": 31620}


def keep(call, margin):
    return call.tag not in FLAGS or call.end < FLAGS[call.tag] - margin


def unaffected(pair, removed):
    return all(c.row not in removed for t in pair for c in (t.a, t.c, *t.speakers))


def score(pairs):
    days = {}
    for x, y in pairs:
        row = days.setdefault(x.a.day, [0, 0, 0])
        row[0] += 1
        row[1] += x.repeat
        row[2] += y.repeat
    diffs = [Fraction(a-b, n) for n, a, b in days.values()]
    hits = sum(sum(d*s for d, s in zip(diffs, signs)) >= sum(diffs)
               for signs in product([-1, 1], repeat=len(diffs)))
    return dict(counts=bounds.counts(pairs), by_date=days,
                equal_date_pp=float(100*mean(diffs)), tail=[hits, 2**len(diffs)])


def analyze(t, events):
    pairs = t.match(events)
    days = set(t.DAYS.values())
    with redirect_stdout(StringIO()):
        stats, _ = bounds.by_date(t, events, days)
    capacity = bounds.capacity(events, days)
    return dict(eligible=len(events), primary=score(pairs),
                same_rec=score(t.match(events, same_rec=True)),
                greedy=score(t.match(events, disjoint=True)),
                candidates=sum(sum(v) for v in capacity["delta_minus_zero_plus"].values()),
                four_distinct=sum(v["edges"] for v in stats.values()),
                floor=capacity["floor"], positive_possible=capacity["positive_possible"],
                matching={k: bounds.summary(stats, k) for k in ("free", "best", "near", "same_rec")})


def compare(t, rows, events, margin):
    retained = [c for c in rows if keep(c, margin)]
    lost = {c.row: c for c in rows if not keep(c, margin)}
    # Exact for this release. Each REC loses only a suffix, and removing
    # disputed-source candidates changes no retained credit. Thus removing
    # transitions touching that suffix keeps every surviving history intact.
    last = {}
    for c in retained:
        last[c.rec] = max(last.get(c.rec, c.end), c.end)
    bounds.require(all(c.rec not in last or last[c.rec] < c.start for c in lost.values()),
                   "Cut intersects retained history. Rebuild fixed-tag screening.")
    bounds.require(t.disputed(retained) == t.disputed(rows) - lost.keys(),
                   "Cross-tag credit changed. Rebuild fixed-tag screening.")
    fixed = [e for e in events if unaffected((e,), lost)]
    original = t.match(events)
    frozen = [p for p in original if unaffected(p, lost)]
    bounds.require(t.match(fixed) == frozen, "Rematching changed the surviving controls")
    # Now apply the original recorder selection to the truncated input.
    rebuilt, log = bounds.screen(t, retained)
    return dict(removed=dict(Counter(c.tag for c in lost.values())),
                removed_role1=sum(c.wearer for c in lost.values()),
                crossing=sum(c.start < FLAGS[c.tag]-margin for c in lost.values()),
                affected=[(x.a.row, x.c.row, y.a.row, y.c.row)
                          for x, y in original if not unaffected((x, y), lost)],
                role1_counts=dict(Counter(c.tag for c in retained if c.wearer)),
                selection=log[0], fixed=analyze(t, fixed), reselected=analyze(t, rebuilt))


def run(path):
    t = bounds.original()
    rows = t.read(path)
    events, log = bounds.screen(t, rows)
    return dict(original=analyze(t, events), selection=log[0],
                flag=compare(t, rows, events, 0), early=compare(t, rows, events, 30))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    print(json.dumps(run(parser.parse_args().s01), indent=2, allow_nan=False))
