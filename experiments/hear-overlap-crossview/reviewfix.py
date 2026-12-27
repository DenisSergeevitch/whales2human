"""POST HOC AFTER REVIEW: checks asked for by the self-review.

Usage: python3 -I experiments/hear-overlap-crossview/reviewfix.py S19A.csv --out DIR
Writes DIR/reviewfix.txt.
R1 local chance of a 'split': for every present row (planned outcome not absent),
   move its best lag by +-10, 15, 20, 25, 30 ms (own clicks then miss) and count
   whether any of its clicks finds a click of another reference row within 3 ms.
   The mean over the ten shifts estimates how many rows would show a foreign click
   by chance at the local click density. Compared with the planned one-click splits.
R2 one direction only: M1 totals using each pair once (first tag as view).
R3 offsets: share of present rows whose best lag is within 0.1 s of zero, and the
   number and range of strict copies more than 1 s from the mode.
R5 discordant share among present rows with one-click splits left out.
R4 distinct moments among confirmed held overlapping clusters: clusters of the
   two tags of a date are one moment if their date-clock spans intersect.
Note, 26 December 2026, after the second review: R1 ignores the coda's own click, which
wins if it is nearer, and R5 removes rows that disagree in any case. The reading "about
two to one, the rest is chance" was withdrawn. See rejudge.py J1, J3 and J4.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R

SHIFTS = [-0.030, -0.025, -0.020, -0.015, -0.010, 0.010, 0.015, 0.020, 0.025, 0.030]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d, rows, excl = R.load(a.csv)
    L = []
    P = lambda *x: L.append(" ".join(str(v) for v in x))
    pairs = [(p, "dev") for p in R.DEV] + [(p, "held") for p in R.HELD]
    r1 = {}
    r2 = {}
    r5 = {}
    P("R3 offsets: pair | present rows, |lag|<=0.1 s | strict copies >1 s from mode, their range (s)")
    offs = {}
    for (ta, tb), role in pairs:
        o, nm, nn = R.offset(rows, ta, tb)
        offs[(ta, tb)] = o
        # strict copies far from mode
        A = [k for k, r in rows.items() if r["tag"] == ta]
        B = [k for k, r in rows.items() if r["tag"] == tb]
        dl = []
        for ka in A:
            ga = np.diff(rows[ka]["clicks"])
            for kb in B:
                if rows[kb]["n"] == rows[ka]["n"] and np.abs(np.diff(rows[kb]["clicks"]) - ga).max() <= 0.002:
                    dl.append(rows[kb]["clicks"][0] - rows[ka]["clicks"][0])
        dl = np.array(dl)
        far = dl[np.abs(dl - o) > 1.0]
        pres = close = 0
        for v, ref, oo in ((ta, tb, o), (tb, ta, -o)):
            out = R.outcomes(rows, v, ref, oo)
            st = R.status(rows, v)
            bt, bown = R.tag_clicks(rows, ref)
            bt = bt - oo
            for k in out:
                if out[k] == "absent":
                    continue
                c = rows[k]["clicks"]
                dlt, _ = R.best_lag(c, bt)
                pres += 1
                close += abs(dlt) <= 0.1
                idx = [R.nearest(x + dlt, bt) for x in c]
                own = [int(bown[i]) for i in idx if i is not None]
                maj = max(set(own), key=own.count)
                hits = []
                for s in SHIFTS:
                    f = False
                    for x in c:
                        j = R.nearest(x + dlt + s, bt)
                        if j is not None and bown[j] != maj:
                            f = True
                            break
                    hits.append(f)
                nonstrict = out[k] == "split" and sum(own.count(q) >= 2 for q in set(own)) < 2
                e = r1.setdefault((role, st[k]), np.zeros(3))
                e += [1, np.mean(hits), nonstrict]
                if not nonstrict:
                    c5 = r5.setdefault((role, st[k]), np.zeros(2, int))
                    c5 += [1, out[k] != "same"]
                if v == ta:
                    c2 = r2.setdefault((role, st[k]), np.zeros(2, int))
                    c2 += [1, out[k] != "same"]
        P(role, ta, tb, "|", pres, close, "|", len(far), f"{far.min():.1f} to {far.max():.1f}" if len(far) else "-")
    P("\nR1 local chance: role status present_rows | expected rows with a foreign click by chance | planned non-strict splits")
    for (role, s), e in sorted(r1.items()):
        P(role, s, int(e[0]), "|", f"{e[1]:.1f}", "|", int(e[2]))
    P("\nR2 one direction (first tag of each pair as view): role status present not_same share")
    for (role, s), c in sorted(r2.items()):
        P(role, s, c[0], c[1], f"{c[1]/c[0]:.3f}")
    P("\nR5 one-click (non-strict) splits left out as unresolved, both directions: role status rows not_same share")
    for (role, s), c in sorted(r5.items()):
        P(role, s, c[0], c[1], f"{c[1]/c[0]:.3f}")
    # R4
    clock = {"sw119a": 0.0, "sw119b": -offs[("sw119a", "sw119b")], "sw078c": 0.0,
             "sw078a": offs[("sw078a", "sw078c")], "sw078b": offs[("sw078b", "sw078c")],
             "sw091a": 0.0, "sw091b": -offs[("sw091a", "sw091b")], "sw133a": 0.0,
             "sw133b": -offs[("sw133a", "sw133b")]}
    refs = {}
    for (ta, tb), _ in pairs:
        refs.setdefault(ta, []).append(tb); refs.setdefault(tb, []).append(ta)
    out_all = {}
    for (ta, tb), _ in pairs:
        out_all[(ta, tb)] = R.outcomes(rows, ta, tb, offs[(ta, tb)])
        out_all[(tb, ta)] = R.outcomes(rows, tb, ta, -offs[(ta, tb)])
    spans = []
    for tag in clock:
        for cl in R.clusters(rows, tag):
            if R.ctype(rows, cl) != "overlapping":
                continue
            if all(any(out_all[(tag, r)][k] == "same" for r in refs[tag]) for k in cl["rows"]):
                spans.append((rows[cl["rows"][0]]["date"], cl["t"][0] + clock[tag], cl["t"][-1] + clock[tag], tag))
    spans.sort()
    moments = []
    for sp in spans:
        if moments and moments[-1][0] == sp[0] and sp[1] <= moments[-1][2] + 0.5:
            moments[-1][2] = max(moments[-1][2], sp[2]); moments[-1][3].append(sp[3])
        else:
            moments.append([sp[0], sp[1], sp[2], [sp[3]]])
    P(f"\nR4 confirmed held overlapping clusters {len(spans)} form {len(moments)} distinct moments")
    for m in moments:
        P("  ", m[0], f"{m[1]:.2f}", ",".join(m[3]))
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "reviewfix.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
