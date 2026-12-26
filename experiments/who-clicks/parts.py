"""parts.py TABLE.csv: questions 1 and 2 in parts. Is there a kind of case in which the voice does not work? Uses the tables and rules of score.py"""
import contextlib
import io

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import score as q
R, v, MOVED = q.R, q.v, 1702288800                                       # the place of hydrophone B3 is measured from 11 December 10:00 UTC on
far, again, rng = [], [], np.random.default_rng(1)
for s, t, i, j in q.two:
    a, b = R["voice" + s][i], R["voice" + s][j]
    if q.clear[s][i] and q.clear[s][j] and q.turn(i, j) >= 3 and q.gap(a, b) >= q.DIFFER:
        far += [(i, j, i, q.gap(R["voice" + f][i], a) < q.gap(R["voice" + f][i], b), q.gap(a, b), f, a, b) for f in ("C", "AB".replace(s, "")) if q.clear[f][i]]
    if q.clear[""][i] and q.clear[""][j] and q.turn(i, j) >= 5 and q.gap(v[i], v[j]) >= q.DIFFER:
        again += [(i, j, m, q.gap(v[m], v[i]) < q.gap(v[m], v[j]), q.gap(v[i], v[j]), "", v[i], v[j]) for k in (60, 120, 180) for m in q.heard.get((s, t + k), [])
                  if q.clear[""][m] and q.turn(m, i) <= 2 and q.turn(m, j) >= 3]


def luck(rows, others):
    """What is right by chance: the voice asked about is that of another clear train of the group, read at the same place"""
    draws = []
    for i, _, _, _, _, place, a, b in rows:
        pool = R["voice" + place][q.clear[place] & q.own & (R["site"] == R["site"][i]) & others(i)]
        if len(pool):
            x = rng.choice(pool, 2000)
            draws.append(q.gap(x, a) < q.gap(x, b))
    return f"{np.mean(draws):.1%}, 97.5% of draws at most {np.quantile(np.mean(draws, 0), .975):.1%}, for {len(draws)} of {len(rows)} cases"


for title, rows in (("1. far ears", far), ("2. found again", again)):
    x = np.array([r[:5] for r in rows], float)
    i, j, m = x[:, :3].astype(int).T
    right, apart, many = x[:, 3], x[:, 4], np.array([len(q.heard[R["site"][k], round(float(R["time"][k]))]) for k in i])
    level, pace = abs(R["level"][i] - R["level"][j]), abs(np.log(R["gap"][i] / R["gap"][j]))
    print(title)
    print("  by chance, a voice of another night:", luck(rows, lambda i: q.NIGHT != q.NIGHT[i]))
    print("  by chance, a voice of the same night, an hour or more away:", luck(rows, lambda i: (q.NIGHT == q.NIGHT[i]) & (abs(R["time"] - R["time"][i]) >= 3600)))
    for name, k in (("all", right >= 0), ("group A", R["site"][i] == "A"), ("group B", R["site"][i] == "B"),
                    ("group B before its third hydrophone was placed again", (R["site"][i] == "B") & (R["time"][i] < MOVED)), ("group B after", (R["site"][i] == "B") & (R["time"][i] >= MOVED)),
                    ("voices .1 to .2 ms apart", apart < .2), (".2 to .4", (apart >= .2) & (apart < .4)), (".4 to .8", (apart >= .4) & (apart < .8)), (".8 or more", apart >= .8),
                    ("two whales in that minute", many == 2), ("three", many == 3), ("four or more", many >= 4),
                    ("at most 15% of clicks at one lag after another whale's, not 30%", np.maximum.reduce([R["share"][i], R["share"][j], R["share"][m]]) < .15),
                    ("equally loud, within 3 dB, and equally fast, within 10%", (level <= 3) & (pace <= np.log(1.1)))):
        print(f"  {name}: " + (f"{right[k].sum():.0f} of {k.sum()}, {right[k].mean():.0%}, {len(set(q.NIGHT[i[k]]))} nights" if k.any() else "no case"))
