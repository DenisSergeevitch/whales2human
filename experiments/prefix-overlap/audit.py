"""T-1626. Apply the screens to fixed scores, with one vote per recording date."""

import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import mean

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from query import days, edges, late, loss, overview, recover, scores, verify

HERE = Path(__file__).resolve().parent

GOAL = F(1, 200)


def certificate(data, keep, lean):
    # Each absolute binary residual is affine in q for fixed y.
    group = Counter()
    for i in keep:
        _, y, *prob = data[i]
        errors = [90 * abs(q - y) for q in prob]
        verify(all(u.denominator == 1 and 0 <= u <= 90 for u in errors), "unexpected error scale")
        group[tuple(map(int, errors))] += 1

    # Canonical table text, including every row. Never trust a printed count alone.
    def term(triple, n):
        row = "⟨" + ", ".join(map(str, triple)) + "⟩"
        return f"List.replicate {n} {row}" if n != 1 else f"[{row}]"

    table = " ++ ".join(term(r, n) for r, n in sorted(group.items()))
    body = lean.split("def data : List Row :=")[1].split("/--")[0]
    verify(" ".join(body.split()) == table, "data differ from the Lean input")
    best = sum(n * (r[0] ** 2 - min(r) ** 2) for r, n in group.items())
    cap = mean(max(F(0), *loss(data[i])) for i in keep)
    verify(best == 971 and cap == F(best, 90**2 * len(keep)) < GOAL, "bound")
    print(f"Absolute errors x90 (base, P, joint): {sorted(group.items())}")
    print(f"Best choices on {len(keep)}: {cap} = {float(cap):.9f}")
    return cap


def leave_groups(data, cases, ids):
    for label, key in (("date", lambda i: days[data[i].tag]), ("REC", lambda i: cases[i]["rec"])):
        groups = defaultdict(set)
        for i in ids:
            groups[key(i)].add(i)
        values = []
        for left in groups.values():
            day = list(scores(data, ids - left))
            values.append((mean(x[5] for x in day), mean(x[5] - x[4] for x in day)))
        print(
            f"Leave one {label} out ({len(groups)}):",
            " ".join(
                f"{name} [{float(min(z)):.9f}, {float(max(z)):.9f}]"
                for name, z in zip(("joint", "added"), zip(*values), strict=True)
            ),
        )


def rounding(db, ids):
    # Twice the uncertainty in ticks: one half of .1 ms per onset and .1 us per gap.
    # This only brackets membership, conditional on the original decisions and scores.
    certain = set()
    possible = set()
    for v in db.execute("select * from pairs where kind in ('pa','ab')"):
        i = v["bid"]
        if i not in ids:
            continue
        a, b = 999 + v["k1"], 999 + v["k2"]
        low = 2 * v["delta"] - a - b
        high = 2 * v["delta"] + a + b
        # The right mark is B itself on A-B edges, so compare its index with 2.
        for group, sign, err in ((certain, 1, high), (possible, -1, low)):
            before_left = 2 * (v["deadline"] - v["t1"]) >= sign * (1001 + a)
            before_right = (
                v["k2"] <= 2 if v["r"] == i else 2 * (v["deadline"] - v["t2"]) >= sign * (1001 + b)
            )
            if before_left and before_right and err <= 40000:
                group.add(i)
    verify(certain <= possible and possible - certain == {3016}, "rounding envelope")
    return certain, possible


def april_checks(data, original, omit, twice, alternate, alternate_drop):
    """All single deletions on 091b, then change just the screen or recorder."""

    def show(name, retained):
        (day,) = scores(data, retained)
        print(f"1 April {name}: n={day[1]} P={float(day[4]):.9f} joint={float(day[5]):.9f}")
        return day[4:]

    verify(len(original) == 37 and sum(data[i].y for i in original) == 2, "April roster")
    verify(data[2824].y == 1 and data[2823].y == 0, "April outcomes")
    single = {i: next(scores(data, original - {i}))[4:] for i in sorted(original)}
    for j, name in enumerate(("P", "joint")):
        failures = [i for i, result in single.items() if result[j] < GOAL]
        verify(failures == [2824], "changed single-deletion result for " + name)
        print(f"1 April {name}, single deletions below .005 ({len(single)} tested): {failures}")
    for i in (2823, 2824):
        show(f"sw091b omit only {i}", original - {i})
    verify(original & omit == {2823, 2824} and not original & twice, "April screen")
    two = show("sw091b require two", original - twice)
    verify(min(two) >= GOAL, "two-match reversal")
    other = {i for i in alternate if data[i].tag == "sw091a"}
    verify(len(other) == 36 and other & alternate_drop == {2679}, "091a screen")
    control, joint = show("sw091a require one", other - alternate_drop)
    verify(control < GOAL <= joint, "091a rules diverge")


