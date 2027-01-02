#!/usr/bin/env python3
"""Reads each recording once and hears it with all versions of the echo tools: version 3 and version 4 (../echo-version-4/read4.py), then version 3 again and the mended version 4 (../mended-finder/read41.py), which now also leaves out the ticks of the recorder (no_ticks.py) and the beats of ships (no_beat.py). Nothing else of these programs is changed.

    python3 read_both.py LIST OUT [PROCESSES]         OUT/four and OUT/mended, as those programs write them
    python3 read_both.py tables OUT FOLDER            the tables of both, FOLDER/four and FOLDER/mended

The place in the list stands in the column deployment (recorders.csv). The recorded sound is fetched once and not kept.
"""
import csv, json, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import places_here
import read4 as r, finder4, take_out4, louder_too
FOUR = r.look, r.one_island, take_out4.finder4
import read41, mended4, no_ticks, no_beat
FIND41 = no_ticks.without(mended4.find41)


def find41(z, old=None, name=None, more=False):
    o = FIND41(z, old, name, more); q = no_ticks.sounds(z); return (no_beat.drop(q["t"], q["s"], z["L"], r.l.FB, o[0]), *o[1:])


mended4.find41, mended4.lines41 = find41, no_ticks.without(mended4.lines41)
MENDED = read41.look, read41.island, type("mended", (), dict(find4=staticmethod(read41.find), sounds=staticmethod(no_ticks.sounds)))
LAST, SAID = {}, []


def judged(look):
    """The same look, and beside each line what louder_too.py says of it."""
    def run(z, seed):
        L, S, V = look(z, seed)
        if any(L.values()): y = finder4.sounds(z); SAID.extend([*(louder_too.follow(y["t"], y["s"], z["L"], r.l.FB, u[0], u[1] + d, u[2]) for d in (0, louder_too.FAR)), *(no_beat.twice(y["t"], y["s"], z["L"], r.l.FB, u[0], u[1] + d, u[2]) for d in (0, louder_too.FAR))] for k in r.SETS for u in L[k])
        return L, S, V
    return run


def by_lines(L):
    """The kinds of sounds for the cleaning, as in read4.py, but a line counts only if louder_too.py confirms it. doubt: at a line that is not confirmed."""
    def groups(z):
        y = finder4.sounds(z); good = [u for u in L if louder_too.confirmed(louder_too.follow(y["t"], y["s"], z["L"], r.l.FB, *u[:3])[1], no_beat.twice(y["t"], y["s"], z["L"], r.l.FB, *u[:3]))]; t, s = r.listed(z); loud = s >= 18
        on = lambda K, d: (r.r4.there(t, z["t"][r.fa.behind(z, K, d)]) & loud) if K else np.zeros(len(t), bool); line = on(good, 0.); doubt = on(L, 0.) & ~line; later = on(good, 40.) & ~line & ~doubt; return t, s, dict(line=line, doubt=doubt, later=later, neither=loud & ~line & ~doubt & ~later, faint=~loud)
    return groups


r.by_lines = by_lines


def fetch(name, size):
    if name not in LAST: LAST.clear(); LAST[name] = FAR(name, size)
    return LAST[name]


FAR, r.rh.fetch = r.rh.fetch, fetch


def one(j):
    row, out = j; o = []
    for k, (look, island, finder) in (("four", FOUR), ("mended", MENDED)):
        r.look, take_out4.finder4 = judged(look), finder; SAID.clear(); f = pathlib.Path(out) / k; f.mkdir(parents=True, exist_ok=True); o.append(k + ": " + island((row, str(f)))); f /= f"i_p_{row['deployment']}_{r.w.stamp(row['file'])}.json"; n = json.loads(f.read_text())
        if "said" not in n and "lines" in n: assert len(SAID) == len(n["lines"]), (len(SAID), len(n["lines"])); n["said"] = [[a[0], a[1], b[1], c, d] for a, b, c, d in SAID]; f.write_text(json.dumps(n, default=float))
    LAST.clear(); return "  ".join(o)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "tables":
        for k in ("four", "mended"): p = pathlib.Path(a[2]) / k; p.mkdir(parents=True, exist_ok=True); r.tables(str(pathlib.Path(a[1]) / k), str(p)); N = [json.loads(f.read_text()) for f in sorted((pathlib.Path(a[1]) / k).glob("i_*.json"))]; r.write(p / "islands-said.csv.gz", "recording finder piece mid ms way score sounds follow wrong twice wrong_twice".split(), [[n["recording"], *v, q[0], *(None if x is None else round(x, 3) for x in q[1:])] for n in N if "said" in n for v, q in zip(n["lines"], n["said"])])
        sys.exit()
    w = r.w; w.PREFIX, w.BUCKET = places_here.ISLANDS; r.r4.load(); w.PREFIX, w.BUCKET = places_here.HERE_; w.HEAD.clear(); w.LINE.clear(); J = [(q, a[1]) for q in csv.DictReader(open(a[0]))]; t = time.time()
    with get_context("fork").Pool(int(a[2]) if a[2:] else 4, maxtasksperchild=4) as p:
        for i, s in enumerate(p.imap_unordered(one, J, 1), 1): print(i, "of", len(J), s, "|", round(time.time() - t), "s in all", flush=True)
