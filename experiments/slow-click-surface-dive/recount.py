"""Second count, written after the score from the text of plan.md, without rule.py, surface.py or blind.py.

Reads the S148M minute table itself (pandas). Shared with the main program: only the reading of Figure V.2 (T-2258 thesis.py:
circle seconds and table-to-drawing clock shift), which T-2258's own second program and the maintainer's recount checked.
The rotation chance is recomputed with a different generator stream (seed 7, 50,000 draws), so it may differ in the third decimal.

python3 -I recount.py --data DIR --out recount.txt"""
import argparse
import itertools
import math
import os
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "slow-click-hunt-over"))
import numpy as np
import rdata
import thesis

GAP199C = (7246, 8976)


def table(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rdata.read_rda(path)["mtab"]


def surface_rows(g, slow, curve_end, tagname):
    """List of dicts, one per moment, in time order."""
    t, z = g["sfromtot"].tolist(), g["depth_first"].tolist()
    rc, nb = g["RC_prop"].tolist(), g["nBUZZ"].tolist()
    n = len(t)
    ok_step = [i > 0 and abs(t[i] - t[i - 1] - 60) < 5 for i in range(n)]
    # dives: rows deeper than 10 m in a run of consecutive rows with a row <= 10 m before and after
    dives, i = [], 1
    while i < n:
        if ok_step[i] and not math.isnan(z[i]) and z[i] > 10 and not math.isnan(z[i - 1]) and z[i - 1] <= 10:
            j = i
            while j + 1 < n and ok_step[j + 1] and not math.isnan(z[j + 1]) and z[j + 1] > 10:
                j += 1
            if j + 1 < n and ok_step[j + 1] and not math.isnan(z[j + 1]) and z[j + 1] <= 10 and j - i + 1 >= 2:
                dives.append((i, j + 1))          # first deep row, first row back at <= 10 m
            i = j + 1
        else:
            i += 1
    out = []
    for k in range(len(dives) - 1):
        (a, b), (a2, _) = dives[k], dives[k + 1]
        if not all(ok_step[r] for r in range(b, a2 + 1)) or any(math.isnan(z[r]) or z[r] > 10 for r in range(b, a2)):
            continue
        for r in range(b, a2):
            sound = not math.isnan(nb[r]) and t[r] + 60 <= curve_end
            if tagname == "sw05_199c" and t[r] + 60 > GAP199C[0] and t[r] < GAP199C[1]:
                sound = False
            if not sound:
                continue
            mark = any(t[r] <= s < t[r] + 60 for s in slow)
            out.append(dict(surf=k, row=r, since=r - b, lndur=math.log(b - a), clk=None if math.isnan(rc[r]) else rc[r] > 6, left=a2 - r, mark=mark))
    return out


def expect(rows):
    for m in rows:
        picks = {}
        for c in rows:
            if c["surf"] == m["surf"]:
                continue
            ds, dd = abs(c["since"] - m["since"]), abs(c["lndur"] - m["lndur"])
            if ds > 3 or dd > .4 or (c["clk"] is not None and m["clk"] is not None and c["clk"] != m["clk"]):
                continue
            key = (ds / 3 + dd / .4, c["row"])
            if c["surf"] not in picks or key < picks[c["surf"]][0]:
                picks[c["surf"]] = (key, c["left"])
        m["exp"] = sum(v[1] for v in picks.values()) / len(picks) if picks else None


def cases(rows, marks):
    seen, firsts = set(), []
    for m, on in zip(rows, marks):
        if on and m["surf"] not in seen:
            seen.add(m["surf"])
            if m["exp"] is not None:
                firsts.append(m)
    return firsts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    mt, drawing, out, per = table(f"{a.data}/Manuscript_mtab_etab.Rd"), thesis.read(f"{a.data}/p106.svg"), [], {}
    for w, o in drawing.items():
        g = mt[mt["Tag_ID"] == w].sort_values("sfromtot", kind="stable")
        dummy = dict(t=g["sfromtot"].to_numpy(float), z=g["depth_first"].to_numpy(float), heard=np.ones(len(g), bool))
        placed, info = thesis.tag(o, dummy)
        L = np.concatenate(o["line"])
        rows = surface_rows(g, list(placed["slow"]), L[:, 0].max() - info["shift"], w)
        expect(rows)
        per[w] = rows
    rng, draws, total, obs, each = np.random.default_rng(7), 50000, np.zeros(50000), 0., {}
    for w, rows in per.items():
        marks = [m["mark"] for m in rows]
        c = cases(rows, marks)
        if not c:
            continue
        each[w] = (len(c), sum(m["left"] for m in c), sum(m["exp"] for m in c))
        obs += each[w][2] - each[w][1]
        roll = []
        for k in range(len(rows)):
            cc = cases(rows, marks[-k:] + marks[:-k] if k else marks)
            roll.append(sum(m["exp"] - m["left"] for m in cc))
        total += np.array(roll)[rng.integers(0, len(rows), draws)]
    g = {w: (e - s) for w, (n, s, e) in each.items()}
    gm = [g[w] / each[w][0] for w in each]
    pats = list(itertools.product((1, -1), repeat=len(gm)))
    flip = sum(1 for s in pats if sum(p * x for p, x in zip(s, gm)) >= sum(gm) - 1e-12) / len(pats)
    without = min(obs - v for v in g.values())
    n = sum(v[0] for v in each.values())
    chance = (1 + (total >= obs - 1e-9).sum()) / (1 + draws)
    held = n >= 10 and len(each) >= 5 and obs > 0 and chance < .05 and without > 0 and flip < .05
    out.append("whale: surface minutes with sound, marked, cases, minutes seen, expected")
    for w, rows in per.items():
        c = each.get(w, (0, 0, 0.))
        out.append(f"  {w}: {len(rows)}, {sum(m['mark'] for m in rows)}, {c[0]}, {c[1]}, {c[2]:.1f}")
    out.append(f"cases {n}, whales {len(each)}, seen {sum(v[1] for v in each.values())}, expected {sum(v[2] for v in each.values()):.1f}, "
               f"score {obs:.1f}, chance {chance:.4f} (seed 7, 50,000), without any one whale at least {without:.1f}, sign-flip {flip:.4f}")
    out.append("HELD" if held else ("NO DECISION" if n < 10 or len(each) < 5 else "NOT HELD"))
    # added after review (post hoc): numbers the text quotes besides the rule
    rest = [v for w, v in each.items() if w != "sw05_196a"]
    out.append(f"after review: without sw05_196a: cases {sum(v[0] for v in rest)}, seen {sum(v[1] for v in rest)}, expected {sum(v[2] for v in rest):.1f}")
    allc = [m for w, rows in per.items() for m in cases(rows, [x["mark"] for x in rows])]
    out.append(f"after review: surfacings shorter than expected {sum(m['left'] < m['exp'] for m in allc)}, longer {sum(m['left'] > m['exp'] for m in allc)}, "
               f"first surface minute {sum(m['since'] == 0 for m in allc)} of {len(allc)}; marked surface minutes {sum(m['mark'] for r in per.values() for m in r)}, "
               f"of them first minutes {sum(m['mark'] and m['since'] == 0 for r in per.values() for m in r)}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
