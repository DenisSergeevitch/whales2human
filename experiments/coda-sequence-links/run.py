"""Which links are obligatory, and which substitutions survive missing copies?"""
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matching
import panel


def tally(rows, ref, edges, time, side, verbose=False):
    full = matching.compare(edges, time, side)
    counts = defaultdict(Counter)
    other_side = 1 - side
    owner = {e[other_side]: e[side] for e in ref}
    for method, choice in full.items():
        c = counts[method]
        c["n"] = len(ref)
        c["pass"] = len(set(edges) & ref)
        c["same"] = len(ref & choice.forced)
        c["may"] = len(ref & choice.possible)
        off = choice.forced - ref
        c["other"] = sum(e[side] in owner.values() for e in off)
        c["skip"] = len(ref) - c["same"] - c["other"]
        c["extra"] = len(off)
        c["neither"] = sum(e[side] not in owner.values() and e[other_side] not in owner for e in off)
        c["size"] = choice.size
        c["unique"] = len(choice.forced)
        c["possible"] = len(choice.possible)
    for e in sorted(ref):
        q, truth = e[side], e[other_side]
        rivals = [r for r in edges if r[side] == q and r != e]
        if not rivals:
            # With no remaining edge at this query every rule must abstain.
            continue
        lost = {r: d for r, d in edges.items() if r[other_side] != truth}
        single = matching.compare(lost, time, side)
        for key, result in single.items():
            counts[key]["sub"] += any(r in result.forced for r in rivals)
            counts[key]["maybe"] += any(r in result.possible for r in rivals)
        for r in sorted(rivals):
            alt = r[other_side]
            status = []
            if alt in owner:
                # The other endpoint of this particular rival is also missing.
                reduced = {z: d for z, d in lost.items() if z[side] != owner[alt]}
                double = matching.compare(reduced, time, side)
                for key, result in double.items():
                    counts[key]["twice"] += 1
                    counts[key]["forced2"] += r in result.forced
                    counts[key]["possible2"] += r in result.possible
                status = [code(r, double)]
            if verbose:
                print("alternative", rows[q].tag, f"{panel.distance(*(rows[z] for z in e)):.5f}",
                      f"{edges[r]:.5f}", f"{abs(rows[truth].start - rows[alt].start):.3f}",
                      "same" if rows[truth].section == rows[alt].section else "other",
                      code(r, full), code(r, single), *status)
    for c in counts.values():
        c["skip1"] = c["n"] - c["sub"]
    return counts


def code(edge, choices):
    return "".join("Y" if edge in c.forced else "?" if edge in c.possible else "-"
                   for c in choices.values())


def describe(label, results, methods):
    for method in methods:
        c = results[method]
        print(label, method, *(c[key] for key in COLUMNS))


COLUMNS = ("n", "pass", "same", "other", "skip", "may", "sub", "skip1", "maybe",
           "twice", "forced2", "possible2", "size", "unique", "possible", "extra", "neither")


def scenario(rows, refs, width=1, reverse=False, clean=False):
    print("width", width, "reverse_B", reverse, "drop_short_gaps", clean)
    print("date/query, rule,", " ".join(COLUMNS))
    if clean:
        old = len(rows)
        rows = {i: x for i, x in rows.items() if min(x.gaps) >= D(".015")}
        print("Rows removed by 15 ms screen", old - len(rows))
        refs = {(a, b) for a, b in refs if a in rows and b in rows}
    time = {i: -r.start if reverse and r.tag.endswith("b") else r.start for i, r in rows.items()}
    methods = ("order",) if reverse or clean else ("near", "mutual", "one", "order")
    totals = defaultdict(Counter)
    for tag in ("sw119", "sw090", "sw091"):
        aa = [i for i in rows if rows[i].tag == tag + "a"]
        bb = [i for i in rows if rows[i].tag == tag + "b"]
        ref = {(a, b) for a, b in refs if a in aa}
        assert all(b in bb for a, b in ref)
        edges = {(a, b): d for a in aa for b in bb
                 if (d := panel.distance(rows[a], rows[b])) <= width}
        print(tag, "edges, longest reference subset", len(edges),
              matching.ordered(set(edges) & ref, time).size)
        for side, name in enumerate("AB"):
            scores = tally(rows, ref, edges, time, side, verbose=not (reverse or clean))
            describe(tag + "/" + name, scores, methods)
            for method in methods:
                for group in ("total", "2014" if tag == "sw119" else "2015"):
                    totals[group, name, method].update(scores[method])
    for group in ("2014", "2015", "total"):
        for name in "AB":
            describe(group + "/" + name, {m: totals[group, name, m] for m in methods}, methods)


if __name__ == "__main__":
    rows, ref, original, twin = panel.rebuild(Path(sys.argv[1]))
    panel.baseline(rows, original, twin)
    print("Alternatives: query tag, linked/other ms, apart s, section, present/lost/lost twice")
    print("Order of flags: nearest, mutual, one-to-one, ordered. Y forced, ? optional, - absent.")
    scenario(rows, ref)
    scenario(rows, ref, width=2)
    scenario(rows, ref, reverse=True)
    scenario(rows, ref, clean=True)
