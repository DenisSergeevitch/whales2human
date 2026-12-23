"""Post hoc, added after the first scorer run (not in the frozen plan).

1. Exact one-sided p of each informative whale on its own (within-whale null).
2. The W02 sound and movement scores without the three whales with most
   events (FORK, ATWOOD, PINCHY: 34 of 45 events).

    python3 -I experiments/w02_whale_posthoc.py --retag RETAG.csv
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w02_whale as W  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    a = ap.parse_args()
    with (W.HERE / "dive-events.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in ("fast", "descending", "away"):
            r[k] = int(r[k])
    who = W.wearers(a.retag, {r["tag"] for r in rows})
    for r in rows:
        r["whale"] = who[r["tag"]][0]
    by = W.group(rows, "whale")
    print("whale: n, sound hits/expected, exact p alone | movement")
    for w, g in sorted(by.items(), key=lambda x: -len(x[1])):
        if 0 < sum(r["fast"] for r in g) < len(g):
            o, e, p = W.summary(g, {w: g}, "fast")
            mo, me, mp = W.summary(g, {w: g}, "descending")
            print(f"  {w:<8} {len(g):>2}: {o}/{e:.2f} p {p:.3f} | {mo}/{me:.2f} p {mp:.3f}")
    rest = [r for r in rows if r["whale"] not in ("FORK", "ATWOOD", "PINCHY")]
    for lab in ("fast", "descending"):
        o, e, p = W.summary(rest, W.group(rest, "whale"), lab)
        print(f"without FORK, ATWOOD, PINCHY ({len(rest)} events, {len(W.group(rest, 'whale'))} whales) "
              f"{lab}: {o}/{e:.2f} p {p:.3f}")
    print(f"   fast away {sum(r['away'] for r in rest if r['fast'])}/{sum(r['fast'] for r in rest)}, "
          f"slower away {sum(r['away'] for r in rest if not r['fast'])}/{sum(1 - r['fast'] for r in rest)}")


if __name__ == "__main__":
    main()