def main(path):
    db, cases, data, ids = recover(path)
    print("tag, annotated starts / clicks / REC, scored, scored REC, no scorable B3")
    for tag, n, clicks, nrec in db.execute(
        "select tag,count(*),sum(n),count(distinct rec) from calls group by tag order by tag"
    ):
        kept = [r for r in cases.values() if r["tag"] == tag]
        opportunities = db.execute("select count(*) from ready where tag=?", (tag,)).fetchone()[0]
        print(
            tag,
            n,
            clicks,
            nrec,
            len(kept),
            len({r["rec"] for r in kept}),
            opportunities - len(kept),
        )
    pairs = db.execute("select bid,l,r from edges where kind in ('pa','ab')")
    used = [(left, right) for bid, left, right in pairs if bid in ids]
    print(
        "Edge uses / unique pairs / distinct codas",
        len(used),
        len(set(used)),
        len({i for pair in used for i in pair}),
    )
    hits = edges(db, ids)
    omit = {z["bid"] for z in hits}
    episodes = defaultdict(set)
    for z in hits:
        episodes[z["l"], z["r"]].add(z["bid"])
        print(
            "flag B / edge / left row & click / right row & click / ticks",
            *(z[k] for k in ("bid", "kind", "l", "k1", "r", "k2", "delta")),
        )
    verify(len(episodes) == 3 and len(omit) == 6, "flag count")
    print("Changed forecasts (B,Y,p,P,joint) or flagged")
    for i in sorted(ids):
        r = data[i]
        if r.control != r.joint or i in omit:
            print(i, *r[1:])
    before = overview("Original", data, ids, daily=True)
    after = overview("Omit", data, ids - omit, daily=True)
    fallback = overview("Fall back to p", data, ids, omit, daily=True)
    verify(sum(x[2] for x in before) == 19 and sum(x[2] for x in after) == 18, "miss counts")
    verify(all(x[-1] >= GOAL for x in before), "reference result")
    for view in (after, fallback):
        verify([v[0] for v in view if v[-1] < GOAL] == ["2015-04-01"], "daily result")
    for x, z in zip(after, fallback, strict=True):
        verify(
            x[0] == z[0] and all(x[j] * x[1] == z[j] * z[1] for j in (-2, -1)),
            "fallback arithmetic",
        )
    april = {i for i in ids if data[i].tag == "sw091b"}
    first = april - omit
    cap = certificate(data, first, (HERE / "Bound.lean").read_text())
    print("Ceiling with baseline fallback", cap * len(first) / before[0][1])
    leave_groups(data, cases, ids)
    leave_groups(data, cases, ids - omit)
    for size in range(4):
        for parts in combinations(episodes.values(), size):
            drop = set().union(*parts)
            panel = list(scores(data, ids - drop))
            print("Omit", sorted(drop), "dates passing", sum(q[-1] >= GOAL for q in panel))
    for i in sorted(omit):
        g = next(q for q in scores(data, ids - {i}) if q[0] == days[data[i].tag])
        print("Omit one / date / joint / extra", i, g[0], float(g[-1]), float(g[-1] - g[-2]))
    for k in ("pa", "ab"):
        overview("Only " + k.upper(), data, ids - {z["bid"] for z in hits if z["kind"] == k})
    for cap_marks in [3, 5]:
        overview(
            "First " + str(cap_marks),
            data,
            ids - {z["bid"] for z in hits if z["k1"] <= cap_marks and z["k2"] <= cap_marks},
        )
    # Distinct marks on both rows of the same edge, visible by the same deadline.
    twice = {
        u["bid"]
        for u, v in combinations(hits, 2)
        if (u["bid"], u["kind"]) == (v["bid"], v["kind"])
        and u["k1"] != v["k1"]
        and u["k2"] != v["k2"]
    }
    print("Two matches", sorted(twice))
    overview("Require two", data, ids - twice)
    for group in rounding(db, ids):
        overview("Rounding", data, ids - group)
    for sel in product("ba", repeat=3):
        tags = {*late}
        for tag, letter in zip(("091", "100", "133"), sel, strict=True):
            tags.remove("sw" + tag + "b")
            tags.add("sw" + tag + letter)
        panel = {i for i, z in data.items() if z.tag in tags}
        drop = {z["bid"] for z in edges(db, panel)}
        if "".join(sel) == "abb":
            april_checks(data, april, omit, twice, panel, drop)
        overview("".join(sel) + " original", data, panel)
        overview("".join(sel) + " screened", data, panel - drop)
    # Compare the same *observed* prefixes. Never import a mark from after B2.
    near = edges(db, ids, 550000)
    for tolerance in (1000, 5000, 10000, 20000, 50000):
        marks = [v for v in near if v["delta"] <= tolerance]
        shifts = [
            len({(v["l"], v["r"]) for v in near if abs(v["t1"] + j * 10000 - v["t2"]) <= tolerance})
            for j in range(-50, 51, 5)
            if j
        ]
        print(
            "ticks / unique pairs / forecasts / mean shifted / max shifted",
            tolerance,
            len({(v["l"], v["r"]) for v in marks}),
            len({v["bid"] for v in marks}),
            float(mean(shifts)),
            max(shifts),
        )
    db.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
