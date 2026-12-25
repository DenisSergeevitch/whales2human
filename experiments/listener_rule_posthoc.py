"""Usage: python3 -I experiments/listener_rule_posthoc.py DATA_DIR

Post hoc, written after listener_rule.py was scored; nothing here enters the plan's readings. Imports that scorer and
the addendum's rows unchanged (see them for DATA_DIR; Remote/ is not needed). Prints, for both cues:

(a) row B with each activity cluster as its own stratum, to separate the comparison within a bout, which rows D and the
    remote recordings use, from the listener rule's caller errors;
(b) the D listeners whose own codas are mostly not the wearer's (D-other), the closest match to untagged whales, by the
    rule and with callers from the labels (T1);
(c) approximate z-tests of the remote hazard ratios (#1056, #1068) against the tag rows, with standard errors read off
    the 95% intervals;
(d) ratios of hazard ratios between tag rows, with a paired jackknife: both rows are refitted without each date, because
    they share recordings (added after an internal review, which found the first, unpaired version wrong);
(e) every row again with a stricter duplicate rule: the parents flag a coda logged on two tags only if one copy is
    labelled as the wearer's; here any two codas of the same date and different tags with the same gaps are flagged.
"""

import argparse
import math
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_rule as lr
import listener_rule_addendum as la

# HR and 95% interval on the remote recordings: #1056 at 7001fcca (encounter jackknife), #1068 at c80259ce (profile)
REMOTE = {"shortage": (0.437, 0.230, 0.832), "joining": (1.114, 0.686, 1.764)}
RATIOS = (  # each step from the labelled wearer to the blind rule, then the other whales against the wearer
    ("B within bouts", "B"),
    ("B on D's clusters", "B within bouts"),
    ("D-wearer", "B on D's clusters"),
    ("D-wearer", "B"),
    ("D-other", "B"),
    ("D-other", "D-wearer"),
    ("T1", "D-other"),
    ("T1", "B"),
    ("T1", "B on D's clusters"),
)


def within_bouts(oc, rs, codas, tdate):
    """Row B, one stratum per activity cluster that holds a wearer coda, with the tag's own centre."""
    out = []
    for tag, group in sorted(codas.items()):
        known = [c["ipi"] for c in group if c["wearer"] and c["reliable"]]
        if len(known) < lr.RULE[1]:
            continue
        role = lr.by_label(rs, statistics.median(known))
        coda = {c["row"]["line"]: c for c in group}
        for k, (_, _, members) in enumerate(oc.clusters([c["row"] for c in group])):
            unit = [coda[r["line"]] for r in members]
            if any(c["wearer"] for c in unit):
                out.append(lr.stratum(f"{tag}/{k}", tdate[tag], unit, role))
    return out


def twins(oc, codas, tdate):
    """Lines of codas with the same gaps on two tags of one date, whatever their labels."""
    by_date = defaultdict(list)
    for tag, group in codas.items():
        by_date[tdate[tag]] += [c["row"] for c in group]
    return {
        r["line"]
        for rows in by_date.values()
        for a, b in combinations(rows, 2)
        if a["tag"] != b["tag"] and oc.same_gaps(a, b)
        for r in (a, b)
    }


def log_se(hr, lo, hi):
    return math.log(hr), (math.log(hi) - math.log(lo)) / (2 * 1.96)


def two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2))


def z_test(a, b):
    (x, sx), (y, sy) = log_se(*a), log_se(*b)
    z = (x - y) / math.hypot(sx, sy)
    return z, two_sided(z)


def beta(oc, wj, cue, p, drop=None):
    """The cue's coefficient in one row, optionally without one date."""
    if cue == "shortage":
        return oc.fit_w([x for x in p["C"] if x[0] != drop])[0]
    return wj.fit([x for x in p["J"] if x[0] != drop], wj.FULL)[0]


def paired(oc, wj, cue, a, b):
    """HR ratio a / b, its delete-one-date 95% interval with both rows refitted, and the two-sided p."""
    dates = sorted({x[0] for x in a["C"]} | {x[0] for x in b["C"]})
    full = beta(oc, wj, cue, a) - beta(oc, wj, cue, b)
    left = [beta(oc, wj, cue, a, d) - beta(oc, wj, cue, b, d) for d in dates]
    mean = sum(left) / len(left)
    se = math.sqrt((len(left) - 1) / len(left) * sum((x - mean) ** 2 for x in left))
    return (*lr.limits(full, se), two_sided(full / se))


