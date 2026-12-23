"""Bound the pair-voice verdicts by the table-IPI error profile (Part 3 of audio-ipi-plan.md).

Imports pair_voice.py / pair_range.py from --code (main's experiments/, with
the #747 equivalence check for "one voice") and re-scores the rule with the
link IPI taken from (A) both views as published, (B) the near (credited
wearer's) view only, (C) the far view only, (D) both views but only links
whose two views agree within 0.10 ms, and (E) Monte Carlo: far views replaced
by a draw from the error model (table -> plausible truth), N draws. Where the
one-voice condition holds, the bout-bootstrap equivalence check of
pair_voice.bout_equiv decides between "one voice" and "inconclusive, no
detectable contrast", as in pair_voice.main.

Error model (post-review correction 2026-12-22): --model takes the JSON
written by audio_ipi_errors.py (measured sw061b profile: error probability
tied to the table value, measured ratios), with --ceiling for "every value
at or below the edge wrong". --model uniform is the pre-review model
(rate RATE on every far view, a share HALF_SHARE doubled, the rest divided
by U(0.64, 0.91)), kept only as an unrealistic worst case. Before the
Monte Carlo, each pair prints how many far views the model expects to be
wrong next to how many far views actually differ from the near view.

    python -I experiments/audio_ipi_bound_t297.py --code <main checkout>/experiments --data "$D" --model "$Q/error-model.json" [--ceiling] [--draws 200]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, help="experiments/ of a main checkout (pair_voice.py with #747)")
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--model", required=True, help="error-model JSON from audio_ipi_errors.py, or 'uniform'")
    ap.add_argument("--ceiling", action="store_true", help="every value at or below the edge is wrong")
    ap.add_argument("--rate", type=float, default=0.225, help="uniform model only: far-view error rate")
    ap.add_argument("--half-share", type=float, default=0.5, help="uniform model only: share of errors doubled")
    a = ap.parse_args()
    sys.path.insert(0, a.code)
    import pair_range as pr
    import pair_voice as pv
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import audio_ipi_errors as ae
    pv.N_PERM = 2000
    model = ae.load_model(a.model, rate=a.rate, half_share=a.half_share, ceiling=a.ceiling)
    print(f"error model {model.describe()}")
    print(f"pair_voice.py with the equivalence check: {hasattr(pv, 'bout_equiv')}")

    rows = pr.read(a.data)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ipi, _ = pv.join(rows, pv.load_s19a(a.data))
    pairs, _, marks = pr.link(rows)
    pr.PAIRS.update(pairs)
    links, _ = pr.direct(pairs, marks)

    setup = {}
    for key in sorted(links):
        ta_, tb_ = key
        ls = links[key]
        excl = pv.any_candidate(by_tag, ta_, tb_)
        sig, own_rows = {}, {}
        for t in key:
            own = [r for r in by_tag[t] if r["wearer"] and r["row"] not in excl and ipi[r["row"]] is not None]
            sig[t] = (pv.med([ipi[r["row"]] for r in own]), len(own))
            own_rows[t] = own
        recs = []
        for l in ls:
            xa, xb = ipi[l["ra"]], ipi[l["rb"]]
            if xa is None or xb is None:
                continue
            near, far = (xa, xb) if l["s"] == 1 else (xb, xa)
            recs.append(dict(l=l, xa=xa, xb=xb, near=near, far=far))
        setup[key] = (sig, own_rows, recs, pr.bouts(ls))

    def score(key, value):
        """Frozen rule on link values value(rec) (None = drop). Returns verdict and counts."""
        sig, own_rows, recs, bts = setup[key]
        ta_, tb_ = key
        E = sig[ta_][0] - sig[tb_][0]
        val, lab, used = [], [], []
        for r in recs:
            v = value(r)
            if v is None:
                continue
            val.append(v)
            lab.append(r["l"]["s"])
            used.append(r)
        n_a, n_b = lab.count(1), lab.count(-1)
        if n_a == 0 or n_b == 0:
            return dict(v="one direction", n_a=n_a, n_b=n_b)
        sgn = 1 if E > 0 else -1
        delta, p1, p2 = pv.perm(val, lab, sgn)
        own_sig = {1: (sig[ta_][0], sig[tb_][0]), -1: (sig[tb_][0], sig[ta_][0])}
        agree = {s: sum(pv.nearer(v, *own_sig[s]) for v, s2 in zip(val, lab) if s2 == s) for s in (1, -1)}
        equiv = None
        if abs(delta) <= pv.ONE_VOICE and p2 > 0.05 and hasattr(pv, "bout_equiv"):
            equiv = pv.bout_equiv([dict(l=r["l"], L=x) for x, r in zip(val, used)], bts)[4]
        v = pv.verdict(E, (sig[ta_][1], sig[tb_][1]), n_a, n_b, agree[1] / n_a, agree[-1] / n_b, delta, p1, p2,
                       *([equiv] if hasattr(pv, "bout_equiv") else []))
        # time-local guard, as in pair_voice.main
        lk = {1: [0, 0], -1: [0, 0]}
        for x, s, r in zip(val, lab, used):
            l = r["l"]
            loc = {}
            for t, tt in ((ta_, l["ta"]), (tb_, l["tb"])):
                near = [ipi[q["row"]] for q in own_rows[t] if abs(q["t"] - tt) <= pv.LOCAL_S]
                loc[t] = pv.med(near) if len(near) >= pv.MIN_LOCAL else None
            own_t, oth_t = (ta_, tb_) if s == 1 else (tb_, ta_)
            if loc[own_t] is None or loc[oth_t] is None:
                continue
            lk[s][1] += 1
            lk[s][0] += pv.nearer(x, loc[own_t], loc[oth_t])
        for s, prim in ((1, agree[1] / n_a), (-1, agree[-1] / n_b)):
            k, n = lk[s]
            if n and {pv.band(prim), pv.band(k / n)} == {"high", "low"}:
                v = "inconclusive (time-local guard)"
        return dict(v=v, delta=delta, p1=p1, n_a=n_a, n_b=n_b, agree_a=agree[1], agree_b=agree[-1], E=E)

    variants = {
        "A both views (published)": lambda r: (r["xa"] + r["xb"]) / 2,
        "B near view only": lambda r: r["near"],
        "C far view only": lambda r: r["far"],
        "D both views, |xa-xb| <= 0.10 ms only": lambda r: (r["xa"] + r["xb"]) / 2 if abs(r["xa"] - r["xb"]) <= 0.10 else None,
    }
    for key in sorted(setup):
        sig, _, recs, _ = setup[key]
        dv = [abs(r["xa"] - r["xb"]) for r in recs]
        print(f"\n## {key[0]}-{key[1]}: links valid {len(recs)}; views within 0.10 ms {sum(d <= .10 for d in dv)}/{len(dv)}; "
              f"far view off by > 25 % of near {sum(abs(r['far'] - r['near']) > .25 * r['near'] for r in recs)}")
        for name, fn in variants.items():
            s = score(key, fn)
            if "delta" in s:
                print(f"  {name:42s} {s['v']:32s} delta {s['delta']:+.4f} (E {s['E']:+.4f}) p1 {s['p1']:.4f} "
                      f"agree a {s['agree_a']}/{s['n_a']} b {s['agree_b']}/{s['n_b']}")
            else:
                print(f"  {name:42s} {s['v']}")
        if recs:
            low = "".join(f"at or below {b['hi']:.3f} ms {sum(r['far'] <= b['hi'] for r in recs)}, "
                          for b in (model.bands or [])[:2])
            print(f"  far views {len(recs)}: {low}expected wrong under the model "
                  f"{sum(model.p(r['far']) for r in recs):.1f}; observed far views off the near view by > 0.10 ms "
                  f"{sum(abs(r['far'] - r['near']) > .10 for r in recs)}, by > 25 % "
                  f"{sum(abs(r['far'] - r['near']) > .25 * r['near'] for r in recs)}")
        rng = random.Random(20261221)
        tally, ag, nohi = Counter(), [], Counter()
        for _ in range(a.draws):
            draw, hi = {}, False
            for r in recs:
                f = r["far"]
                q = model.draw(f, rng)
                if q is not None:
                    f = f / q
                    hi = hi or q > 1
                draw[id(r)] = f
            s = score(key, lambda r: (r["near"] + draw[id(r)]) / 2)
            tally[s["v"]] += 1
            if not hi:
                nohi[s["v"]] += 1
            if "agree_a" in s:
                ag.append((s["agree_a"], s["agree_b"]))
        ag.sort()
        print(f"  E Monte Carlo far-view errors ({a.draws} draws): {dict(tally)}; "
              f"agree a median {ag[len(ag) // 2][0] if ag else '-'} (min {min(x for x, _ in ag) if ag else '-'}), "
              f"agree b min {min(y for _, y in ag) if ag else '-'}")
        if model.bands is not None:
            print(f"    draws without a simulated too-high error: {sum(nohi.values())}, {dict(nohi)}")


if __name__ == "__main__":
    main()
