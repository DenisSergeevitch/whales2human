"""POST HOC, 26 December 2026, after the score and two independent reviews. Nothing here decides; the verdict is in score.txt.

1. Two gaps in the development data. The 2019 table (S160W) lacks feeding marks that the field team's own pages (S300F
   Appendix B) show (T-2964). And the drawing on a page often starts after its table and ends before it. Slow clicks are read
   from the drawing, so a dive outside it cannot be marked, and rest.py counted it as unmarked. How large both gaps are,
   what the development tries look like without them, and the test with a rival refitted without them.
2. How often development whales pass the whole of plan rule 8. power.py did not apply all of its conditions at once.
3. Raw buzzes of the test whales, 2019 sonar minutes, and case dives with minutes without sound.

Rules, rival and score are rest.py, unchanged. The last lines repeat the refits with the dive and case code of recount.py.
python3 -I after.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata p106.svg"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import recount  # noqa: E402
import rest  # noqa: E402
from dev import NEW, OLD, load, read  # noqa: E402
from rule import dives, moments  # noqa: E402
from score import BUZZ, build, test_tables  # noqa: E402
from tables import shift  # noqa: E402

GAPS = ("sw19_244a", "sw19_255b")      # the two tags named in T-2964
TRIES = ("surface minutes before it, log", "next dive minutes, log", "next dive depth / 100 m", "next dive log(1 + buzzes)")


def drawing(T, page):
    """First and last second of the drawn depth curve, and the buzz marks, on the clock of the table (as development.tag settles it)."""
    x = np.concatenate(page["trace"])
    x = x[np.argsort(x[:, 0], kind="stable")]
    day = (T["utc"] + T["t"][0]) % 86400 - T["t"][0]
    d = min(shift(T, x[:, 0], x[:, 1], day + k * 86400, 90) for k in (-1, 0, 1))[1]
    return x[0, 0] - d, x[-1, 0] - d, page["marks"]["buzz"][:, 0] - d


def clock_error(T, a0, page):
    """Seconds between the settled clock and the hours printed on the page, both UTC."""
    first = min(q[:, 0].min() for q in page["trace"])
    return (first - (T["utc"] + a0) + 43200) % 86400 - 43200


def per_row(T, s):
    """How many of the seconds s fall in the minute of each row."""
    i = np.searchsorted(T["t"], s, side="right") - 1
    ok = (i >= 0) & (s - T["t"][i] < 60)
    return np.bincount(i[ok], minlength=len(T["t"]))


def cases(tables, drawn=None):
    """R and Y of score.build(). With drawn: only case dives with a climbing minute that lies whole inside the drawing."""
    R, Y, _ = build(tables)
    if drawn:
        for w in R:
            M = moments(tables[w])
            ok = np.isin(R[w][:, 0], M[drawn[w][M[:, 1].astype(int)], 0])
            R[w], Y[w] = R[w][ok], Y[w][ok]
    return {w: x for w, x in R.items() if len(x)}, Y


def rolls(R, beta, whales=None):
    """Whale -> marked minus unmarked residual for every turn of its flags; turn 0 is the real order."""
    out = {}
    for w in (whales or R):
        r, s = rest.residual(R[w], beta), R[w][:, 3] == 1
        if s.any() and (~s).any():
            out[w] = np.array([r[np.roll(s, k)].mean() - r[~np.roll(s, k)].mean() for k in range(len(s))])
    return out


def roll_p(each, rng, draws):
    """One-sided chance of a mean as high as the real one, turns drawn at random (as plan rule 7 ii)."""
    total = sum(v[rng.integers(len(v), size=draws)] for v in each)
    return (1 + (total >= sum(v[0] for v in each) - 1e-9).sum()) / (1 + draws)


def roll_exact(each):
    """The same over every combination of turns."""
    total = np.zeros(1)
    for v in each:
        total = (total[:, None] + v).ravel()
    return (total >= sum(v[0] for v in each) - 1e-9).mean(), len(total)


def row(name, d, p):
    print(f"  {name:<46}{len(d):>3}{np.mean(d):>+8.3f}{sum(x > 0 for x in d):>4} to {sum(x < 0 for x in d):<3}{rest.signflip(d, 1):>7.3f}{p:>8.3f}")


def passes(D, flags, k, draws=4000):
    """Share of draws of k development whales that meet every condition of plan rule 8."""
    rng, ws = np.random.default_rng(1), list(D)
    hit = dict.fromkeys(("signs", "roll", "both", "all of rule 8"), 0)
    for _ in range(draws):
        pick = rng.choice(ws, k, replace=False)
        d = np.array([D[w][0] for w in pick])
        s, r = rest.signflip(d, 1) < .05, roll_p([D[w] for w in pick], rng, 4000) < .05
        rest_ok = d.mean() > 0 and min(np.delete(d, j).mean() for j in range(k)) > 0 and sum(flags[w] for w in pick) >= 10
        for n, v in zip(hit, (s, r, s and r, s and r and rest_ok)):
            hit[n] += v
    return ", ".join(f"{n} {v / draws:.1%}" for n, v in hit.items())


if __name__ == "__main__":
    pages, a, b, svg = sys.argv[1:5]
    dev, rng = load(pages, a, b), np.random.default_rng(1)

    print("1. TWO GAPS IN THE DEVELOPMENT DATA: TABLE (S148M, S160W) AGAINST PAGE (S300F)")
    print("minutes with sound: all, inside the drawing; with a buzz in both, table only (of these inside the drawing), page only;")
    print("deep dives with no buzz in the table and buzzes on the page; scored dives, of these without a drawn climbing minute")
    fixed, drawn, total, partly, clocks = dict(dev), {}, np.zeros(9, int), 0, []
    R0, Y0, _ = build(dev)
    x0 = rest.outcome(R0, Y0, BUZZ)
    for w, n in (OLD | NEW).items():
        if w not in dev:
            continue
        T = dev[w]
        page = read(f"{pages}/{n}.svg")
        a0, b0, s = drawing(T, page)
        drawn[w] = (T["t"] >= a0) & (T["t"] + 60 <= b0)
        touched = (T["t"] + 60 > a0) & (T["t"] < b0)
        h, tab, pag = T["heard"], T["buzz"] > 0, per_row(T, s) > 0
        lost = [e for e in dives(T["t"], T["z"]) if T["z"][slice(*e)].max() >= rest.DEEP_DIVE
                and not T["buzz"][slice(*e)].any() and (h & pag)[slice(*e)].any()]
        M = moments(T)
        out = ~np.isin(x0[w][:, 0], M[drawn[w][M[:, 1].astype(int)], 0])
        v = [h.sum(), (h & drawn[w]).sum(), (h & tab & pag).sum(), (h & tab & ~pag).sum(), (h & tab & ~pag & touched).sum(), (h & ~tab & pag).sum(), len(lost), len(out), out.sum()]
        total += v
        partly += (~np.isin(x0[w][:, 0], M[touched[M[:, 1].astype(int)], 0])).sum()
        if v[5]:
            own = clock_error(T, a0, page)
            clocks.append(f"{w} {own:+.0f} s, {(h & ~tab & (per_row(T, s + own) > 0)).sum()}")
        print(f"  {w} {v[0]:>5} {v[1]:>5}  {v[2]:>4} {v[3]:>4} ({v[4]}) {v[5]:>4}  {v[6]:>2}  {v[7]:>3} {v[8]:>3}" + (", marked among these " + str(int(x0[w][out, 3].sum())) if x0[w][out, 3].any() else "")
              + ("   filled below" if w in GAPS else ""))
        if w in GAPS:
            fixed[w] = dict(T, buzz=np.where(h & ~tab & pag, 1., T["buzz"]))
    print(f"  all       {total[0]:>6} {total[1]:>5}  {total[2]:>4} {total[3]:>4} ({total[4]}) {total[5]:>4}  {total[6]:>2}  {total[7]:>3} {total[8]:>3}")
    print(f"  scored dives without a climbing minute that touches the drawing at all: {partly}")
    print("  clock settled from the depths minus the clock printed on the page, and page-only minutes by the printed clock: " + "; ".join(clocks))
    print("'Filled' sets the page-only minutes of the two tags to one buzz mark, as the table does. No mark is removed.")
    print("'Drawn dives' leaves out the scored dives of the last column. 'Drawn rows' counts sound only inside the drawing, as the plan does for the test whales.")

    inside = lambda tables: {w: dict(T, heard=T["heard"] & drawn[w]) for w, T in tables.items()}
    versions = {"as scored": (dev, None), "two tags filled from the pages": (fixed, None),
                "without the two tags": ({w: T for w, T in dev.items() if w not in GAPS}, None), "2016 and 2017 only": ({w: T for w, T in dev.items() if w in OLD}, None),
                "drawn dives": (dev, drawn), "filled and drawn dives": (fixed, drawn), "filled and drawn rows": (inside(fixed), None),
                "2016 and 2017 only, drawn dives": ({w: T for w, T in dev.items() if w in OLD}, drawn)}
    print("\n2. DEVELOPMENT TRIES AGAIN, dives as cases (the fifth try, surface slow clicks, uses no buzzes)")
    print(f"  {'':<46}{'whl':>3}{'mean':>8}{'whales':>10}{'signs':>8}{'roll':>8}   (200,000 random turns)")
    beta, rows_ = {}, {}
    for name, (tables, d) in versions.items():
        R, Y = cases(tables, d)
        print(name)
        for j, t in enumerate(TRIES):
            x = R if j == 0 else rest.outcome(R, Y, j - 1)
            f = rest.fit(x)
            D = rolls(x, f)
            row(t, [v[0] for v in D.values()], roll_p(list(D.values()), rng, 200000))
        beta[name], rows_[name] = f, (D, {w: int(x[w][:, 3].sum()) for w in D})
        print("    " + "".join(f"{w} {D[w][0]:+.3f}, " for w in GAPS if w in D) + "rival " + " ".join(f"{v:+.3f}" for v in f)
              + f"; {sum(map(len, x.values()))} dives, {sum(int(v[:, 3].sum()) for v in x.values())} marked")

    print("\n3. THE SIX TEST WHALES, untouched, with the rival of each version (not the planned score)")
    test = test_tables(svg, a)
    Rt, Yt, _ = build(test)
    xt = rest.outcome(Rt, Yt, BUZZ)
    print(f"  {'':<46}{'whl':>3}{'mean':>8}{'whales':>10}{'signs':>8}{'roll':>8}   (every combination of turns)")
    for name, f in list(beta.items()) + [("no rival", np.zeros(len(rest.RIVAL)))]:
        D = rolls(xt, f)
        p, n = roll_exact(list(D.values()))
        row(name, [v[0] for v in D.values()], p)
        print("    " + ", ".join(f"{w} {v[0]:+.3f}" for w, v in D.items()))
    print(f"  {n:,} combinations of turns")
    print("  mean buzzes in the next deep dive after marked and unmarked dives: " + ", ".join(
        f"{w} {np.expm1(x[x[:, 3] == 1, 2]).mean():.1f} v {np.expm1(x[x[:, 3] == 0, 2]).mean():.1f}" for w, x in xt.items() if w in D))

    print("\n4. HOW OFTEN DEVELOPMENT WHALES PASS (4,000 draws, 4,000 turns each)")
    for name in ("as scored", "two tags filled from the pages", "drawn dives", "filled and drawn dives", "filled and drawn rows"):
        for k in (6, 5):
            print(f"  {name}, {k} whales: {passes(*rows_[name], k)}")
    print(f"  smallest sign chance with five whales and one of them below zero: {rest.signflip([1, 1, 1, 1, -.01], 1):.4f}")

    print("\n5. SONAR OF 2019. tables.py marks no sound session in 2019. Here a minute with SEL_max_incr > 0 counts as one,")
    print("anywhere from the start of the case dive to the end of the next deep dive, as in the planned check")
    m, sonar = recount.mtab(b), {}
    for w, T in dev.items():
        sonar[w] = dict(T, session=m[m["ind"] == w]["SEL_max_incr"].to_numpy(float) > 0) if w in NEW else T
    out = {}
    for name, tables in (("as scored", dev), ("with the sonar of 2019", sonar)):
        R, Y, _ = build(tables)
        out[name] = {w: x[Y[w][~np.isnan(Y[w][:, BUZZ]), 4] == 0] for w, x in rest.outcome(R, Y, BUZZ).items()}
    new = [(out["as scored"][w], out["with the sonar of 2019"][w]) for w in NEW if w in out["as scored"]]
    n = [f"{sum(len(x[k]) for x in new)} case dives of 2019, {sum(int(x[k][:, 3].sum()) for x in new)} marked" for k in (0, 1)]
    print(f"  used by that check: {n[0]}; outside sonar: {n[1]}")
    quiet = {w: x[Yt[w][~np.isnan(Yt[w][:, BUZZ]), 4] == 0] for w, x in xt.items()}
    for name, R in out.items():
        D = rolls(quiet, rest.fit({w: x for w, x in R.items() if len(x)}))
        row(f"test outside sessions, {name}", [v[0] for v in D.values()], roll_exact(list(D.values()))[0])

    print("\n6. CASE DIVES WITH A MINUTE WITHOUT SOUND (counted as no buzz in the rival)")
    keep = {}
    for w, x in xt.items():
        D = dives(test[w]["t"], test[w]["z"])
        full = np.array([test[w]["heard"][slice(*D[int(k)])].all() for k in x[:, 0]])
        keep[w] = x[full]
        if (~full).any():
            print(f"  {w}: {(~full).sum()} of {len(x)} scored dives, marked among them {x[~full, 3].sum():.0f}")
    D = rolls(keep, beta["as scored"])
    row("without them, rival as scored", [v[0] for v in D.values()], roll_exact(list(D.values()))[0])
    print("    " + ", ".join(f"{w} {v[0]:+.3f}" for w, v in D.items()))

    print("\n7. THE REFITS AGAIN WITH THE DIVES, CASES AND FEATURES OF recount.py")
    second = lambda T: [c for c in recount.cases(dict(t=T["t"], z=T["z"], b=T["buzz"]), T["slow"], T["heard"]) if not np.isnan(c[1])]
    tc = {w: second(T) for w, T in test.items()}
    for name, (tables, d) in versions.items():
        C = {w: second(T) for w, T in tables.items()}
        if d:      # the same case dives once more, flagged by a made-up mark in every drawn minute
            C = {w: [c for c, k in zip(C[w], second(dict(T, slow=T["t"][d[w]] + 30))) if k[0]] for w, T in tables.items()}
        C = {w: c for w, c in C.items() if c}
        ws = sorted(C)
        X = np.array([c[2] + [float(v == w) for v in ws] for w in ws for c in C[w]])
        f = np.linalg.lstsq(X, np.array([c[1] for w in ws for c in C[w]]), rcond=None)[0][:5]
        out = []
        for cs in (C, tc):
            d = []
            for c in cs.values():
                r, s = np.array([y - np.dot(q, f) for _, y, q in c]), np.array([bool(k) for k, _, _ in c])
                d += [r[s].mean() - r[~s].mean()] if s.any() and (~s).any() else []
            out.append(f"{len(d)} whales {np.mean(d):+.3f}, {sum(x > 0 for x in d)} up, signs {rest.signflip(d, 1):.3f}")
        print(f"  {name:<34} development {out[0]}; test {out[1]}")
