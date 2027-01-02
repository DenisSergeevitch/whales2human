"""POST HOC, added after the independent review (23 December 2026). Not part of the plan or the scorer.

Checks of the identity-coda-turn result that the independent review asked for. They change no rule
and no verdict. The moments, the model and the bootstrap are those of the frozen scorer
(identity_coda_turn.py, imported unchanged); this script only regroups and re-fits them.

  1. Caller credit by date: partner codas also logged on the other tag, and how many of those both
     tags credit to their own wearer; where on 19 March 2015 the shared codas lie; table pulse
     intervals (IPI) of the 29 April 2014 other-type codas.
  2. Listener coverage: moments whose coda start lies outside every annotated REC segment of the
     listener's tag (there the listener's own and heard coda counts read 0 because nothing was
     annotated, not because it was silent), and the planned model refitted on covered moments only.
  3. Within-episode contrasts of the outcome and of the backward placebo, and how often the placebo
     window overlaps another moment's outcome window.
  4. The 497 partner codas by exclusion step and coda type.
  5. Added 25 December 2026: faults in the S06 records reported after the plan. Moments that read
     sw14_119b, whose published heading has one axis sign wrong (discoveries/compass-repair.md), are
     dropped and the model refitted; moments reaching 090b's drifting posture (from 28,329 s,
     discoveries/drifting-posture.md) are counted.

  python3 -I experiments/identity_coda_turn_review.py RETAG_CSV S06_DIR
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I drops the script directory
import identity_coda_turn as S  # noqa: E402  (frozen scorer, unchanged)
import unanswered_turn as U  # noqa: E402  (pairs, offsets, loaders and helpers, unchanged)

REC_MARGIN = 5.0  # s; a coda start this close to an annotated REC segment counts as inside it
BOOT = 2000


def load_ipi(path):
    """Median of the non-zero table IPIs of each coda, keyed like the scorer's type table."""
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            v = [float(r[f"IPI{k}"]) for k in range(1, 41) if r.get(f"IPI{k}") not in (None, "")]
            v = [x for x in v if x > 0]
            out[(r["Tag"], round(float(r["TsTo"]), 4))] = float(np.median(v)) if v else math.nan
    return out


def trace(codas, prh, offsets, types, horizon=30.0, gate=20.0):
    """Every partner coda with the first planned exclusion it meets (same order as the scorer)."""
    out = []
    for a, b, _, date in U.PAIRS:
        off = offsets[(a, b)]
        for C, L, shift in ((a, b, off), (b, a, -off)):
            cC, cL, hC, hL = codas[C], codas[L], prh[C], prh[L]
            spanC = (cC[0]["start"] + shift, cC[-1]["start"] + shift)
            spanL = (cL[0]["start"], cL[-1]["start"])
            for c in cC:
                if not c["focal"]:
                    continue
                s, t = c["start"] + shift, c["end"] + shift
                ty, _ = types[("sw" + C.split("_")[1], round(c["start"], 4))]
                shared = [d for d in cL if U.same_call(c, d) and abs(d["start"] - s) <= 2]
                if any(d["focal"] for d in shared):
                    why = "credited to both wearers"
                elif not (s - 60 >= 0 and U.idx(t + horizon) < len(hL["p"]) and
                          s - shift - 60 >= 0 and U.idx(t - shift + horizon) < len(hC["p"])):
                    why = "outside prh record"
                elif not (spanL[0] <= s and t + horizon <= spanL[1] and
                          spanC[0] <= s and t + horizon <= spanC[1]):
                    why = "outside annotated stretch"
                elif U.depth(hL, s) > gate or U.depth(hL, t) > gate:
                    why = "listener deeper than 20 m"
                elif None in (U.turn(hL, t, t + horizon), U.turn(hL, t - 30, t), U.turn(hC, t - shift - 30, t - shift)):
                    why = "heading undefined"
                else:
                    why = "used"
                out.append(dict(date=date, C=C, L=L, shift=shift, s=s, t=t, type=ty, cue=int(ty == "1+1+3"),
                                why=why, shared=bool(shared), coda=c))
    return out


def episodes(rows):
    rows = sorted(rows, key=lambda r: (r["date"], r["tA"]))
    ep, last = -1, None
    for r in rows:
        if last is None or r["date"] != last[0] or r["tA"] - last[1] > 120:
            ep += 1
        r["episode"] = ep
        last = (r["date"], r["tA"])
    return rows


