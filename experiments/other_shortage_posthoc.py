"""Usage: python3 -I experiments/other_shortage_posthoc.py DATA_DIR

Post hoc, written after other_shortage.py was scored and an internal review asked how clean the two identities are;
nothing here enters the verdict. Imports that scorer unchanged (see it for DATA_DIR). Prints the end cue's estimate:

(a) when codas labelled as the wearer's, but with a pulse interval more than 0.10 ms from the wearer's own, are no
    longer cues: a loud companion's coda can carry the wearer's label;
(b) without the voices whose pulse intervals form two or more groups, which are probably several whales under one
    number or misread intervals (groups as in T-1056's listener rule: split at gaps over 0.04 ms, at least 8 codas);
(c) without the date with the most starts, with its interval;

and (d) the 95% interval of the share of codas marked during or within 2 s after the wearer's coda (the scorer's
--marks), with the hazard ratio that such a loss alone would give.
"""

import argparse
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_shortage as osh

GAP, GROUP = F(4, 100), 8
MARKED = ((60, 65), (470, 483))  # other-shortage-checks.md, row 6: close to the wearer's coda, and otherwise


def without(rows, lines):
    """Rows with these codas neither wearer nor voice (they keep their place in activity clusters)."""
    return [dict(r, focal=-1) if r["line"] in lines else r for r in rows]


def groups(values):
    """Number of pulse-interval groups of at least GROUP codas."""
    sizes, last = [], None
    for x in sorted(values):
        if last is None or x - last > GAP:
            sizes.append(0)
        sizes[-1] += 1
        last = x
    return sum(n >= GROUP for n in sizes)


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p + z * z / (2 * n) - half) / d, (p + z * z / (2 * n) + half) / d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    data = ap.parse_args().data
    jc = osh.parent(data)
    rows = jc.load(data, jc.manifest())
    tdate = jc.tag_dates(rows)
    flagged = jc.flag_duplicates(rows, tdate)
    far = osh.cohorts(jc, rows, flagged)["far"]
    primary = osh.prepare(jc, far, tdate, flagged)
    osh.show(jc, "primary, as scored", primary["D"], jc.FULL)

    centre = {t: s for t, (s, _) in jc.signatures(rows, flagged).items() if s is not None}
    wearer = [r for r in rows if r["focal"] == 1 and r["ipi"] is not None and r["tag"] in centre]
    unlike = {r["line"] for r in wearer if abs(r["ipi"] - centre[r["tag"]]) > jc.NEAR}
    print(f"(a) codas labelled as the wearer's {len(wearer)}, more than 0.10 ms from its median interval {len(unlike)}")
    osh.show(jc, "without them as cues", osh.prepare(jc, without(far, unlike), tdate, flagged)["D"], jc.FULL)

    voices = defaultdict(list)
    for r in far:
        if r["focal"] == 0:
            voices[r["voice"]].append(r)
    split = {v for v, rs in voices.items() if groups([r["ipi"] for r in rs]) >= 2}
    starts = Counter(primary["ivs"][i]["voice"] for i, _, _ in primary["risk"])
    top = starts.most_common(2)
    print(
        f"(b) voices with two or more interval groups {len(split)} of {len(voices)}, holding "
        f"{sum(starts[v] for v in split)} of {starts.total()} starts; the two busiest voices: "
        + ", ".join(f"{v[1]} role {v[2]} ({n} starts, {groups([r['ipi'] for r in voices[v]])} groups)" for v, n in top)
    )
    lines = {r["line"] for v in split for r in voices[v]}
    osh.show(jc, "without those voices", osh.prepare(jc, without(far, lines), tdate, flagged)["D"], jc.FULL)

    day, n = Counter(d for d, _, _ in primary["D"]).most_common(1)[0]
    print(f"(c) {n} of {len(primary['D'])} starts are on {day}")
    osh.show(jc, f"without {day}", [x for x in primary["D"] if x[0] != day], jc.FULL)

    (k, m), (k0, m0) = MARKED
    lo, hi = wilson(k, m)
    base = k0 / m0
    print(
        f"(d) marked close to the wearer's coda {k} of {m} = {k / m:.3f} (Wilson 95% {lo:.3f} to {hi:.3f}), otherwise "
        f"{base:.3f}; such a loss alone would give HR {k / m / base:.3f} ({lo / base:.3f} to {hi / base:.3f})"
    )


if __name__ == "__main__":
    main()
