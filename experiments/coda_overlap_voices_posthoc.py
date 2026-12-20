"""Post hoc (written after the S19A voice check was scored): does the two-voice
excess survive a local shift that keeps both whales in the same activity bout?

The frozen voice check rotates the other voice anywhere in its recording. If
both whales call in the same bursts, that null spreads the other voice into
silent stretches and inflates the ratio. Here one voice moves by 2-S s only.
References stay fixed and must have their whole pre/in/post window inside
the recording. W>O shifts the other voice; O>W shifts the wearer. One shift
per recording per draw.

    python3 -I experiments/coda_overlap_voices_posthoc.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import coda_overlap_voices as cv  # noqa: E402

DRAWS = 1000


def inside(refs, lo, hi):
    return [(a0, d) for a0, d in refs if a0 - d >= lo and a0 + 2 * d <= hi]


def counts(rec, keep, sh_o=0.0, sh_w=0.0):
    hi = rec["lo"] + rec["span"]
    os_ = [o for o in rec["O"] if keep(o)]
    w_refs = inside([(w["t0"], w["d"]) for w in rec["W"]], rec["lo"], hi)
    o_refs = inside([(o["t0"], o["d"]) for o in os_], rec["lo"], hi)
    return {"W>O": cv.windows(w_refs, sorted(o["t0"] + sh_o for o in os_)),
            "O>W": cv.windows(o_refs, sorted(w["t0"] + sh_w for w in rec["W"]))}


def local(recs, dates, keep, s_max):
    recs = [r for r in recs if r["date"] in dates]
    obs = {w: 0 for w in cv.WINDOWS}
    for r in recs:
        c = counts(r, keep)
        for w in cv.WINDOWS:
            obs[w] += c["W>O"][w] + c["O>W"][w]
    rng = random.Random(0)
    tots = []
    for _ in range(DRAWS):
        t = {w: 0 for w in cv.WINDOWS}
        for r in recs:
            so = rng.uniform(2, s_max) * rng.choice((-1, 1))
            sw = rng.uniform(2, s_max) * rng.choice((-1, 1))
            # W>O from the shifted other voice, O>W from the shifted wearer
            a = counts(r, keep, sh_o=so)
            b = counts(r, keep, sh_w=sw)
            for w in cv.WINDOWS:
                t[w] += a["W>O"][w] + b["O>W"][w]
        tots.append(t)
    out = {}
    for w in cv.WINDOWS:
        e = sum(t[w] for t in tots) / DRAWS
        p = (1 + sum(abs(t[w] - e) >= abs(obs[w] - e) for t in tots)) / (DRAWS + 1)
        out[w] = (obs[w], e, p)
    return out


def main(path):
    rows = cv.load(path)
    cv.classify(rows, 0.10)
    chosen, _ = cv.views(rows)
    recs, _ = cv.build(rows, chosen)
    dev = {d for d in chosen if d in cv.DEV}
    later = {d for d in chosen if d not in cv.DEV and d not in cv.NEW}
    new = {d for d in chosen if d in cv.NEW}
    for label, dates in (("Development", dev), ("Later (spent)", later), ("2016-04-12 alone", new),
                         ("Development without 2015-03-02", dev - {"2015-03-02"})):
        for name, keep in (("two-voice", cv.TWO), ("ambiguous", cv.AMB)):
            for s in (10, 30):
                res = local(recs, dates, keep, s)
                print(f"{label}, {name} O, shift 2-{s} s: " + ", ".join(
                    f"{w} {o} vs {e:.2f} (O/E {o / e if e else float('nan'):.3f}, p={p:.4f})"
                    for w, (o, e, p) in res.items()))


if __name__ == "__main__":
    main(sys.argv[1])
