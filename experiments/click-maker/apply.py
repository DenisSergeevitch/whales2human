"""Exploratory: whose are the dive starts that sit beside clicks two tags share?

apply.py D              counts for each tag, with the cue of click_maker.py
apply.py D SCORER       also repeats the score of #1328 with only the other whale's and unnamed starts removed

D holds clall.txt, and for the second use the two files that scorer needs. SCORER is the folder of silence_or_schedule.py.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "companion-stop")]
import click_maker as m  # noqa: E402
import companion_stop as cs  # noqa: E402

GROUPS = {**cs.SHARED_CLICKS, "sw19_241": [{"sw19_241a": 0, "sw19_241b": 4230.0}]}


def owners(clicks):
    """For each tag, its complete dives that begin within 60 s of a shared click: (start, own, other's or unnamed)."""
    out = {}
    for groups in GROUPS.values():
        for g in groups:
            whale = {t: cs.Whale(*clicks[t]) for t in g}
            for a in g:
                w = whale[a]
                for b in (t for t in g if t != a):
                    hit = w.whole & cs.beside(w.start, cs.shared(w.t + g[a], whale[b].t + g[b]) - g[a])
                    if not hit.any():
                        continue
                    ta, tb = clicks[a][0], clicks[b][0] + g[b] - g[a]
                    found = [(x, m.maker(ta, tb, x)) for x in m.bouts(ta, tb)]
                    for s in w.start[hit]:
                        near = {who for x, who in found if (np.abs(x[:, 0] - s) < 60).any()}
                        who = near.pop() if len(near) == 1 else None
                        out.setdefault(a, {}).setdefault(s, set()).add({"a": "own", "b": "other's", None: "unnamed"}[who])
    return {t: {s: v.pop() if len(v) == 1 else "unnamed" for s, v in d.items()} for t, d in out.items()}


def show(who):
    total = dict.fromkeys(("own", "other's", "unnamed"), 0)
    for t, d in who.items():
        n = {k: list(d.values()).count(k) for k in total}
        total = {k: total[k] + n[k] for k in total}
        print(f"  {t}  " + "  ".join(f"{k} {v}" for k, v in n.items()))
    for name, part in (("close pairs", [t for t in who if "241" not in t]), ("Norway", [t for t in who if "241" in t])):
        print(f"  {name}: " + ", ".join(f"{k} {sum(list(who[t].values()).count(k) for t in part)}" for k in total))


def rescore(who, folder, scorer):
    sys.path.insert(0, scorer)
    import silence_or_schedule as s
    rng = np.random.default_rng(20261222)
    for label, drop in (("every doubtful start dropped", ("own", "other's", "unnamed")), ("own starts kept", ("other's", "unnamed"))):
        print(label)
        dates = s.load(Path(folder))
        for d in dates.values():
            bad = {t: [x for x, k in who.get(t, {}).items() if k in drop] for t in d.start}
            keep = {t: ~np.isin(d.start[t], bad[t]) for t in d.start}
            gone = {round(x, 3) for t in d.start for x in d.length[t][~keep[t]]}
            for t in d.start:
                number = np.cumsum(keep[t]) - 1
                d.link[t] = [(number[i], lag, age) for i, lag, age in d.link[t] if keep[t][i] and round(age + lag, 3) not in gone]
            for t in d.start:
                d.start[t], d.length[t] = d.start[t][keep[t]], d.length[t][keep[t]]
            d.tags = [t for t in d.start if len(d.start[t]) > 1]
        for name in list(s.SETS)[:3]:
            days = [dates[x] for x in s.SETS[name]]
            print(f"  later starts {sum(s.NEAR <= x[1] < s.FAR for d in days for t in d.tags for x in d.link[t])}", end="")
            s.tell(name, days, rng, 4999)


if __name__ == "__main__":
    data = cs.read(Path(sys.argv[1]) / "clall.txt")
    result = owners(data)
    show(result)
    if sys.argv[2:]:
        rescore(result, sys.argv[1], sys.argv[2])