def boot(rows, reps=BOOT, seed=S.SEED):
    """The scorer's episode-within-date bootstrap, also counting draws that lack a class."""
    rng = np.random.default_rng(seed)
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["date"]][r["episode"]].append(r)
    F, P = [], []
    for _ in range(reps):
        sample = []
        for date, eps in by.items():
            keys = list(eps)
            for k in rng.choice(len(keys), len(keys), replace=True):
                sample += eps[keys[k]]
        F.append(S.coef(sample))
        P.append(S.coef(sample, placebo=True))
    F, P = np.array(F), np.array(P)
    ci = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    return ci(F), ci(P), ci(F - P), int(np.isnan(F).sum()), int(np.isnan(P).sum())


def fit_line(rows, label):
    n1, n0, e1, e0 = S.counts(rows)
    F, P = S.coef(rows), S.coef(rows, placebo=True)
    (fl, fh), (pl, ph), (dl, dh), nf, np_ = boot(rows)
    m1 = np.mean([r["y"] for r in rows if r["cue"]])
    m0 = np.mean([r["y"] for r in rows if not r["cue"]])
    print(f"{label}: n {len(rows)} (1+1+3 {n1} in {e1} episodes, other {n0} in {e0}); raw {m1:.2f} vs {m0:.2f}; "
          f"F {F:+.2f} [{fl:+.2f}, {fh:+.2f}]; P {P:+.2f} [{pl:+.2f}, {ph:+.2f}]; D {F - P:+.2f} [{dl:+.2f}, {dh:+.2f}]; "
          f"bootstrap draws without an estimate: F {nf}, P {np_} of {BOOT}")


