"""POST HOC after review (2026-12-26). Decides nothing; the planned verdict stays in score.txt.
1 bout-level counts of the cue codas; 2 cue rows, G and whether 5 restarts are reached in each sensitivity; 3 a 60 s horizon;
4 S19A rows with empty Focal per tag (skipped by score.py, their coda clicks stay regular clicks).
Same arguments as score.py."""
import argparse, csv, os, sys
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
    use = [t for t in tags if len(K[t])]

    say("POST HOC after review.\n1. Cue codas grouped into bouts (own codas of one tag less than 60 s apart).")
    say("   A bout counts as restarting if any of its grid rows after a coda has Y=1.")
    res = S.run(D, R, K, use)
    for g, d in (("dev", res["dev"]), ("later", res["lat"])):
        bouts = {}
        for tag in sorted(set(d["tag"])):
            own = sorted(r["t"] for r in R[tag] if r["own"])
            bid, last, lab = -1, -1e9, {}
            for o in own:
                if o - last >= 60:
                    bid += 1
                lab[o] = bid
                last = o
            m = (d["tag"] == tag) & (d["o"] == 1)
            for t, y in zip(d["t"][m], d["y"][m]):
                c = max(o for o in own if t - 10 < o <= t)
                bouts.setdefault((tag, lab[c]), []).append(y)
        nb = len(bouts)
        nr = sum(1 for v in bouts.values() if max(v) == 1)
        say(f"   {g}: {nb} bouts with cue rows, {nr} with a restart; bouts per tag: " +
            ", ".join(f"{t} {sum(1 for k in bouts if k[0] == t)}" for t in sorted({k[0] for k in bouts})))

    say("\n2. Later rows after an own coda in each sensitivity: cue rows, restarts (only whether the 5 of the gate are reached), G")
    say("   Restart counts of the sensitivities and at 60 s are withheld: beside the planned count they would place a click (S429C terms).")
    for name, kw in [("planned", {}), ("S1 pause >=20 s", dict(pause_min=20)), ("S2 depth >=200 m", dict(depth_min=200)),
                     ("S3 cue window 20 s", dict(cue_win=20))]:
        r = S.run(D, R, K, use, **kw)
        c = r["lat"]["o"] == 1
        say(f"   {name}: {int(c.sum())}, {'fewer than 5' if r['lat']['y'][c].sum() < 5 else '5 or more'}, G {r['g'].sum():+.4f}")

    say("\n3. Horizon 60 s instead of 30 s (refit on development, scored on later)")
    S.HORIZON = 60
    r = S.run(D, R, K, use)
    for g, d in (("dev", r["dev"]), ("later", r["lat"])):
        c = d["o"] == 1
        say(f"   {g}: rows {len(d['y'])}, cue rows {int(c.sum())}, other Y share {d['y'][~c].mean():.4f}")
    say(f"   own-coda slope {r['wf'][-1]:+.4f}; G later {r['g'].sum():+.4f}")
    S.HORIZON = 30

    say("\n4. S19A rows with empty Focal (skipped by score.py) per tag with depth")
    n = {}
    for row in csv.DictReader(open(a.s19a, encoding="utf-8")):
        tag = "sw%s_%s" % (row["Date"][-2:], row["Tag"].removeprefix("sw"))
        if not row["Focal"]:
            n[tag] = n.get(tag, 0) + 1
    say("   " + (", ".join(f"{t} {v}" for t, v in sorted(n.items())) or "none"))
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
