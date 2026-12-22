"""One voice or two behind T-297's opposite-credit links? Read pair-voice-plan.md.

Uses T-297's link set unchanged (link() and direct() from pair_range.py) and
the within-click pulse intervals (IPI) of Assayag et al.'s retagged table to
ask whether codas credited to the wearer of tag a and codas credited to the
wearer of tag b sound like two whales or one. Standard library only.

    python3 -I experiments/pair_voice.py "$D"            # summary and verdicts
    python3 -I experiments/pair_voice.py "$D" --details  # one line per link
    python3 -I experiments/pair_voice.py "$D" --checks   # post hoc sensitivity

Everything printed under --checks was chosen after the frozen verdicts were
seen. It is labelled post hoc and cannot change them.

Rule revision in review (#747): "one voice" now also needs a bout-level
equivalence check (cluster bootstrap 90% interval of delta inside
+-ONE_VOICE, i.e. TOST at 5% per side). Without it, a pair that meets the
old one-voice condition reads "inconclusive, no detectable contrast".
"""
import argparse
import csv
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as pr  # noqa: E402  (T-297 links, hashes and S01 reader)

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SENTINEL = 65535.0
JOIN_TOL = 1e-4      # every interval within 0.1 ms for an S01-S19A join
MIN_CLICK_IPI = 3    # valid click IPIs per view
MIN_SIG = 10         # codas per same-day signature
MIN_LOCAL = 5        # codas per time-local signature
LOCAL_S = 900.0      # +-15 min
MIN_CONTRAST = 0.10  # ms
ONE_VOICE = 0.05     # ms
N_PERM = 20000
EQ_BOOT = 10000      # bout resamples for the one-voice equivalence check
OTHER_DAY = {"FORK": ["078a", "085a"], "TBB": ["097a", "091a", "119b"]}
WEARER = {"090a": "PINCHY", "090b": "FORK", "091a": "TBB", "091b": "SAM",
          "119a": "SALLY", "119b": "TBB", "078a": "FORK", "078c": "TWEAK",
          "133a": "JOCASTA", "133b": "JONAH"}
PRIMARY = ("090a", "090b")
CHECK = ("091a", "091b")


def load_s19a(root):
    idx = defaultdict(list)
    with pr.checked(root, S19A).open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n - 1, 40) + 1)]
            ipis = []
            for k in range(1, min(n, 40) + 1):
                try:
                    x = float(r[f"IPI{k}"])
                except ValueError:
                    continue
                if x == x and 0 < x < float("inf") and x != SENTINEL:
                    ipis.append(x)
            idx[(r["REC"], round(float(r["TsTo"]), 3), n)].append(
                dict(line=i, gaps=gaps, ipis=ipis))
    return idx


def join(rows, idx):
    """S01 row number -> coda IPI (or None), with counts of each outcome."""
    out, why = {}, Counter()
    for r in rows:
        cands = [c for c in idx.get((r["rec"], round(r["t"], 3), r["n"]), [])
                 if len(c["gaps"]) >= len(r["gaps"])
                 and all(abs(p - q) <= JOIN_TOL for p, q in zip(r["gaps"], c["gaps"]))]
        if len(cands) != 1:
            out[r["row"]] = None
            why["no unique S19A match" if not cands else "several S19A matches"] += 1
            continue
        ipis = cands[0]["ipis"]
        if len(ipis) < MIN_CLICK_IPI:
            out[r["row"]] = None
            why["fewer than 3 valid click IPIs"] += 1
            continue
        out[r["row"]] = st.median(ipis)
        why["coda IPI"] += 1
    return out, why


def any_candidate(by_tag, a, b):
    """Rows of tags a and b in any candidate link (T-297 criteria, any offset)."""
    seen = set()
    for x, y in product(by_tag[a], by_tag[b]):
        if (x["n"] == y["n"] >= 3 and min(x["gaps"]) > 0 and min(y["gaps"]) > 0
                and max(abs(p - q) for p, q in zip(x["gaps"], y["gaps"])) < pr.TOL):
            seen.add(x["row"])
            seen.add(y["row"])
    return seen


