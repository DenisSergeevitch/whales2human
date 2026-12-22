"""How sensitive is T-403 (size and reply) to the non-focal table-IPI error profile?

Imports experiments/size_reply.py from the checkout (merged on main) unchanged,
perturbs the IPI of non-wearer codas after loading (table -> plausible truth),
rebuilds the cases with T-403's own functions and reports the development
counts (larger / smaller, replies) and the pooled risk difference.

Error model (post-review correction 2026-12-22): --model takes the JSON
written by audio_ipi_errors.py (measured sw061b profile: error probability
tied to the table value, measured ratios), with --ceiling for "every value
at or below the edge wrong". --model uniform is the pre-review model (rate
RATE on every non-wearer value, half doubled, the rest divided by
U(0.64, 0.91)), kept only as an unrealistic worst case.

    python -I experiments/audio_ipi_bound_t403.py --data "$D" --model "$Q/error-model.json" [--ceiling] [--draws 200]
"""
import argparse
import random
import sys
from collections import defaultdict
from fractions import Fraction


def counts(sr, codas, tagdate):
    streams = defaultdict(list)
    for c in codas:
        streams[c.tag, c.rec].append(c)
    cases = []
    for k in sorted(streams):
        for e in sr.build(streams[k]):
            e["date"] = tagdate[e["c"].tag]
            cases.append(e)
    dev = [c for c in cases if not c["reason"] and c["date"] in sr.DEV and c["y"] is not None]
    L = [c for c in dev if c["big"]]
    S = [c for c in dev if not c["big"]]
    return len(L), sum(c["y"] for c in L), len(S), sum(c["y"] for c in S), {id(c["c"]): (c["big"], c["date"]) for c in dev}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", default=str(__import__("pathlib").Path(__file__).resolve().parent))
    ap.add_argument("--data", required=True)
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--model", required=True, help="error-model JSON from audio_ipi_errors.py, or 'uniform'")
    ap.add_argument("--ceiling", action="store_true", help="every value at or below the edge is wrong")
    ap.add_argument("--rate", type=float, default=0.225, help="uniform model only: non-wearer error rate")
    a = ap.parse_args()
    sys.path.insert(0, a.code)
    import size_reply as sr
    import audio_ipi_errors as ae
    model = ae.load_model(a.model, rate=a.rate, ceiling=a.ceiling)
    print(f"error model {model.describe()}")
    sr.IPI_MODE = "grid"
    codas, tagdate = sr.load(a.data)
    sr.flag_duplicates(codas, tagdate)   # timing only, independent of IPI
    base = {id(c): c.ipi for c in codas}
    nL, kL, nS, kS, lab0 = counts(sr, codas, tagdate)
    print(f"published rule: larger {kL}/{nL} ({kL / nL:.3f}) vs smaller {kS}/{nS} ({kS / nS:.3f}); "
          f"difference {kL / nL - kS / nS:+.3f}")
    rng = random.Random(20261221)
    res = []
    for _ in range(a.draws):
        for c in codas:
            v = base[id(c)]
            if c.focal == 0 and v is not None:
                q = model.draw(float(v), rng)
                if q is not None:
                    v = Fraction(v) / Fraction(q).limit_denominator(1000)
            c.ipi = v
        res.append(counts(sr, codas, tagdate))
    for c in codas:
        c.ipi = base[id(c)]
    diffs = sorted(kl / nl - ks / ns for nl, kl, ns, ks, _ in res if nl and ns)
    nls = sorted(r[0] for r in res)
    nw = [float(c.ipi) for c in codas if c.focal == 0 and c.ipi is not None and tagdate[c.tag] in sr.DEV]
    print(f"development-date non-wearer IPIs {len(nw)}; expected wrong under the model "
          f"{sum(model.p(t) for t in nw):.1f} ({sum(model.p(t) for t in nw) / len(nw):.1%})")
    print(f"perturbed non-wearer IPIs ({a.draws} draws): larger n median {nls[len(nls) // 2]} "
          f"(range {nls[0]}-{nls[-1]}); reply-rate difference larger minus smaller median "
          f"{diffs[len(diffs) // 2]:+.3f} (2.5-97.5 % {diffs[int(.025 * len(diffs))]:+.3f} to "
          f"{diffs[int(.975 * len(diffs)) - 1]:+.3f}); draws with difference > 0: {sum(d > 0 for d in diffs)}")

    # group membership against the published labels (cases scored in both)
    def med(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2]
    fl = []
    for *_, lab in res:
        s2l = sum(1 for k, (b, _) in lab.items() if k in lab0 and b and not lab0[k][0])
        l2s = sum(1 for k, (b, _) in lab.items() if k in lab0 and not b and lab0[k][0])
        day = sum(1 for k, (b, d) in lab.items() if k in lab0 and b != lab0[k][0] and d == "2015-03-02")
        fl.append((s2l, l2s, sum(k not in lab0 for k in lab), sum(k not in lab for k in lab0), day,
                   sum(1 for k, (b, _) in lab.items() if b and (k not in lab0 or not lab0[k][0]))))
    print(f"group changes against the published {len(lab0)} cases, median per draw: smaller to larger "
          f"{med([f[0] for f in fl])}, larger to smaller {med([f[1] for f in fl])}, new cases {med([f[2] for f in fl])}, "
          f"dropped {med([f[3] for f in fl])}; changes on 2015-03-02 (sw061b, the census tag) {med([f[4] for f in fl])}; "
          f"larger-group cases not larger in the published labels {med([f[5] for f in fl])}")


if __name__ == "__main__":
    main()
