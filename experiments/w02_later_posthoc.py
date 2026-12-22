"""POST HOC checks for experiments/w02-later-plan.md, written after the frozen
later-date run returned HELD. They try to break the result; none changes it.

    python3 -I experiments/w02_later_posthoc.py --dialogues D.csv --retag R.csv --tags S06_DIR
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w02_later as w  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    dates = w.tag_dates(a.retag)
    tags = w.LATER_TAGS
    calls = w.load_calls(a.dialogues, set(tags))
    deps = {t: w.load_depth(a.tags, t, False) for t in tags}
    excl = w.duplicates(calls, tags, dates) | w.conflicts(calls)
    ev, _ = w.events(calls, deps, tags, dates, excl)

    print("## P1 leave one date out (frozen verdict rules)")
    for d in sorted({e["date"] for e in ev}):
        rest = [e for e in ev if e["date"] != d]
        fa, fn, sa, sn, c, p, diff = w.summary(rest)
        print(f"  without {d}: {len(rest)} events, fast {fa}/{fn}, slower {sa}/{sn}, correct {c}, "
              f"p {p:.3f} -> {w.verdict(rest)}")

    print("\n## P2 one event per date-excursion cluster: keep the first event of each date")
    first = {}
    for e in ev:
        first.setdefault(e["date"], e)
    x = list(first.values())
    print("  " + ", ".join(f"{e['date']} fast {e['fast']} away {e['away']}" for e in x))

    print("\n## P3 tempo cutoff sensitivity (sound forecast correct / events)")
    for cut in (0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.80):
        c = sum((e["span"] < cut) == bool(e["away"]) for e in ev)
        print(f"  span < {cut:.2f} s: {c}/{len(ev)}")

    print("\n## P4 movement rival: speed threshold sweep (correct / events)")
    for thr in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        c = sum((e["speed"] >= thr) == bool(e["away"]) for e in ev)
        print(f"  speed >= {thr:.1f} m/s: {c}/{len(ev)}")
    print("  sound/movement disagreements at the frozen thresholds:")
    for e in ev:
        if e["fast"] != e["descending"]:
            print(f"    {e['tag']} row {e['dialogue_row']}: span {e['span']:.3f} s, speed {e['speed']:+.2f} m/s, "
                  f"away {e['away']} -> {'sound' if e['fast'] == e['away'] else 'movement'} right")

    print("\n## P5 without the duplicate and click-conflict screens")
    ev0, _ = w.events(calls, deps, tags, dates, set())
    w.show(ev0)
    print(f"  verdict {w.verdict(ev0)}")

    print("\n## P6 development (W02 manifest rows, reproduced) and later dates pooled, descriptive")
    dtags = w.DEV_TAGS
    dcalls = w.load_calls(a.dialogues, set(dtags))
    ddeps = {t: w.load_depth(a.tags, t, True) for t in dtags}
    dexcl = w.duplicates(dcalls, dtags, dates) | w.conflicts(dcalls)
    dev, _ = w.events(dcalls, ddeps, dtags, dates, dexcl)
    w.show(dev + ev)
    nd = [e for e in dev + ev if not e["descending"]]
    fa, fn, sa, sn, c, p, diff = w.summary(nd)
    print(f"  not descending at the call: fast {fa}/{fn} away, slower {sa}/{sn} away (Fisher p {p:.3g})")
    lo = [e for e in dev + ev if e["speed"] < 0.5]
    fa, fn, sa, sn, c, p, diff = w.summary(lo)
    print(f"  speed below 0.5 m/s: fast {fa}/{fn} away, slower {sa}/{sn} away")


if __name__ == "__main__":
    main()