def med(v):
    return st.median(v) if v else float("nan")


def nearer(L, own, other):
    return abs(L - own) < abs(L - other)


def perm(vals, labels, sign, seed=0):
    obs = med([v for v, s in zip(vals, labels) if s == 1]) - med([v for v, s in zip(vals, labels) if s == -1])
    rng, lab = random.Random(seed), list(labels)
    one = two = 0
    for _ in range(N_PERM):
        rng.shuffle(lab)
        d = med([v for v, s in zip(vals, lab) if s == 1]) - med([v for v, s in zip(vals, lab) if s == -1])
        one += d * sign >= obs * sign - 1e-12
        two += abs(d) >= abs(obs) - 1e-12
    return obs, (one + 1) / (N_PERM + 1), (two + 1) / (N_PERM + 1)


def bout_equiv(recs, bts, seed=0):
    """Revised rule: 90% bout-bootstrap interval of delta inside +-ONE_VOICE.
    Resamples whole bouts (T-297 bouts) with replacement; a resample with no
    link of one credit is invalid. Fewer than 95% valid resamples: not shown."""
    by = {r["l"]["ra"]: (r["L"], r["l"]["s"]) for r in recs}
    units = [u for u in ([by[l["ra"]] for l in b if l["ra"] in by] for b in bts) if u]
    rng, ds = random.Random(seed), []
    for _ in range(EQ_BOOT):
        pick = [x for _u in range(len(units)) for x in rng.choice(units)]
        a = [v for v, s in pick if s == 1]
        b = [v for v, s in pick if s == -1]
        if a and b:
            ds.append(med(a) - med(b))
    if len(ds) < 0.95 * EQ_BOOT:
        return None, None, len(units), len(ds), False
    ds.sort()
    lo, hi = ds[round(0.05 * (len(ds) - 1))], ds[round(0.95 * (len(ds) - 1))]
    return lo, hi, len(units), len(ds), -ONE_VOICE <= lo and hi <= ONE_VOICE


def verdict(E, nsig, n_a, n_b, agree_a, agree_b, delta, p1, p2, equiv=None):
    if abs(E) < MIN_CONTRAST or min(nsig) < MIN_SIG or n_a < 5 or n_b < 5:
        return "inconclusive, no contrast"
    sgn = 1 if E > 0 else -1
    if agree_a >= 2 / 3 and agree_b >= 2 / 3 and delta * sgn >= 0.5 * abs(E) and p1 <= 0.01:
        return "two voices"
    if abs(delta) <= ONE_VOICE and p2 > 0.05:
        # p2 > 0.05 alone is a failure to reject, not equivalence (#747 review)
        return "one voice" if equiv else "inconclusive, no detectable contrast"
    return "mixed"


def band(x):
    return "high" if x >= 2 / 3 else "low" if x <= 1 / 3 else "middle"


