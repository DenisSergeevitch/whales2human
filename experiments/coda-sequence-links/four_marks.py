"""Recheck the four-mark review rule and stress it with one more missing row."""
from collections import Counter
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from matching import closest, ordered
import panel

DAYS = ("sw119", "sw090", "sw091")


def ranges(a, b):
    """Five aligned shifts, always omitting the same index on both tags."""
    shifts = list(accumulate((1000 * (x-y) for x, y in zip(a, b, strict=True)),
                             initial=Decimal(0)))
    assert len(shifts) == 5

    def width(v):
        return max(v) - min(v)
    return width(shifts), tuple(width(shifts[:j] + shifts[j+1:]) for j in range(5))


def gates(rows, refs, tag):
    left = [i for i in rows if rows[i].tag == tag+"a"]
    right = [i for i in rows if rows[i].tag == tag+"b"]
    ref = {(i, j) for i, j in refs if i in left and j in right}
    old, wide, four = {}, {}, {}
    c = Counter(n=len(ref))
    for i in left:
        for j in right:
            edge = i, j
            u, v = rows[i], rows[j]
            gap = panel.distance(u, v)
            full, options = ranges(u.gaps, v.gaps)
            best = min(options)
            if gap <= 1:
                old[edge] = gap
            if gap <= 2:
                wide[edge] = gap
            if best <= 1:
                four[edge] = best
            if edge not in ref:
                continue
            c["all5"] += full <= 1
            c["both" if gap <= 1 and best <= 1 else "lost" if gap <= 1
              else "rescued" if best <= 1 else "neither"] += 1
            if gap > 1:
                c["under2"] += gap < 2
                c["atmost2"] += gap <= 2
                allow = [k for k, x in enumerate(options, 1) if x <= 1]
                if allow:
                    c[allow[0] if len(allow) == 1 else "several"] += 1
    assert sum(c[k] for k in (1, 2, 3, 4, 5, "several")) == c["rescued"]
    return dict(old=old, wide=wide, four=four), ref, c


def extra_loss(edges, rivals, first, time):
    """All possible and forced rivals after exactly one additional row loss.

    edges and time are already missing the partner. Preserve both ends
    of the rival under test. Return one witness per rival and outcome.
    """
    possible, forced = {}, {}
    active = {v for e in edges for v in e}
    inactive = set(time)-active
    # A rival outside this shortlist cannot even tie after one more loss.
    candidates = set()
    for e in rivals:
        a, b = e
        before = {(i, j) for i, j in edges if time[i] < time[a] and time[j] < time[b]}
        after = {(i, j) for i, j in edges if time[i] > time[a] and time[j] > time[b]}
        L = ordered(before, time).size + 1 + ordered(after, time).size
        if L >= first.size-1:
            candidates.add(e)
    if candidates:
        # All isolated-row deletions have the same effect.
        for v in sorted(active | ({min(inactive)} if inactive else set())):
            test = {e for e in candidates if v not in e}
            if not test:
                continue
            removed = {e for e in edges if v not in e}
            pick = ordered(removed, time)
            for e in test & pick.possible:
                possible.setdefault(e, (v, pick.size))
            for e in test & pick.forced:
                forced.setdefault(e, (v, pick.size))
    return possible, forced


def substitutions(ref, scores, time, side, second):
    """Query counts except for the original targeted double loss (edge counts)."""
    owner = {e[1-side]: e[side] for e in ref}
    c, examples = Counter(), []
    for e in sorted(ref):
        query, partner = e[side], e[1-side]
        rivals = {z for z in scores if z[side] == query and z != e}
        if not rivals:
            continue
        lost = {z: d for z, d in scores.items() if partner not in z}
        first = ordered(lost, time)
        c["near"] += bool(rivals & closest(lost, side))
        c["may"] += bool(rivals & first.possible)
        c["must"] += bool(rivals & first.forced)
        for z in sorted(rivals):
            alt = z[1-side]
            if alt in owner:
                twice = {p for p in lost if owner[alt] not in p}
                q = ordered(twice, time)
                c["trials"] += 1
                c["pairP"] += z in q.possible
                c["pairF"] += z in q.forced
        if second:
            p, f = extra_loss(set(lost), rivals, first,
                              {v: t for v, t in time.items() if v != partner})
            c["anyP"] += bool(p)
            c["anyF"] += bool(f)
            for z, (removed, size) in sorted(f.items()):
                examples.append((scores[z], first.size, size,
                                 z in first.possible, owner.get(z[1-side]) == removed))
    return c, examples


def compare(rows, refs):
    result = {}
    for tag in DAYS:
        graphs, ref, cross = gates(rows, refs, tag)
        time = {i: r.start for i, r in rows.items() if r.tag[:-1] == tag}
        old = ordered(graphs["old"], time).forced & ref
        tables = {"cross": cross}
        for kind in ("old", "wide", "four", "backwards", "clean"):
            scores = graphs.get(kind, graphs["four"])
            times, roster = time, ref
            if kind == "backwards":
                times = {i: -x if rows[i].tag.endswith("b") else x for i, x in time.items()}
            if kind == "clean":
                times = {i: x for i, x in time.items() if min(rows[i].gaps) >= Decimal(".015")}
                scores = {(i, j): d for (i, j), d in scores.items() if i in times and j in times}
                roster = {(i, j) for i, j in ref if i in times and j in times}
            pick = ordered(scores, times)
            kept = pick.forced & roster
            tables[kind] = Counter(n=len(roster), edges=len(scores), passed=len(scores.keys() & roster),
                                   size=pick.size, refF=len(kept), refP=len(pick.possible & roster),
                                   otherF=len(pick.forced-roster), otherP=len(pick.possible-roster),
                                   gain=len(kept-old), drop=len((old&roster)-kept))
            for side, label in enumerate("AB"):
                c, examples = substitutions(roster, scores, times, side, kind == "four")
                tables[kind, label] = c
                if examples:
                    print(tag, label, "forced after two, one example (ms, sizes after 1/2,",
                          "possible after 1, second was alternative's partner)", *examples[0])
        result[tag] = tables
    assert sum(d["cross"]["n"] for d in result.values()) == 366
    return result


def show(tables):
    cross = ("n", "all5", "both", "lost", "rescued", "neither", "under2", "atmost2", 1, 2, 3, 4, 5, "several")
    whole = "n edges passed size refF refP otherF otherP gain drop".split()
    loss = "near may must trials pairP pairF anyP anyF".split()
    groups = {day: [day] for day in DAYS}
    groups.update(encounter2015=DAYS[1:], total=DAYS)

    def line(name, columns, key, group):
        rows = [tables[d][key] for d in group]
        print(name, *(sum(row[k] for row in rows) for k in columns))
    print("old 1 ms vs four marks", *cross)
    for g, days in groups.items():
        line(g, cross, "cross", days)
    print("intact", *whole)
    for method in ("old", "wide", "four", "backwards", "clean"):
        for g, days in groups.items():
            line(method+"/"+g, whole, method, days)
    print("loss (anyP anyF only for four)", *loss)
    for method in ("old", "wide", "four", "backwards", "clean"):
        for label in "AB":
            for g, days in groups.items():
                line(method+"/"+label+"/"+g, loss if method == "four" else loss[:-2],
                     (method, label), days)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    rows, ref, _, _ = panel.rebuild(Path(sys.argv[1]))
    show(compare(rows, ref))
