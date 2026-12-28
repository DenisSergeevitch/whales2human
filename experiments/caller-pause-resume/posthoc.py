"""POST HOC (written after score.txt): describe the own codas behind the cue rows, and the annotated span per tag.
Decides nothing. Same arguments as score.py. Prints counts only: the terms of S429C (SOURCES.md) forbid rows, click times
and anything that locates a click, so the per-coda rows are withheld.

python3 -I experiments/caller-pause-resume/posthoc.py --repo . --s06 "$D/S06" --s19a ... --clall ... --out experiments/caller-pause-resume/posthoc.txt
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S


def main():
    ap = argparse.ArgumentParser()
    for k in ("repo", "s06", "s19a", "clall", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    out = []
    say = lambda *x: (out.append(" ".join(str(v) for v in x)), print(*x))
    D = S.depths(a.s06, a.repo)
    R = S.rows(a.s19a)
    tags = sorted(t for t in R if t in D)
    K = S.clicks(a.clall, tags)
    say("POST HOC. Annotated span (first to last S19A row) per tag, record length, seconds >=100 m inside the span")
    for t in tags:
        z = D[t][0]
        allr = np.array([r["t"] for r in R[t]])
        lo, hi = int(allr.min()), int(min(allr.max(), len(z) - 1))
        say(f"  {t} span {lo}-{hi} s of {len(z)} s, deep seconds in span {int((z[lo:hi + 1] >= 100).sum())}, rows {len(allr)}")
    say("\nPOST HOC. Own codas at >=100 m that start 10-600 s after the last regular click of the dive (the cue codas):")
    say("(per-coda rows withheld: the S429C terms forbid anything that locates a click)")
    summ = {"dev": [], "later": []}
    for t in tags:
        z = D[t][0]
        k = K[t][:, 0]
        keep = np.ones(len(k), bool)
        for r in R[t]:
            keep &= ~((k >= r["t"] - .05) & (k <= r["t"] + r["dur"] + .05))
        k = k[keep]
        own = sorted(r["t"] for r in R[t] if r["own"])
        grp = "dev" if t[:8] in S.DEV else ("later" if t[:8] in S.LATER else "?")
        for c in own:
            i = int(c)
            if i >= len(z) - 1 or i < 10 or z[i] < 100:
                continue
            sh = np.flatnonzero(z[:i + 1] <= 10)
            if not len(sh):
                continue
            prior = k[(k > sh[-1]) & (k < c)]
            if not len(prior) or not 10 <= c - prior[-1] <= 600:
                continue
            nxt = k[k > c]
            up = np.flatnonzero(z[i:] <= 10)
            t_up = i + up[0] if len(up) else np.inf
            nc = nxt[0] - c if len(nxt) else np.inf
            surfaced = t_up < (c + nc)
            more = sum(1 for o in own if c < o <= c + 30)
            summ[grp].append((nc, surfaced, more, (z[i] - z[i - 10]) / 10, c - prior[-1]))
    for g, v in summ.items():
        if not v:
            continue
        nc = np.array([x[0] for x in v]); sf = np.array([x[1] for x in v]); mo = np.array([x[2] for x in v]); vz = np.array([x[3] for x in v])
        say(f"\n{g}: {len(v)} codas; next regular click within 30 s {int((nc <= 30).sum())}; surfaced before any click {int(sf.sum())}; "
            f"another own coda within 30 s {int((mo > 0).sum())}; rising (vz<0) {int((vz < 0).sum())}; next regular click after 30 "
            f"to 500 s {int(((nc > 30) & (nc <= 500)).sum())}, over 500 s or none {int((nc > 500).sum())}")
        pz = np.array([x[4] for x in v])
        r = vz < 0
        say(f"  {g}: rising and surfaced first {int((r & sf).sum())}, rising not surfaced {int((r & ~sf).sum())}, sinking/level surfaced {int((~r & sf).sum())}; "
            f"rising |vz| {np.abs(vz[r]).min():.2f}-{np.abs(vz[r]).max():.2f} m/s; pause before rising codas under 60 s {int((pz[r] < 60).sum())}, "
            f"60 to 120 s {int(((pz[r] >= 60) & (pz[r] < 120)).sum())}, 120 s or more {int((pz[r] >= 120).sum())}; next click within 500 s of sinking/level codas {int((nc[~r] <= 500).sum())} of {int((~r).sum())}")
    # grid-row shares (same rules as score.py)
    use = [t for t in tags if len(K[t])]
    res = S.run(D, R, K, use)
    for g, d in (("dev", res["dev"]), ("later", res["lat"])):
        c = d["o"] == 1
        say(f"{g} grid rows: after own coda {int(d['y'][c].sum())} of {int(c.sum())} restart; other rows {int(d['y'][~c].sum())} of {int((~c).sum())} "
            f"({d['y'][~c].mean():.4f})")
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