def post_hoc(key, ls, recs, sig, other, bouts):
    """Sensitivity checks chosen after the frozen verdicts. Descriptive only."""
    ta_, tb_ = key
    sa, sb = sig[ta_][0], sig[tb_][0]
    print("  POST HOC (chosen after seeing the verdicts; cannot change them)")
    # 1. Drop a view more than 25% from the mean of the two wearer signatures
    #    (pulse-count errors such as half or double intervals), as in #348.
    centre = (sa + sb) / 2
    rob, rlab, byrow, dropped = [], [], {}, 0
    for r in recs:
        views = [x for x in (r["xa"], r["xb"]) if abs(x - centre) <= 0.25 * centre]
        dropped += 2 - len(views)
        if views:
            rob.append(sum(views) / len(views))
            rlab.append(r["l"]["s"])
            byrow[r["l"]["ra"]] = rob[-1]
    ra = [v for v, s in zip(rob, rlab) if s == 1]
    rb = [v for v, s in zip(rob, rlab) if s == -1]
    ka = sum(nearer(v, sa, sb) for v in ra)
    kb = sum(nearer(v, sb, sa) for v in rb)
    print(f"    views beyond +-25% dropped: {dropped}; delta {med(ra) - med(rb):+.4f} ms; "
          f"nearer credited: a {ka}/{len(ra)}, b {kb}/{len(rb)}")
    # 2. Clear calls only: distance to the two signatures differs by >= 0.02 ms.
    ca = [v for v in ra if abs(abs(v - sa) - abs(v - sb)) >= 0.02]
    cb = [v for v in rb if abs(abs(v - sa) - abs(v - sb)) >= 0.02]
    print(f"    clear by >= 0.02 ms (robust IPI): a-credited nearer {WEARER.get(ta_)} "
          f"{sum(nearer(v, sa, sb) for v in ca)}/{len(ca)}, b-credited nearer {WEARER.get(tb_)} "
          f"{sum(nearer(v, sb, sa) for v in cb)}/{len(cb)}")
    # 3. Other-day signature in place of a same-day one, where one exists.
    for t in key:
        name = WEARER.get(t)
        alts = [(tt, v) for (nm, tt), v in other.items() if nm == name and tt != t]
        for tt, (s_o, n_o) in alts:
            s2 = {ta_: sa, tb_: sb}
            s2[t] = s_o
            k1 = sum(nearer(v, s2[ta_], s2[tb_]) for v in ra)
            k2 = sum(nearer(v, s2[tb_], s2[ta_]) for v in rb)
            print(f"    {name} signature from {tt} ({s_o:.4f} ms) for {t}: nearer credited "
                  f"a {k1}/{len(ra)}, b {k2}/{len(rb)}")
    # 3b. T-297's refit: two-way path difference q on voice-verified links only
    #     (robust IPI nearer the credited wearer's same-day signature by >= 0.02 ms).
    ver = []
    for r in recs:
        v = byrow.get(r["l"]["ra"])
        if v is None:
            continue
        own, oth = (sa, sb) if r["l"]["s"] == 1 else (sb, sa)
        if abs(v - oth) - abs(v - own) >= 0.02:
            ver.append(r["l"])
    n1 = sum(l["s"] == 1 for l in ver)
    if n1 >= 2 and len(ver) - n1 >= 2:
        tbar = sum(l["ta"] for l in ver) / len(ver)
        for deg in (1, 2):
            A = [[1.0] + [((l["ta"] - tbar) / 3600) ** k for k in range(1, deg + 1)] + [l["s"] / pr.C]
                 for l in ver]
            beta, se = pr.solve(A, [l["d"] for l in ver])
            print(f"    q on voice-verified links {n1}/{len(ver) - n1}, clock degree {deg}: "
                  f"{beta[-1]:+.2f} m (se {se[-1]:.2f})")
    # 4. Bout medians by credit (robust IPI), and a within-bout permutation.
    strata = []
    for b in bouts:
        va = [byrow[l["ra"]] for l in b if l["s"] == 1 and l["ra"] in byrow]
        vb = [byrow[l["ra"]] for l in b if l["s"] == -1 and l["ra"] in byrow]
        print(f"    bout rows {b[0]['ra']}-{b[-1]['ra']}: credited a n {len(va)} median "
              f"{med(va):.4f}, credited b n {len(vb)} median {med(vb):.4f}")
        if va and vb:
            strata.append((va, vb))
    if strata:
        def stat(st_):
            return sum(sum(x) / len(x) - sum(y) / len(y) for x, y in st_) / len(st_)
        obs = stat(strata)
        rng, hit = random.Random(0), 0
        for _ in range(N_PERM):
            sh = []
            for x, y in strata:
                pool = x + y
                rng.shuffle(pool)
                sh.append((pool[:len(x)], pool[len(x):]))
            hit += abs(stat(sh)) >= abs(obs) - 1e-12
        print(f"    within-bout (bouts with both credits: {len(strata)}): mean a-minus-b "
              f"{obs:+.4f} ms, two-sided permutation p {(hit + 1) / (N_PERM + 1):.5f}")
    return dict(byrow=byrow, ver=ver)