def fits(oc, wj, p):
    """{cue: ((HR, lower, upper), O, E_own)} with date jackknives."""
    b, lo, hi = oc.jack_w(p["C"])
    onset = lr.limits(wj.fit(p["J"], wj.FULL)[0], wj.jackknife(p["J"])[0])
    return {
        "shortage": ((math.exp(b), lo, hi), oc.observed(p["D"]), oc.e_own(p["D"])),
        "joining": (onset, wj.observed(p["J"]), wj.e_own(p["J"])),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    data = ap.parse_args().data
    oc, wj, rs = lr.modules(data)
    rows, codas = lr.load(data, oc, rs)
    ok, flagged, flagged_j = lr.anchors(oc, wj, data, rows)
    if not ok:
        raise SystemExit("anchors differ")
    tdate = oc.tag_dates(rows)
    la.add_labels(data, oc, codas)
    listeners = lr.strata(oc, rs, codas, tdate)
    listeners["B within bouts"] = within_bouts(oc, rs, codas, tdate)
    listeners["D-other"] = [s for s in listeners["D-all"] if lr.share(s) < F(1, 2)]
    listeners["T1"] = la.tag_rows(oc, rs, codas, tdate)[0]["T1"]
    shown = ("B", "B within bouts", "B on D's clusters", "C", "D-wearer", "D-other", "T1", "D-all")

    def prepare(end_flags, onset_flags):
        prep = {k: lr.prepared(oc, wj, listeners[k], end_flags, onset_flags) for k in shown}
        for p in prep.values():
            p["C"] = oc.compress(p["D"])
        return prep

    prep = prepare(flagged, flagged_j)
    sizes = [len(m) for group in codas.values() for _, _, m in oc.clusters([c["row"] for c in group])]
    print(f"activity clusters: {len(sizes)}, median {statistics.median(sizes)} codas, maximum {max(sizes)}")
    dates = {k: len({date for date, _, _ in p["D"]}) for k, p in prep.items()}
    print("recording dates with events: " + ", ".join(f"{k} {n}" for k, n in dates.items()))
    print("== Post hoc rows (counts)")
    for name in ("B within bouts", "D-other"):
        lr.describe(oc, name, listeners[name], prep[name])
    got = {name: fits(oc, wj, p) for name, p in prep.items()}
    for cue, remote in REMOTE.items():
        print(f"== {cue}: remote recordings HR {remote[0]} ({remote[1]} to {remote[2]})")
        for name in shown:
            hr, O, E = got[name][cue]
            z, p = z_test(remote, hr)
            print(
                f"  {name}: O {O}, E_own {E:.6f}, HR {hr[0]:.6f} (date jackknife {hr[1]:.6f} to {hr[2]:.6f}); "
                f"remote against it z {z:.3f}, two-sided p {p:.3f}"
            )
    print("== Ratios between tag rows (paired date jackknife)")
    for cue in REMOTE:
        for a, b in RATIOS:
            r, lo, hi, p = paired(oc, wj, cue, prep[a], prep[b])
            print(f"  {cue}, {a} / {b}: {r:.3f} ({lo:.3f} to {hi:.3f}), p {p:.3f}")
    print("== Leave one date out, shortage")
    for name in ("D-other", "T1"):
        days = Counter(date for date, _, _ in prep[name]["D"])
        hrs = [math.exp(beta(oc, wj, "shortage", prep[name], d)) for d in days]
        day, n = days.most_common(1)[0]
        print(f"  {name}: HR {min(hrs):.3f} to {max(hrs):.3f}; {n} of {days.total()} starts on {day}")

    both = twins(oc, codas, tdate)
    print("== Stricter duplicate rule: any two codas of one date on two tags with the same gaps")
    print(f"codas flagged {len(both | flagged)}, by the parents' rule {len(flagged)}")
    for name in ("D-wearer", "D-other", "D-all", "T1"):
        own = [r["line"] for s in listeners[name] for r in s["rows"] if r["focal"] == 1]
        print(f"  {name}: own codas {len(own)}, newly flagged {sum(x in both - flagged for x in own)}")
    prep = prepare(flagged | both, flagged_j | both)
    strict = {name: fits(oc, wj, p) for name, p in prep.items()}
    for cue in REMOTE:
        for name in shown:
            hr, O, E = strict[name][cue]
            key = "D" if cue == "shortage" else "J"
            print(
                f"  {cue}, {name}: events {len(prep[name][key])}, O {O}, E_own {E:.6f}, HR {hr[0]:.6f} "
                f"({hr[1]:.6f} to {hr[2]:.6f})"
            )
    for cue, names, limits in (
        ("shortage", ("the rule can make it", "the rule does not make it"), lr.SHORTAGE),
        ("joining", ("the rule hides it", "the rule keeps it"), lr.JOINING),
    ):
        key = "D" if cue == "shortage" else "J"
        table = {k: (len(prep[k][key]), v[cue][2], v[cue][0][0], v[cue][0][1]) for k, v in strict.items()}
        print(f"  the plan's reading with these flags, {cue}: {lr.reading(names, cue, table, *limits)}")


if __name__ == "__main__":
    main()
