"""Post hoc correction for T-104: rotate within activity bouts, not whole recordings.

Some recording units span hours. S01 `sw061b003` spans 6,761 s with a 2,502 s
silence. S19A `sw061b00` merges three S01 recordings over 10,515 s. The frozen
rotation null spreads codas across those silences, so the expected count is
too low and the ratio too high. Here each unit is split into bouts wherever
consecutive coda starts (any role) are more than GAP s apart. The frozen
rotation then runs inside each bout. Everything else is unchanged.

Written after both frozen scores and after reviewers found the long units.

    python3 -I experiments/coda_overlap_bouts.py "$D/S01/sperm-whale-dialogues.csv" \
        "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import coda_overlap as ov  # noqa: E402
import coda_overlap_voices as cv  # noqa: E402


def split_bouts(codas, key, gap):
    """Give each coda a new key: its unit plus the bout number inside it."""
    by = defaultdict(list)
    for c in codas:
        by[c[key]].append(c)
    for unit, cs in by.items():
        cs.sort(key=lambda c: c["t0"])
        k, last = 0, None
        for c in cs:
            if last is not None and c["t0"] - last > gap:
                k += 1
            c[key] = f"{unit}#{k}"
            last = c["t0"]


def s01(path, gap):
    codas, _ = ov.load(path)
    primary, _ = ov.choose_views(codas)
    split_bouts(codas, "rec", gap)
    for name, dev in (("Development", True), ("Later", False)):
        views = {d: t for d, t in primary.items() if (d in ov.DEV) == dev}
        recs, _ = ov.build(codas, views)
        obs, null, _, _ = ov.run(recs, name)
        days = sorted({r["day"] for r in recs})
        out = []
        for w in ov.WINDOWS:
            o, e, p = ov.summarize(obs, null, days, ("wearer", "other"), w)
            out.append(f"{w} {o} vs {e:.2f} ({o / e:.3f}, p={p:.4f})")
        print(f"S01 T-104 frozen rule, bouts split at > {gap} s, {name}: " + ", ".join(out))


def s19a(path, gap):
    rows = cv.load(path)
    cv.classify(rows, 0.10)
    split_bouts(rows, "rec", gap)
    chosen, _ = cv.views(rows)
    recs, _ = cv.build(rows, chosen)
    dev = {d for d in chosen if d in cv.DEV}
    later = {d for d in chosen if d not in cv.DEV and d not in cv.NEW}
    new = {d for d in chosen if d in cv.NEW}
    for keep_name, keep in (("two-voice", cv.TWO), ("ambiguous", cv.AMB), ("steady two-voice", cv.CLEAN)):
        obs, exp, draws = cv.score(recs, keep)
        for label, dates in (("development", dev), ("later", later), ("2016-04-12", new)):
            parts = []
            for w in cv.WINDOWS:
                o, e, r, p = cv.summary(obs, exp, draws, dates, cv.pooled(w))
                parts.append(f"{w} {o} vs {e:.2f} ({r:.3f}, p={p:.4f})")
            lo, hi = cv.boot(obs, exp, dates, cv.pooled("in"))
            print(f"S19A {keep_name} O, bouts > {gap} s, {label}: " + ", ".join(parts)
                  + f"; in date bootstrap {lo:.2f}-{hi:.2f}")


def main(s01_path, s19a_path):
    for gap in (30, 60):
        s01(s01_path, gap)
        s19a(s19a_path, gap)


if __name__ == "__main__":
    main(*sys.argv[1:3])