# Review round (2026-12-21). Also post hoc. Values exactly at the midpoint of the
# two signatures count as disagreement, as in the frozen rule. The table IPIs
# lie on a 1/120 ms grid but are stored with six decimals, so an exact tie can
# differ by a fraction of a nanosecond in floating point; TIE absorbs that.
TIE = 1e-5  # ms, far below the 8.3 us sample step
W02 = "dive-events.csv"


def agree_tie(vals, own, other):
    """(strict agreements, ties) for values v against signatures own/other."""
    k = t = 0
    for v in vals:
        d = abs(v - other) - abs(v - own)
        k += d > TIE
        t += abs(d) <= TIE
    return k, t


def exact_p(vals, labels, sign):
    """Exact one-sided permutation p over all relabellings of small unit sets."""
    from itertools import combinations
    nb = labels.count(-1)
    obs = med([v for v, s in zip(vals, labels) if s == 1]) - med([v for v, s in zip(vals, labels) if s == -1])
    hit = tot = 0
    for c in combinations(range(len(vals)), nb):
        lab = [-1 if i in c else 1 for i in range(len(vals))]
        d = med([v for v, s in zip(vals, lab) if s == 1]) - med([v for v, s in zip(vals, lab) if s == -1])
        tot += 1
        hit += d * sign >= obs * sign - 1e-12
    return obs, hit, tot


