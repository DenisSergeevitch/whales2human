"""POST HOC AFTER THE THIRD REVIEW (26 December 2026): recount of the random-phase control of posthoc3.py.

Shares no code with score.py or posthoc3.py. Cases, bands, the stratified difference and the permutation are those of
check2.py. Every coda of another whale is moved by its own random -100 to +100 ms before the cases are built again.

python3 -I experiments/cause-own-click-mask/check4.py --csv PATH --out experiments/cause-own-click-mask/check4.txt
"""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check2 as K


def gaps(cs):
    el = [dict(c, Y=int(c["ntyp"] == c["otyp"])) for c in cs if not c["prior"] and c["ntyp"] is not None]
    low = [c for c in cs if c["s"] == 0]
    return dict(type_gap=K.mh(cs, "prior"), click_gap=K.mh(cs, "n"), placebo=K.mh([c for c in cs if not c["ofirst"]], "prior"),
                effect=K.mh(el, "Y"), A1=sum(c["C"] for c in cs) / sum(c["ph"] for c in cs),
                lowest_band=sum(c["C"] for c in low) - sum(c["ph"] for c in low))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--csv", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = K.load(a.csv)
    # K.cases uses the types of distant codas only for the copy excess, which this control does not need
    rnd, tabs, fails, NA, N = random.Random(11), [], 0, 40, 200
    real = gaps(K.cases(rows)[0])
    for k in range(N):
        moved = []
        for r in rows:
            s = rnd.uniform(-.1, .1) if r["f"] == 0 else 0.0
            moved.append(dict(r, t=[x + s for x in r["t"]], st=r["st"] + s))
        cs = K.cases(moved)[0]
        tabs.append(gaps(cs))
        if k < NA:
            ps = [K.perm([c for c in cs if c[v] is not None], v, "two", B=400, seed=1000 + k)[1] for v in ("n", "dur", "prior", "ofirst", "ltp")]
            fails += min(ps) < .01
    out = ["POST HOC AFTER THE THIRD REVIEW: recount of the random-phase control (own moves and shuffles)",
           "A2 fails in %d of %d tables with random phase (400 shuffles each; the covariate later cannot fail)" % (fails, NA),
           "quantity | real table | %d random tables, mean (95%%) | two-sided p about that mean" % N]
    for key in real:
        v = sorted(t[key] for t in tabs)
        m = sum(v) / N
        p = (sum(abs(x - m) >= abs(real[key] - m) for x in v) + 1) / (N + 1)
        out.append("%s | %+.4f | %+.4f (%+.4f to %+.4f) | %.3f" % (key, real[key], m, v[int(.025 * N)], v[int(.975 * N) - 1], p))
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
