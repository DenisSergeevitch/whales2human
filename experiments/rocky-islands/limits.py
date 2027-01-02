#!/usr/bin/env python3
"""Would other limits say another thing? Every line is one count with one thing changed and all else as in plan.md. No vote.

    python3 limits.py whales.csv minutes.csv beside.csv second_hours.csv [sonar.csv] > limits.txt
"""
import contextlib, io, pathlib, sys, tempfile
import csv
import numpy as np
import islands
import second_look, verdict, who_counts
from more import when
from rules import column
from verdict import NUMBERS, load, rule1, rule2, strengths, two, units

TRIES, DAYS = 4000, 10.


def counted(files, second, **limits):
    """The whales that count, both lists as one, with other limits in who_counts.py."""
    old = {k: getattr(who_counts, k) for k in limits}; [setattr(who_counts, k, v) for k, v in limits.items()]
    try: rows = who_counts.counted(*files)
    finally: [setattr(who_counts, k, v) for k, v in old.items()]
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        a, b, c = (str(pathlib.Path(d) / x) for x in ("all.csv", "counted.csv", "first.csv"))
        with open(a, "w", newline="") as f: o = csv.DictWriter(f, who_counts.COLUMNS); o.writeheader(); o.writerows({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
        second_look.join(a, second, b, c); return load(b), load(c)


def curve(degree):
    """The angle taken out by another curve; 0 is not at all."""
    def rest(R, y, out=("angle",)): s = np.sin(np.radians(column(R, "angle"))); return y - np.polyval(np.polyfit(s, y, degree), s)
    return rest


def apart(R, last=False):
    """One recording in ten days for each hydrophone at each place, beginning with the first or with the last."""
    t = {}; keep = set(); [t.setdefault((r["place"], r["hydrophone"]), {}).__setitem__(r["recording"], when(r["recording"])) for r in R]
    for v in t.values():
        far = None
        for q, x in sorted(v.items(), key=lambda z: -z[1] if last else z[1]):
            if far is None or abs(x - far) >= DAYS: keep.add(q); far = x
    return [r for r in R if r["recording"] in keep]


def line(name, R, J):
    c = [rule1(R, k, tries=TRIES) for k, _ in NUMBERS]; P, v = two(units(R, "all_db")); text = f"{name:58s} {len(R):4d} {len({r['recording'] for r in R}):4d}   {len(v):3d} {len(set(P)):3d}   {c[0]:.4f}  {c[1]:.4f}"
    if J: s, r, p, _ = rule2(R, "all_db", J); text += f"   {len(s)}  {r:+.2f}  {p:.3f}"
    print(text, flush=True)


if __name__ == "__main__":
    F, second, J = sys.argv[1:4], sys.argv[4], strengths(sys.argv[5]) if sys.argv[5:] else None
    print("what is changed                                           whales, recordings; hydrophones, places; chance of rule 1 for what comes back and for the stretch" + ("; sites, rank correlation and chance of rule 2" if J else ""))
    R, first = counted(F, second); line("as planned", R, J); line("the first list alone", first, J)
    for v in (5., 5.5, 6.5, 7.): line(f"the first return at {v} ms or later (6)", counted(F, second, FIRST=v)[0], J)
    for v in (4, 5, 7): line(f"{v} minutes with such a return or more (3)", counted(F, second, FEW=v)[0], J)
    for v in (-27., -33., -36.): line(f"noise of {v:.0f} dB or less (-30)", counted(F, second, NOISE=v)[0], J)
    for v in (.01, .1): line(f"at most {100 * v:.0f} of 100 clicks cut off (5)", counted(F, second, CUT=v)[0], J)
    for v in (.015, .05, .08): line(f"echo off the surface moves by {100 * v:g} of 100 or more (3)", counted(F, second, STILL=v)[0], J)
    for v in (2, 4, 5): old, verdict.RECORDINGS = verdict.RECORDINGS, v; line(f"{v} recordings or more for a hydrophone (3)", R, None); verdict.RECORDINGS = old
    if J:
        for v in (3, 4, 7): old, verdict.PLACE = verdict.PLACE, v; line(f"{v} recordings or more for a site (5)", R, J); verdict.PLACE = old
    old = verdict.rest
    for v, name in ((0, "the angle not taken out"), (1, "the angle taken out by a straight line"), (3, "the angle taken out by a curve of third degree")): verdict.rest = curve(v); line(name, R, J); verdict.rest = old
    line("without whales whose echo is below the least that we can tell", [r for r in R if r["all_db"] > -37.9], J)
    line("one recording in ten days, the first ones", apart(R), J); line("one recording in ten days, the last ones", apart(R, True), J)
    n = {}; [n.__setitem__(r["recording"], n.get(r["recording"], 0) + 1) for r in R]; line("only the first whale of every recording", [r for i, r in enumerate(R) if r["recording"] not in {q["recording"] for q in R[:i]}], J); line("without recordings that hold four whales or more", [r for r in R if n[r["recording"]] < 4], J)
