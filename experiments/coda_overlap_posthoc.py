"""Post hoc challenges to the overlap result (written after seeing coda_overlap.py output).

1. Drop near-duplicates: any B coda starting within 100 ms of an A coda, or with the
   same click count and every ICI within 30 ms of an overlapping A coda.
2. Local null: shift B's whole train by a uniform offset in [-S, -2] or [2, S] seconds
   (S = 10 and 30), without wrapping, keeping only A codas whose windows stay inside
   the recording span. Preserves B's rhythm and the local activity bout.
Usage: python3 -I experiments/coda_overlap_posthoc.py path/to/sperm-whale-dialogues.csv
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import coda_overlap as ov  # noqa: E402


def near_duplicate(b, a_codas):
    for a in a_codas:
        lag = abs(b["t0"] - a["t0"])
        if lag < 0.1:
            return True
        if (lag < max(a["d"], b["d"]) and len(a["icis"]) == len(b["icis"])
                and all(abs(x - y) <= 0.03 for x, y in zip(a["icis"], b["icis"]))):
            return True
    return False


def strip(recs):
    out, dropped = [], 0
    for r in recs:
        pairs = []
        for a, b, A, B in r["pairs"]:
            kept = [x for x in B if not near_duplicate(x, A)]
            dropped += len(B) - len(kept)
            if kept:
                pairs.append((a, b, A, kept))
        out.append(dict(r, pairs=pairs))
    return out, dropped


def local_null(recs, days, s_max, draws=1000):
    rng = random.Random(0)
    obs = {w: 0 for w in ov.WINDOWS}
    exp = {w: 0.0 for w in ov.WINDOWS}
    totals = []
    for r in recs:
        if r["day"] not in days:
            continue
        hi = r["lo"] + r["span"]
        for a, b, A, B in r["pairs"]:
            A_in = [x for x in A if x["t0"] - x["d"] >= r["lo"] and x["t0"] + 2 * x["d"] <= hi]
            n = ov.window_counts(A_in, [x["t0"] for x in B])
            for w in ov.WINDOWS:
                obs[w] += n[w]
    for _ in range(draws):
        t = {w: 0 for w in ov.WINDOWS}
        for r in recs:
            if r["day"] not in days:
                continue
            hi = r["lo"] + r["span"]
            shifts = {}  # one shift per B role per REC per draw, as in the frozen null (fix from #104 review)
            for a, b, A, B in r["pairs"]:
                A_in = [x for x in A if x["t0"] - x["d"] >= r["lo"] and x["t0"] + 2 * x["d"] <= hi]
                if b not in shifts:
                    shifts[b] = rng.uniform(2, s_max) * rng.choice((-1, 1))
                n = ov.window_counts(A_in, [x["t0"] + shifts[b] for x in B])
                for w in ov.WINDOWS:
                    t[w] += n[w]
        totals.append(t)
    for w in ov.WINDOWS:
        e = sum(t[w] for t in totals) / draws
        p = (1 + sum(abs(t[w] - e) >= abs(obs[w] - e) for t in totals)) / (draws + 1)
        exp[w] = (e, p)
    return obs, exp


def main(path):
    codas, _ = ov.load(path)
    primary, _ = ov.choose_views(codas)
    for name, dev in (("Development", True), ("Later dates", False)):
        views = {d: t for d, t in primary.items() if (d in ov.DEV) == dev}
        recs, _ = ov.build(codas, views)
        clean, dropped = strip(recs)
        print(f"\n### {name}: {dropped} B codas dropped as near-duplicates")
        ov.report(clean, name + ", near-duplicates dropped, rotation null", dropped)
        days = {r["day"] for r in recs}
        for s in (10, 30):
            obs, exp = local_null(clean, days, s)
            line = ", ".join(f"{w} {obs[w]} vs {exp[w][0]:.2f} (O/E {obs[w]/exp[w][0]:.3f}, p={exp[w][1]:.4f})"
                             for w in ov.WINDOWS)
            print(f"Local shift 2-{s} s, near-duplicates dropped: {line}")


if __name__ == "__main__":
    main(sys.argv[1])
