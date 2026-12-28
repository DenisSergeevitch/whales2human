"""Recompute all clock anchors after removing rows, then veto without replacement."""
from decimal import Decimal
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path('experiments/coda-sequence-links').resolve()))
import four_marks as source


def accept(edge, forced, time, local):
    a, b = edge
    anchors = forced-{edge}
    if local:
        anchors = sorted(anchors, key=lambda z: (abs(time[z[0]]-time[a]), time[z[0]]))[:3]
    if len(anchors) < 3:
        return False
    centre = median(time[y]-time[x] for x, y in anchors)
    return abs(time[b]-time[a]-centre) <= Decimal('.100')


def losses(edges, ref, time, side, local):
    owner = {e[1-side]: e[side] for e in ref}
    target = forced_target = kept_target = single = vulnerable = kept = 0
    for e in sorted(ref):
        query, partner = e[side], e[1-side]
        rivals = {z for z in edges if z[side] == query and z != e}
        if not rivals:
            continue
        remaining = {z for z in edges if partner not in z}
        first = source.ordered(remaining, time)
        single += bool(first.forced & rivals)
        assert not first.forced & rivals
        targeted = {owner[z[1-side]]: z for z in rivals if z[1-side] in owner}
        target += len(targeted)
        # A compulsory link after one more deletion must already be possible.
        if not rivals & first.possible:
            continue
        released, issued = set(), set()
        for drop in set(time)-{partner, query}:
            after = {z for z in remaining if drop not in z}
            forced = source.ordered(after, time).forced
            for z in forced & rivals:
                assert z in first.possible
                released.add(z)
                passed = accept(z, forced, time, local)
                if passed:
                    issued.add(z)
                if targeted.get(drop) == z:
                    forced_target += 1
                    kept_target += passed
        vulnerable += bool(released)
        kept += bool(issued)
    return target, forced_target, kept_target, single, vulnerable, kept


def main(path, local):
    rows, refs, _, _ = source.panel.rebuild(path)
    passed = True
    print('intact tag references compulsory kept unlisted')
    print('loss tag side target_edges forced kept single_forced vulnerable_queries still_vulnerable')
    for day in source.DAYS:
        graphs, ref, _ = source.gates(rows, refs, day)
        time = {i: r.start for i, r in rows.items() if r.tag[:-1] == day}
        edges = set(graphs['four'])
        forced = source.ordered(edges, time).forced
        accepted = {e for e in forced if accept(e, forced, time, local)}
        print('intact', day, len(ref), len(forced & ref), len(accepted & ref), len(accepted-ref))
        passed &= 20*len(accepted & ref) >= 19*len(forced & ref) and not accepted-ref
        for side in (0, 1):
            values = losses(edges, ref, time, side, local)
            print('loss', day, 'AB'[side], *values)
            passed &= values[-1] == 0
    print('pass', passed)


if __name__ == '__main__':
    main(Path(sys.argv[1]), "--global" not in sys.argv[2:])