def main():
    retag, s06 = sys.argv[1], sys.argv[2]
    print("S19A sha256", U.check_hash(retag)[:12])
    tags = {t for a, b, _, _ in U.PAIRS for t in (a, b)}
    codas, tagon = U.load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    types = S.load_types(retag)
    ipi = load_ipi(retag)
    prh = {t: U.load_prh(s06, t) for t in sorted(tags)}
    offsets = {(a, b): U.estimate_offset(codas[a], codas[b], pub)[0] for a, b, pub, _ in U.PAIRS}

    stats = Counter()
    rows = S.build(codas, tagon, prh, offsets, types, stats=stats)
    tr = trace(codas, prh, offsets, types)
    used = [x for x in tr if x["why"] == "used"]
    # tie each scorer row to its partner coda: t on the listener's clock
    key = {}
    for x in used:
        key[(x["date"], x["L"], round(x["t"], 3))] = x
    for r in rows:
        a, b = next(p for p in offsets if r["L"] in p)
        tL = r["tA"] if r["L"] == a else r["tA"] + offsets[(a, b)]
        x = key[(r["date"], r["L"], round(tL, 3))]
        r.update(s=x["s"], t=x["t"], shared=x["shared"], coda=x["coda"])
    assert len(rows) == len(used) == 138
    mine = Counter(x["why"] for x in tr)
    assert mine["used"] == stats["used"] and mine["credited to both wearers"] == stats["x credited to both wearers"]
    assert mine["outside prh record"] == stats["x outside prh record"]
    assert mine["outside annotated stretch"] == stats["x outside annotated stretch of a tag"]
    assert mine["listener deeper than 20 m"] == stats["x listener deeper than gate"]
    assert mine["heading undefined"] == stats["x heading undefined (|pitch| > 70)"]
    print(f"scorer moments rebuilt: {len(rows)}; every exclusion count equals the scorer's")
    (fl, fh), _, (dl, dh), nf, np_ = boot(rows)
    print(f"scorer bootstrap replayed (same seed, 2000 draws): F [{fl:+.2f}, {fh:+.2f}], D [{dl:+.2f}, {dh:+.2f}]; "
          f"draws without an estimate: F {nf}, P {np_}")

    # ------------------------------------------------------------------ 1. caller credit
    print("\n1. CALLER CREDIT BY DATE (partner = Focal row on the caller's tag; both directions of each pair)")
    for a, b, _, date in U.PAIRS:
        g = [x for x in tr if x["date"] == date]
        n_sh = sum(x["shared"] for x in g)
        n_dbl = sum(x["why"] == "credited to both wearers" for x in g)
        oth = sum(1 for r in rows if r["date"] == date and not r["cue"])
        print(f"  {date}: partner codas {len(g)}; also logged on the other tag {n_sh}; "
              f"of those credited to both wearers {n_dbl}; other-type moments used {oth}")
    a, b = "sw15_078a", "sw15_078c"
    off = offsets[(a, b)]
    sh = [d["start"] for c in codas[a] for d in codas[b] if U.same_call(c, d) and abs(d["start"] - (c["start"] + off)) <= 2]
    mt = [r["tA"] + off for r in rows if r["date"] == "2015-03-19"]
    print(f"  2015-03-19: codas logged on both tags lie at {min(sh):.0f}-{max(sh):.0f} s on 078c's clock (n {len(sh)}); "
          f"the moments lie at {min(mt):.0f}-{max(mt):.0f} s")
    print("  2014-04-29 other-type moments, median table IPI (ms) on the caller's tag:")
    for r in rows:
        if r["date"] == "2014-04-29" and not r["cue"]:
            print(f"    caller {r['C']} {r['type']}: {ipi[('sw' + r['C'].split('_')[1], round(r['coda']['start'], 4))]:.3f}")
    for tag in ("sw14_119a", "sw14_119b"):
        v = [ipi[("sw" + tag.split("_")[1], round(x["coda"]["start"], 4))] for x in tr
             if x["C"] == tag and x["why"] != "credited to both wearers"]
        v = [u for u in v if not math.isnan(u)]
        print(f"    {tag} codas credited to it alone: median {np.median(v):.3f}, "
              f"quartiles {np.percentile(v, 25):.3f}-{np.percentile(v, 75):.3f} (n {len(v)})")

    # ------------------------------------------------------------------ 2. listener coverage
    print(f"\n2. LISTENER COVERAGE (inside = coda start within {REC_MARGIN:.0f} s of the first-to-last coda span "
          "of an annotated REC segment on the listener's tag)")
    seg = {}
    for tag in tags:
        sp = {}
        for c in codas[tag]:
            lo, hi = sp.get(c["rec"], (math.inf, -math.inf))
            sp[c["rec"]] = (min(lo, c["start"]), max(hi, c["start"]))
        seg[tag] = list(sp.values())
    for r in rows:
        r["covered"] = any(lo - REC_MARGIN <= r["s"] <= hi + REC_MARGIN for lo, hi in seg[r["L"]])
        r["window_covered"] = any(lo - REC_MARGIN <= r["s"] - 60 and r["s"] <= hi + REC_MARGIN for lo, hi in seg[r["L"]])
    tab = Counter()
    for r in rows:
        k = (r["date"], r["L"], "1+1+3" if r["cue"] else "other")
        tab[k + ("n",)] += 1
        tab[k + ("outside",)] += not r["covered"]
        tab[k + ("logged",)] += r["shared"]
    for k in sorted({k[:3] for k in tab}):
        print(f"  {k[0]} listener {k[1]} {k[2]}: {tab[k + ('n',)]} moments, outside {tab[k + ('outside',)]}, "
              f"also logged on the listener's tag {tab[k + ('logged',)]}")
    for u, lab in ((1, "1+1+3"), (0, "other")):
        g = [r for r in rows if r["cue"] == u]
        print(f"  {lab}: outside {sum(not r['covered'] for r in g)} of {len(g)}; "
              f"logged on the listener's tag {sum(r['shared'] for r in g)} of {len(g)}")
    print(f"  all: outside {sum(not r['covered'] for r in rows)} of {len(rows)}; "
          f"whole rival window [s - 60, s] inside one segment {sum(r['window_covered'] for r in rows)} of {len(rows)}")
    print("  outside moments with listener own + heard codas in [s - 60, s) = 0: "
          f"{sum(not r['covered'] and r['ownL60'] + r['heardL60'] == 0 for r in rows)} of "
          f"{sum(not r['covered'] for r in rows)}")
    cov = episodes([dict(r) for r in rows if r["covered"]])
    print("  Planned model on covered moments only (episodes re-joined on these moments):")
    fit_line(cov, "  covered")
    for d in sorted({r["date"] for r in cov}):
        g = [r for r in cov if r["date"] == d]
        print(f"    {d}: n {len(g)} (1+1+3 {sum(r['cue'] for r in g)}, other {sum(1 - r['cue'] for r in g)})")
    print(f"    without 2015-03-31: F {S.coef([r for r in cov if r['date'] != '2015-03-31']):+.2f}")

    # ------------------------------------------------------------------ 3. within episodes, placebo overlap
    print("\n3. WITHIN-EPISODE CONTRASTS (mean after 1+1+3 minus mean after other types, deg; episodes with both)")
    cy, cp = [], []
    for e in sorted({r["episode"] for r in rows}):
        g = [r for r in rows if r["episode"] == e]
        if len({r["cue"] for r in g}) < 2:
            continue
        y1 = [r["y"] for r in g if r["cue"]]
        y0 = [r["y"] for r in g if not r["cue"]]
        p1 = [r["placebo"] for r in g if r["cue"] and r["placebo"] is not None]
        p0 = [r["placebo"] for r in g if not r["cue"] and r["placebo"] is not None]
        cy.append(np.mean(y1) - np.mean(y0))
        cp.append(np.mean(p1) - np.mean(p0))
        print(f"  episode {e} ({g[0]['date']}, listeners {'/'.join(sorted({r['L'][-4:] for r in g}))}): "
              f"turn {np.mean(y1):.1f} (n {len(y1)}) vs "
              f"{np.mean(y0):.1f} (n {len(y0)}) -> {cy[-1]:+.1f}; placebo {np.mean(p1):.1f} vs {np.mean(p0):.1f} "
              f"-> {cp[-1]:+.1f}")
    print(f"  mean of episode contrasts: turn {np.mean(cy):+.1f}, placebo {np.mean(cp):+.1f}; "
          f"turn contrast positive in {sum(c > 0 for c in cy)} of {len(cy)}")
    for r in rows:
        r["sA"] = r["tA"] - (r["t"] - r["s"])  # coda start on the pair's first-tag clock
    ov = ov_any = 0
    for r in rows:
        # (s - 30, s) and (t_q, t_q + 30) overlap  <=>  t_q < s < t_q + 60
        near = [q for q in rows if q is not r and q["date"] == r["date"] and q["tA"] < r["sA"] < q["tA"] + 60]
        ov += any(q["L"] == r["L"] for q in near)
        ov_any += bool(near)
    print(f"  placebo window (s - 30, s) overlaps the outcome window (t, t + 30) of another moment: "
          f"same listener {ov} of {len(rows)}; either listener of that date {ov_any} of {len(rows)}")

    # ------------------------------------------------------------------ 4. exclusions by type
    print("\n4. PARTNER CODAS BY EXCLUSION STEP AND TYPE")
    steps = ["credited to both wearers", "outside prh record", "outside annotated stretch",
             "listener deeper than 20 m", "heading undefined", "used"]
    for u, lab in ((1, "1+1+3"), (0, "other")):
        g = [x for x in tr if x["cue"] == u]
        print(f"  {lab} ({len(g)}): " + ", ".join(f"{s} {sum(x['why'] == s for x in g)}" for s in steps))
    deep = Counter(x["type"] for x in tr if not x["cue"] and x["why"] == "listener deeper than 20 m")
    print("  other types removed by the depth gate:", dict(deep.most_common()))

    # ------------------------------------------------------------------ 5. S06 faults reported later (added 25 Dec)
    print("\n5. S06 FAULTS REPORTED AFTER THE PLAN")
    bad = "sw14_119b"  # published heading has one axis sign wrong (discoveries/compass-repair.md, #1613)
    print(f"  moments that read {bad} heading: as listener {sum(r['L'] == bad for r in rows)} "
          f"(other types {sum(r['L'] == bad and not r['cue'] for r in rows)}), as caller {sum(r['C'] == bad for r in rows)}")
    fit_line(episodes([dict(r) for r in rows if bad not in (r["L"], r["C"])]), f"  without {bad}")
    off = offsets[("sw15_090a", "sw15_090b")]
    late = [r for r in rows if r["date"] == "2015-03-31" and r["tA"] + off + 30 >= 28329]
    print(f"  2015-03-31 moments whose window reaches 090b's drifting stretch (from 28,329 s, "
          f"discoveries/drifting-posture.md, #2647): {len(late)} of {sum(r['date'] == '2015-03-31' for r in rows)}")


if __name__ == "__main__":
    main()