def review(key, ls, recs, sig, sig_rows, ph, ipi):
    ta_, tb_ = key
    sa, sb = sig[ta_][0], sig[tb_][0]
    sgn = 1 if sa > sb else -1
    byrow, ver = ph["byrow"], ph["ver"]
    print("  POST HOC, review round (chosen after review; cannot change the verdicts)")
    # 1. One view type at a time. The near view is the credited wearer's own tag.
    for name, pick in (("link IPI (frozen)", lambda r: r["L"]),
                       ("near view only", lambda r: r["xa"] if r["l"]["s"] == 1 else r["xb"]),
                       ("far view only", lambda r: r["xb"] if r["l"]["s"] == 1 else r["xa"])):
        va = [pick(r) for r in recs if r["l"]["s"] == 1]
        vb = [pick(r) for r in recs if r["l"]["s"] == -1]
        (ka, tia), (kb, tib) = agree_tie(va, sa, sb), agree_tie(vb, sb, sa)
        print(f"    {name}: delta {med(va) - med(vb):+.4f} ms; nearer credited a {ka}/{len(va)} "
              f"(+{tia} exactly at the midpoint), b {kb}/{len(vb)} (+{tib})")
    na = sum(r["l"]["s"] == 1 for r in recs)
    nb = len(recs) - na
    # 2. Signature uncertainty: bootstrap the wearers' own codas; shift both by one sample.
    rng, both, aa = random.Random(0), 0, []
    sv = {t: [ipi[r["row"]] for r in sig_rows[t]] for t in key}
    for _ in range(10000):
        s1 = med([rng.choice(sv[ta_]) for _ in sv[ta_]])
        s2 = med([rng.choice(sv[tb_]) for _ in sv[tb_]])
        ka = agree_tie([r["L"] for r in recs if r["l"]["s"] == 1], s1, s2)[0]
        kb = agree_tie([r["L"] for r in recs if r["l"]["s"] == -1], s2, s1)[0]
        both += ka >= 2 * na / 3 and kb >= 2 * nb / 3
        aa.append(ka / na)
    aa.sort()
    print(f"    signature bootstrap (10000, seed 0): both agreements >= 2/3 in {both / 100:.1f}%; "
          f"a-agreement 5-95% {aa[500]:.3f}-{aa[9500]:.3f}")
    for step in (1 / 120, -1 / 120):
        ka = agree_tie([r["L"] for r in recs if r["l"]["s"] == 1], sa + step, sb + step)[0]
        kb = agree_tie([r["L"] for r in recs if r["l"]["s"] == -1], sb + step, sa + step)[0]
        print(f"    both signatures {1000 * step:+.1f} us (one sample): nearer credited a {ka}/{na}, b {kb}/{nb}")
    # 3. Bouts as units (robust link IPI). Exact one-sided p in the direction of E.
    bts = pr.bouts(ls)
    units, maj = [], []
    for b in bts:
        for s in (1, -1):
            v = [byrow[l["ra"]] for l in b if l["s"] == s and l["ra"] in byrow]
            if v:
                units.append((med(v), s))
        v = [byrow[l["ra"]] for l in b if l["ra"] in byrow]
        cs = [l["s"] for l in b if l["ra"] in byrow]
        if v:
            maj.append((med(v), 1 if cs.count(1) >= cs.count(-1) else -1))
    for name, u in (("bout x credit units", units), ("bouts as units, majority credit", maj)):
        lab = [s for _, s in u]
        if 0 < lab.count(-1) < len(u):
            obs, hit, tot = exact_p([v for v, _ in u], lab, sgn)
            print(f"    {name}: {len(u)} units ({lab.count(1)} a, {lab.count(-1)} b); difference of unit "
                  f"medians {obs:+.4f} ms; exact one-sided p {hit}/{tot} = {hit / tot:.4f}")
    ua = [v for v, s in units if s == 1]
    if len(ua) > 1:
        print(f"    a-credit unit medians {min(ua):.4f}-{max(ua):.4f} ms (sd {st.stdev(ua):.4f}); b-credit unit "
              f"medians {', '.join(f'{v:.4f}' for v, s in units if s == -1)}")
    t0 = ls[0]["ta"]
    hours = sorted({round((l["ta"] - t0) / 3600, 2) for l in ls if l["s"] == -1})
    print(f"    b-credited links at {', '.join(f'{h:.2f}' for h in hours)} h after the first link; "
          f"links span {(ls[-1]['ta'] - t0) / 3600:.2f} h")
    # 4. q: scatter of bout residuals around the clock line, and leave one bout out.
    for name, sub in (("all directed links", ls), ("voice-verified links", ver)):
        if sum(l["s"] == -1 for l in sub) < 2:
            continue
        def fit(s_):
            tbar = sum(l["ta"] for l in s_) / len(s_)
            A = [[1.0, (l["ta"] - tbar) / 3600, l["s"] / pr.C] for l in s_]
            beta, se = pr.solve(A, [l["d"] for l in s_])
            res = [l["d"] - sum(b * x for b, x in zip(beta, row)) for l, row in zip(s_, A)]
            return beta[-1], se[-1], res
        q, se, res = fit(sub)
        bid = {l["ra"]: k for k, b in enumerate(pr.bouts(sub)) for l in b}
        grp = defaultdict(list)
        for l, e in zip(sub, res):
            grp[(bid[l["ra"]], l["s"])].append(e)
        ma = [st.mean(v) for (k, s), v in grp.items() if s == 1]
        mb = [st.mean(v) for (k, s), v in grp.items() if s == -1]
        if len(ma) > 1:
            print(f"    q on {name} ({sum(l['s'] == 1 for l in sub)}/{sum(l['s'] == -1 for l in sub)}): "
                  f"{q:+.2f} m (se {se:.2f}); a-credit bout-mean residual sd {1000 * st.stdev(ma):.2f} ms "
                  f"= {st.stdev(ma) * pr.C / 2:.2f} m in q units")
        for k, b in enumerate(pr.bouts(sub)):
            if any(l["s"] == -1 for l in b) and len(mb) > 1:
                rest = [l for l in sub if bid[l["ra"]] != k]
                if sum(l["s"] == -1 for l in rest) >= 1:
                    q2, se2, _ = fit(rest)
                    print(f"      without bout rows {b[0]['ra']}-{b[-1]['ra']} "
                          f"({sum(l['s'] == 1 for l in rest)}/{sum(l['s'] == -1 for l in rest)}): "
                          f"q {q2:+.2f} m (se {se2:.2f})")
    # 5. Links credited to a but nearer b: where does the near view sit in a's own spread?
    own = sorted(sv[ta_])
    miss = sorted((r for r in recs if r["l"]["s"] == 1 and agree_tie([r["L"]], sa, sb)[0] == 0),
                  key=lambda r: r["xa"])
    print(f"    {WEARER.get(ta_)} own signature codas: {len(own)}, lowest {', '.join(f'{x:.4f}' for x in own[:6])}, "
          f"highest {own[-1]:.4f}")
    print(f"    a-credited links not nearer {WEARER.get(ta_)}: {len(miss)}; near view (on {ta_}), "
          f"own codas below it, row: " + "; ".join(
              f"{r['xa']:.4f} {sum(x < r['xa'] - TIE for x in own)} {r['l']['ra']}" for r in miss))
    # 6. W02 events among them (experiments/dive-events.csv, header = row 1).
    path = Path(__file__).resolve().parent / W02
    if path.exists() and miss:
        with path.open(newline="") as f:
            ev = list(csv.DictReader(f))
        hit = {str(r["l"]["ra"]) for r in miss} & {e["dialogue_row"] for e in ev}
        if hit:
            def w(drop):
                keep = [e for e in ev if e["dialogue_row"] not in drop]
                return (f"sound {sum(e['fast'] == e['away'] for e in keep)}/{len(keep)}, movement "
                        f"{sum(e['descending'] == e['away'] for e in keep)}/{len(keep)}")
            print(f"    W02 events among them: rows {', '.join(sorted(hit))}; W02 all {w(set())}; "
                  f"without these rows {w(hit)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--checks", action="store_true")
    a = ap.parse_args()
    rows = pr.read(a.root)
    rowmap = {r["row"]: r for r in rows}
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ipi, why = join(rows, load_s19a(a.root))
    print(f"S01 rows {len(rows)}; S19A join and coda IPI: {dict(sorted(why.items()))}")
    pairs, _, marks = pr.link(rows)
    pr.PAIRS.update(pairs)
    links, _ = pr.direct(pairs, marks)
    print(f"directed links {sum(map(len, links.values()))} "
          f"({', '.join(f'{k[0]}-{k[1]} {len(v)}' for k, v in sorted(links.items()))})")

    print("\n## Other-day signatures (all own-tag role-1 codas, label-independent of the day tested)")
    other = {}
    for name, tags in OTHER_DAY.items():
        for t in tags:
            v = [ipi[r["row"]] for r in by_tag[t] if r["wearer"] and ipi[r["row"]] is not None]
            other[(name, t)] = (med(v), len(v))
            print(f"  {name} on {t}: {med(v):.4f} ms from {len(v)} codas")

    results = {}
    for key in sorted(links):
        ta_, tb_ = key
        ls = links[key]
        if not ls:
            continue
        excl = any_candidate(by_tag, ta_, tb_)
        sig, local_rows = {}, {}
        for t in key:
            own = [r for r in by_tag[t] if r["wearer"] and r["row"] not in excl and ipi[r["row"]] is not None]
            sig[t] = (med([ipi[r["row"]] for r in own]), len(own))
            local_rows[t] = own
        E = sig[ta_][0] - sig[tb_][0]
        print(f"\n## {ta_}-{tb_} ({WEARER.get(ta_)} on {ta_}, {WEARER.get(tb_)} on {tb_})")
        print(f"  same-day signatures: {ta_} {sig[ta_][0]:.4f} ms (n {sig[ta_][1]}), "
              f"{tb_} {sig[tb_][0]:.4f} ms (n {sig[tb_][1]}); contrast E = {E:+.4f} ms")
        val, lab, va, vb, recs = [], [], [], [], []
        miss = Counter()
        for l in ls:
            xa, xb = ipi[l["ra"]], ipi[l["rb"]]
            if xa is None or xb is None:
                miss["a view" if xa is None and xb is not None else
                     "b view" if xb is None and xa is not None else "both views"] += 1
                continue
            L = (xa + xb) / 2
            val.append(L)
            lab.append(l["s"])
            va.append(xa)
            vb.append(xb)
            # time-local signatures on each wearer's own clock
            loc = {}
            for t, tt in ((ta_, l["ta"]), (tb_, l["tb"])):
                near = [ipi[r["row"]] for r in local_rows[t] if abs(r["t"] - tt) <= LOCAL_S]
                loc[t] = med(near) if len(near) >= MIN_LOCAL else None
            recs.append(dict(l=l, L=L, xa=xa, xb=xb, loc=loc))
        n_a, n_b = lab.count(1), lab.count(-1)
        print(f"  directed links {len(ls)} (a-credited {sum(l['s'] == 1 for l in ls)}, "
              f"b-credited {sum(l['s'] == -1 for l in ls)}); valid on both views {len(val)} "
              f"(a {n_a}, b {n_b}); abstain {dict(miss)}")
        if n_a == 0 or n_b == 0:
            print("  one direction only: no comparison")
            continue
        sgn = 1 if E > 0 else -1
        delta, p1, p2 = perm(val, lab, sgn)
        own_sig = {1: (sig[ta_][0], sig[tb_][0]), -1: (sig[tb_][0], sig[ta_][0])}
        agree = {s: sum(nearer(r["L"], *own_sig[s]) for r in recs if r["l"]["s"] == s) for s in (1, -1)}
        agree_a, agree_b = agree[1] / n_a, agree[-1] / n_b
        ma = med([v for v, s in zip(val, lab) if s == 1])
        mb = med([v for v, s in zip(val, lab) if s == -1])
        print(f"  median link IPI: credited {ta_} {ma:.4f} ms, credited {tb_} {mb:.4f} ms; "
              f"delta = {delta:+.4f} ms (expected under two voices {E:+.4f})")
        print(f"  nearer the credited wearer's signature: a-credited {agree[1]}/{n_a}, "
              f"b-credited {agree[-1]}/{n_b}")
        print(f"  permutation (20000, seed 0): one-sided p {p1:.4f} in the direction of E, "
              f"two-sided p {p2:.4f}")
        for t, vv in ((ta_, va), (tb_, vb)):
            d1 = med([v for v, s in zip(vv, lab) if s == 1]) - med([v for v, s in zip(vv, lab) if s == -1])
            print(f"  single view on {t}: delta {d1:+.4f} ms")
        equiv = None
        if abs(delta) <= ONE_VOICE and p2 > 0.05:
            lo, hi, nbt, nok, equiv = bout_equiv(recs, pr.bouts(ls))
            print(f"  equivalence (revised rule; bout bootstrap {EQ_BOOT}, seed 0; {nbt} bouts, "
                  f"{nok} valid): 90% interval of delta "
                  + (f"{lo:+.4f} to {hi:+.4f} ms" if lo is not None else "not estimable")
                  + f"; inside +-{ONE_VOICE} ms: {'yes' if equiv else 'no'}")
        v = verdict(E, (sig[ta_][1], sig[tb_][1]), n_a, n_b, agree_a, agree_b, delta, p1, p2, equiv)
        # time-local guard
        lk = {1: [0, 0], -1: [0, 0]}
        for r in recs:
            s = r["l"]["s"]
            own_t, oth_t = (ta_, tb_) if s == 1 else (tb_, ta_)
            if r["loc"][own_t] is None or r["loc"][oth_t] is None:
                continue
            lk[s][1] += 1
            lk[s][0] += nearer(r["L"], r["loc"][own_t], r["loc"][oth_t])
        flips = []
        for s, prim in ((1, agree_a), (-1, agree_b)):
            k, n = lk[s]
            if n:
                loc_share = k / n
                if {band(prim), band(loc_share)} == {"high", "low"}:
                    flips.append(s)
        print(f"  time-local signatures (+-15 min, >= 5 codas): a-credited {lk[1][0]}/{lk[1][1]}, "
              f"b-credited {lk[-1][0]}/{lk[-1][1]} nearer the credited wearer"
              + ("; GUARD: share crossed the 1/3-2/3 band" if flips else ""))
        if flips:
            v = "inconclusive (time-local guard)"
        # nearest other-day signature for each credit group (descriptive)
        for s, m in ((1, ma), (-1, mb)):
            best = min(other.items(), key=lambda kv: abs(kv[1][0] - m))
            print(f"  credited {ta_ if s == 1 else tb_}: nearest other-day signature "
                  f"{best[0][0]} on {best[0][1]} ({abs(best[1][0] - m):.4f} ms away)")
        # third voices, descriptive (T-297 links with role 1 on neither tag)
        mode, kept, _ = pairs[key]
        mult = Counter(r["row"] for xy in kept for r in xy)
        third = [(ipi[x["row"]] + ipi[y["row"]]) / 2 for x, y in kept
                 if not x["wearer"] and not y["wearer"] and mult[x["row"]] == 1 and mult[y["row"]] == 1
                 and ipi[x["row"]] is not None and ipi[y["row"]] is not None]
        if third:
            qs = st.quantiles(third, n=4) if len(third) >= 4 else [min(third), med(third), max(third)]
            print(f"  third-voice links valid {len(third)}: median {med(third):.4f} ms, "
                  f"quartiles {qs[0]:.4f}-{qs[-1]:.4f}, range {min(third):.4f}-{max(third):.4f}")
        print(f"  verdict by the frozen rule: {v}")
        if v == "inconclusive, no detectable contrast":
            print("  (rule revised in review, #747: the frozen rule read one voice here)")
        results[key] = dict(v=v, E=E)
        if a.checks:
            # were the second view's click times copied from the first? (post hoc)
            dg = sorted(1e6 * max(abs(p - q) for p, q in zip(rowmap[l["ra"]]["gaps"], rowmap[l["rb"]]["gaps"]))
                        for l in ls)
            print(f"  POST HOC: largest gap difference between the two views of a link: median "
                  f"{st.median(dg):.1f} us, identical (< 1 us) {sum(x < 1 for x in dg)}/{len(dg)}")
            ph = post_hoc(key, ls, recs, sig, other, pr.bouts(ls))
            review(key, ls, recs, sig, local_rows, ph, ipi)
        if a.details:
            print("  rows a/b, credit, IPI on a, IPI on b, link IPI, nearer credited (same-day), "
                  "local a, local b")
            for r in recs:
                l = r["l"]
                own = own_sig[l["s"]]
                la, lb = r["loc"][ta_], r["loc"][tb_]
                print(f"    {l['ra']}/{l['rb']} {ta_ if l['s'] == 1 else tb_} {r['xa']:.4f} {r['xb']:.4f} "
                      f"{r['L']:.4f} {'yes' if nearer(r['L'], *own) else 'no'} "
                      f"{'-' if la is None else f'{la:.4f}'} {'-' if lb is None else f'{lb:.4f}'}")

    print("\n## Verdicts")
    for key, r in results.items():
        print(f"  {key[0]}-{key[1]}: {r['v']}")
    chk = results.get(CHECK)
    prim = results.get(PRIMARY)
    if prim:
        final = prim["v"]
        if chk and chk["v"] == "one voice" and abs(chk["E"]) >= MIN_CONTRAST:
            final = "inconclusive (method check failed on 091a-091b)"
        print(f"  primary 090a-090b after the method check: {final}")


if __name__ == "__main__":
    sys.exit(main())
