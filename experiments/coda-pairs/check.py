"""How sure is the list of codas that two tags recorded, tools/coda-pairs.csv? Standard library only, some seconds:

  python3 check.py S19A.csv DIALOGUES.csv DOMINICA.csv > check.txt

S19A.csv is dswp-2014-2016-retagged-maor-2025.csv, the two others are sperm-whale-dialogues.csv and DominicaCodas.csv of S01."""

import collections
import contextlib
import io
import itertools
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import coda_pairs

WRONG = [sign * s for s in range(20, 401, 20) for sign in (-1, 1)]  # s


def pulse(r):
    """Time between the pulses inside the clicks, ms, which grows with the whale. The pairing does not use it"""
    v = [x for x in (float(r["row"][f"IPI{k}"] or 0) for k in range(1, 41)) if x > 0]
    return statistics.median(v) if v else None


def near(some):
    d = [abs(pulse(a) - pulse(b)) for a, b in some if pulse(a) and pulse(b)]
    good = sum(x < 0.1 + 1e-9 for x in d)
    return f"{good} of {len(d)}, {good / len(d):.0%}"


again = io.StringIO()
with contextlib.redirect_stdout(again):
    coda_pairs.find(sys.argv[1:])
print("The list is made again as it stands:", again.getvalue() == coda_pairs.LIST.read_text(encoding="utf-8"))
for table, path in zip(("S19A", "dialogues"), sys.argv[1:3], strict=True):
    rows = list(coda_pairs.read(pathlib.Path(path).read_text("utf-8-sig")))
    tags = collections.defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    found, chance = collections.defaultdict(list), collections.Counter()
    for a, b, _, shift, part in coda_pairs.pairs(rows):
        found[a["tag"], b["tag"]].append((a, b, shift, part))
    for wrong in WRONG:
        chance.update((a["tag"], b["tag"]) for a, b, *_ in coda_pairs.pairs(rows, wrong))
    lines = {(a["line"], b["line"]) for some in found.values() for a, b, *_ in some}
    print(f"\n{table}: {len(rows)} rows")
    print("tags        rows       pairs   usual rule finds   usual rule, other codas   with clocks 20 to 400 s wrong   from the clock, ms")
    total, kinds = collections.Counter(), collections.defaultdict(list)
    for one, two in itertools.combinations(sorted(tags), 2):
        if one[:5] == two[:5]:
            same = found[one, two]
            rule = {(a["line"], b["line"]): (a, b) for a in tags[one] for b in tags[two] if coda_pairs.usual(a, b)}
            others = rule.keys() - lines
            at = coda_pairs.clock(tags[one], tags[two]) or (lambda t, one=one, two=two: coda_pairs.CLOCKS.get((one, two), 0))
            off = [1000 * (shift - at(a["clicks"][0])) for a, _, shift, _ in same]
            mean = chance[one, two] / len(WRONG)
            total.update(pairs=len(same), rule=len(rule) - len(others), other=len(others), chance=mean, part=sum(q[3] for q in same))
            print(
                f"{one}/{two[-1]}   {len(tags[one]):4d} {len(tags[two]):4d}   {len(same):5d}   {len(rule) - len(others):16d}   {len(others):23d}   {mean:29.1f}   "
                + (f"{min(off):+.0f} to {max(off):+.0f}" if off else "")
            )
            if table == "S19A":
                total["both wearers"] += sum(a["row"]["Focal"][:1] == b["row"]["Focal"][:1] == "1" for a, b, *_ in same)
                for a, b, _, part in same:
                    kinds["part" if part else "by both" if (a["line"], b["line"]) in rule else "by time only"].append((a, b))
                kinds["by the rule only"] += [rule[k] for k in others]
                kinds["any"] += [(a, b) for a in tags[one] for b in tags[two]] if same else []
    print(
        f"all: {total['pairs']} pairs, {total['part']} of them with a row that holds two codas; the usual rule finds {total['rule']} and pairs {total['other']} others; "
        f"with wrong clocks {total['chance']:.1f}" + (f"; credited to both wearers {total['both wearers']}" if table == "S19A" else "")
    )
    print(f"rows that are another view of a coda in the table: {len(coda_pairs.second(table))}, {len(coda_pairs.second(table)) / len(rows):.1%}")
    twice = [r for r in coda_pairs.listed(table) if r["click_twice"]]
    print(
        f"pairs in which one row has a click twice and the other has not: {len(twice)}, in {sum(r['click_twice'] < max(r['line'], r['other_line']) for r in twice)} of them the first row"
    )
    if table == "S19A":
        print("time between pulses alike within 0.1 ms, which the pairing does not use:")
        for kind in "by both", "by time only", "by the rule only":
            print(f"  pairs found {kind:17s} {near(kinds[kind])}")
        print(f"  any two codas of these tags  {near(kinds['any'])}")
        why = collections.Counter("another number of clicks" if a["n"] != b["n"] else "the same number of clicks" for a, b in kinds["by time only"])
        print("whole pairs that the rule misses have", ", ".join(f"{k} {v}" for k, v in why.most_common()))
some = coda_pairs.listed("DominicaCodas")
print(f"\nDominicaCodas: {len(some)} pairs by the numbers of the codas, the usual rule finds {sum(r['usual_rule'] == '1' for r in some)}")
