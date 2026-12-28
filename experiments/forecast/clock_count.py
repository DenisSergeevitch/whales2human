"""How many pairs of recordings that began exactly 20 minutes apart did the old clock lose? Counts only, no score. Written after a question by @DenisSergeevitch.

    python3 clock_count.py

A pair is two recordings of one recorder at one place, the later one 1,200 seconds after the earlier one by the names of the files. It is lost if the difference of the two in hours
since 2017, as numbers with decimals, is below 20/60. Three rules: both recordings hold a whale; both hold a whale with a value of its own (pace and depth: after what is usual at the place is taken away);
and of these only the pairs that can enter a forecast, because the later recording has a minute with values before and after it. The third rule gives the 532 of
1,827 which our Codex agent counted in the northeast tables, the first two the 542 of 1,867 and the 539 of 1,853 of the maintainer."""
import warnings

import numpy as np

import forecast as F

RULES = ("both hold a whale", "a value on both", "can enter a forecast")
NAMES = {"depth": "depth", "side": "sideways speed", "rate": "speed up or down"}


def count(kind, name):
    """for each recorder: lost and all pairs by the three rules"""
    v, _, _, rec, site = F.table(kind, name)
    hour = F.stamp(rec)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind in ("pace", "depth"):
            v = v - F.usual(v, hour, rec, site)[:, None]
        value = np.isfinite(np.nanmean(v, 1))
        minute = value & (np.isfinite(F.window(v, 1, 2)) & np.isfinite(F.window(v, -2, -1)))[:, 1:28].any(1)
    out = {}
    for s in np.unique(site):
        at = [{r: h for r, h, o in zip(rec, hour, (site == s) & k) if o} for k in (np.ones(len(rec), bool), value, minute)]
        for early, late in ((at[0], at[0]), (at[1], at[1]), (at[1], at[2])):
            by = {round(h * 3600): h for h in early.values()}
            back = [h - by[round(h * 3600) - 1200] for h in late.values() if round(h * 3600) - 1200 in by]
            out.setdefault(str(s), []).append((sum(b < F.HOUR[0] for b in back), len(back)))
    return out


def line(name, rows):
    print(f"{name:34s}" + "".join(f"{f'{a:,} of {b:,}':>22s}" for a, b in rows))


if __name__ == "__main__":
    print(f"{'lost by the old clock, of all':34s}" + "".join(f"{r:>22s}" for r in RULES))
    groups = {"northeast tables": [], "all tables": []}
    print("click pace")
    for name in F.FILES["development"][1] + F.FILES["test"][1]:
        c = count("pace", name)
        whole = np.sum(list(c.values()), 0)
        line(name, whole)
        for s, rows in c.items():
            line("    " + s, rows)
        for g in groups:
            if g == "all tables" or name.startswith("northeast"):
                groups[g].append(whole)
    for g, w in groups.items():
        line(g, np.sum(w, 0))
    for kind, lab in NAMES.items():
        line(lab + ", all tables", np.sum([x for n in F.FILES["development"][0] + F.FILES["test"][0] for x in count(kind, n).values()], 0))
