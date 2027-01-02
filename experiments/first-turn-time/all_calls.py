"""Recheck only-before vs the same reference at all listed non-wearer codas."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import verified_source


def flags(tag, width):
    n = tag["n"]
    times = [(a, a+b) for a, b, own, *_ in tag["codas"]
             if not own and tag["start"] <= a+b < n]
    assert sorted(e for a, e in times) == list(tag["calls"])
    after, before, onset, extra, fits, loose = [np.zeros(n, bool) for _ in range(6)]
    fits[:] = loose[:] = True
    for a, e in times:
        end = int(np.floor(e)) + 1
        after[end:end+30] = True
        # All integer s with e-30 <= s < e. Use a separately for onset.
        for arr, ref in [(before, e), (onset, a)]:
            right = max(0, int(np.ceil(ref)))
            arr[max(0, right-30):right] = True
        # If s < e, finishing later than the first click is forbidden.
        stop = int(np.ceil(e))
        fits[max(0, int(np.floor(a-width))+1):stop] = False
        right = int(np.ceil(a-10)) if width == 11 else int(np.floor(a-10))+1
        loose[max(0, right):stop] = False
    for e in tag["unlisted"]:
        start = int(np.floor(e))+1
        if 0 <= start < n:
            extra[start:start+30] = True
    ref = ~(before | after | extra)
    return {"only after": after & ~before, "only before": before & ~after,
            "ten": before & ~after & loose, "full": before & ~after & fits,
            "onset": onset & ~after & fits}, ref


def crosscheck(t, width, L):
    # Independent construction using the parent's exposures and the earliest
    # onset among all calls whose ends are still ahead of each scored second.
    n, ends = t["n"], t["calls"]
    before = L.after(n-1-ends, n, 30)[::-1]
    past = L.after(ends, n, 30)
    calls = sorted((a+b, a) for a, b, own, *_ in t["codas"]
                   if not own and t["start"] <= a+b < n)
    starts = np.array([a for _, a in calls])
    second = np.arange(n)
    next_call = np.searchsorted(ends, second, side="right")
    first = np.minimum.accumulate(np.r_[starts, np.inf][::-1])[::-1][next_call]
    early = second + width <= first
    short = second + 10 < first if width == 11 else second + 10 <= first
    alt = L.after(n-1-starts, n, 30)[::-1]
    return {"only after": past & ~before, "only before": before & ~past,
            "ten": before & ~past & short, "full": before & ~past & early,
            "onset": alt & ~past & early}, ~(before | past | L.after(t["unlisted"], n, 30))


def independent_cells(t, act, exposed, reference):
    risk, event, kind = t["acts"][act]
    for place in np.unique(kind[risk & exposed]):
        select = risk & (kind == place)
        a, b = select & exposed, select & reference & ~exposed
        if b.any():
            yield (t["date"], int(a.sum()), int(b.sum()), int(event[a].sum()),
                   int(event[b].sum()))


def estimate(rows):
    e, u, a, b = np.array([r[1:] for r in rows], float).T
    return brentq(lambda x: np.sum((a+b)*x*e/(u+x*e))-a.sum(), 0, 1e4)


def trace_anchor(tags, act, masks, rates):
    """Trace the same marks across the final two rows, including cell support."""
    changes = Counter()
    lost = []
    for t in tags:
        risk, event, kind = t["acts"][act]
        m, ref = masks[t["tag"]]
        old, new = m["full"] & risk, m["onset"] & risk
        old &= np.isin(kind, np.unique(kind[ref & risk & ~old]))
        new &= np.isin(kind, np.unique(kind[ref & risk & ~new]))
        assert not np.any(old & ~new)
        added = new & ~old
        assert not np.any(added & ~ref)
        matched = np.isin(kind, np.unique(kind[old]))
        changes.update({"extra seconds": int(added.sum()),
                        "previously matched": int((added & matched).sum()),
                        "extra marks": int((added & event).sum()),
                        "previously matched marks": int((added & matched & event).sum())})
        for s in np.flatnonzero(added & event):
            a, b = min((a, b) for a, b, own, *_ in t["codas"]
                       if not own and t["start"] <= a+b < t["n"] and a >= s)
            assert a-s <= 30 < a+b-s
            print("  added", t["date"], "first and last lag %.3f %.3f" % (a-s, a+b-s),
                  "matched before", bool(matched[s]))
        if act == "swims harder":
            fs = rates[t["tag"]]
            for s in np.flatnonzero(m["ten"] & ~m["full"] & event & risk):
                first = min(a for a, b, own, *_ in t["codas"]
                            if not own and t["start"] <= a+b < t["n"] and a+b > s)
                last = (np.ceil((s+10)*fs)-1+int(10*fs)//2)/fs
                lost.append(last >= first)
    for key, count in changes.items():
        print(" ", key, count)
    if lost:
        print("  final sample at or after first click", sum(lost), "of", len(lost))


def run(codas, folder):
    files, parent = verified_source(codas, folder)
    import after_review as ar
    L = parent.L
    tags = L.load(codas, [folder])
    assert {t["tag"] for t in tags} == set(files)
    rates = {name: L.s06.loadmat(file, variable_names=["fs"])["fs"].item()
             for name, file in files.items()}
    assert all(hz == (12.5 if name == "sw16_134a" else 10) for name, hz in rates.items())
    print("tags", len(tags), "non-wearer ends", sum(len(t["calls"]) for t in tags))
    for act, width in [("turns sharply", 11), ("swims harder", 15)]:
        print(act)
        masks = {}
        for t in tags:
            items, ref = flags(t, width)
            compare, reference = crosscheck(t, width, L)
            assert np.array_equal(ref, reference)
            for key in items:
                assert np.array_equal(items[key], compare[key]), (t["tag"], key)
            masks[t["tag"]] = items, ref
        for key in ("only after", "only before", "ten", "full", "onset"):
            rows = ar.cells(tags, act, lambda t: masks[t["tag"]][0][key],
                            lambda t: masks[t["tag"]][1])
            direct = [row for t in tags for row in independent_cells(
                t, act, masks[t["tag"]][0][key], masks[t["tag"]][1])]
            assert sorted(rows) == sorted(direct)
            value = L.ratio(rows)
            assert abs(estimate(direct) - value["est"]) < 1e-8
            days = sorted({row[0] for row in rows if sum(row[3:])})
            assert len(days) == value["dates"]
            drop = [estimate([r for r in rows if r[0] != day]) for day in days]
            print(key, L.show(value), "drop %.3f..%.3f" % (min(drop), max(drop)))
            if key == "full":
                marks = Counter()
                for day, _, _, a, b in rows:
                    marks[day] += int(a)
                print("  events", " ".join(f"{day}={marks[day]}" for day in days))

        trace_anchor(tags, act, masks, rates)


if __name__ == "__main__":
    run(*sys.argv[1:])
