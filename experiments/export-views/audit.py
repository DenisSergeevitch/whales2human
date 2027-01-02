"""Audit cross-export joins or check a local split. Standard library, Python 3.10+."""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
)
TABLES = {"S19A": "R", "dialogues": "D", "DominicaCodas": "C"}


def read(path, sha):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def day(row):
    d, m, y = row["Date"].strip().replace("/", "-").split("-")
    month = {"מרץ": "03", "מאי": "05"}.get(m, m)
    return date(int(y), int(month), int(d)).isoformat()


def tag(row):
    return row["REC"].strip()[:6]


def encounter(d):
    return "2015-03-31" if d == "2015-04-01" else d


def components(graph):
    seen = set()
    for start in graph:
        if start in seen:
            continue
        group, stack = {start}, [start]
        while stack:
            new = graph[stack.pop()] - group
            stack.extend(new)
            group.update(new)
        seen.update(group)
        yield group


def build(tables, rows, pairs, full=False):
    """Link records without ever resolving a duplicate key by deleting a row."""
    local = {key: set() for key in rows if key[0] in tables}
    partial, twice, removed, ambiguous = set(), set(), set(), set()
    for p in pairs:
        t = TABLES[p["table"]]
        if t not in tables:
            continue
        a, b = (t, int(p["line"])), (t, int(p["other_line"]))
        local[a].add(b)
        local[b].add(a)
        if p["part"] == "1":
            partial.update((a, b))
        if p["click_twice"]:
            bad = (t, int(p["click_twice"]))
            twice.add(bad)
            removed.add(bad)
        else:
            removed.add(max(a, b))
    family = {node: i for i, group in enumerate(components(local)) for node in group}
    graph = {k: v.copy() for k, v in local.items()}
    links = defaultdict(set)
    for target in tables[1:]:
        keys = defaultdict(list)
        for (t, n), row in rows.items():
            if t not in ("R", target):
                continue
            if target == "D":
                rec = row["REC"].strip() if full else tag(row)
                key = rec, Decimal(row["TsTo"])
            else:
                key = day(row), int(row["codaNUM2018"])
            keys[key].append((t, n))
        for nodes in keys.values():
            if len(nodes) > len({t for t, n in nodes}):
                ambiguous.update(nodes)
            elif len(nodes) == 2:
                a, b = sorted(nodes, reverse=True)  # R first
                links[a].add(b)
                graph[a].add(b)
                graph[b].add(a)
    for group in components(graph):
        views = {a[1]: links[a] | {a} for a in group
                 if a[0] == "R" and len(links[a]) == len(tables) - 1}
        reasons = []
        for label, flagged in (("partial", partial), ("ambiguous", ambiguous)):
            if flagged & group:
                reasons.append(label)
        tags = [(k[0], tag(rows[k])) for k in group if k[0] != "C"]
        if len(tags) != len(set(tags)):
            reasons.append("repeated_tag")
        if len({day(rows[k]) for k in group if k[0] != "D"}) > 1:
            reasons.append("dates")
        present = {k[0] for k in group}
        if len({family[k] for k in group}) != len(present):
            reasons.append("disconnected")
        survivors = group - removed
        if Counter(t for t, _ in survivors) != Counter(present):
            reasons.append("survivors")
        joint = min(views, key=lambda n: (bool(views[n] & twice), n), default=None)
        yield group, views, reasons, survivors, joint


def flags(row):
    five = int(row["nClicks"]) >= 5
    gaps = [Decimal(row[f"ICI{i}"] or "0") for i in range(1, 5)]
    return (int(Decimal(row["Focal"] or "NaN") == 1), int(five),
            int(five and min(gaps) > 0 and sum(gaps) < Decimal("0.5")), int(not row["Focal"]))


def score(name, groups, rows, cases):
    total, by_day, bounds = Counter(), defaultdict(Counter), Counter()
    for group, views, reasons, survivors, joint in groups:
        total["components"] += 1
        total.update(reasons)
        if not views:
            total["no_view"] += 1
            continue
        if reasons:
            total["excluded_with_view"] += 1
            total.update("with_view_" + x for x in reasons)
            continue
        lost = int(survivors not in views.values())
        complete = int(sum(map(len, views.values())) == len(group))
        multi = int(len(views) > 1)
        if cases:
            print(name, ",".join(map(str, sorted(views))), lost, complete, joint, sep="\t")
            continue
        metrics = dict(clean=1, lost=lost, complete=complete, complete_lost=complete * lost,
                       multi=multi, multi_lost=multi * lost, complete_multi=complete * multi)
        total.update(metrics)
        by_day[day(rows["R", joint])].update(metrics)
        choices = {n: flags(rows["R", n]) for n in views}
        for i, label in enumerate(("focal", "five", "fast", "blank")):
            values = [f[i] for f in choices.values()]
            bounds.update({label + "_lo": min(values), label + "_hi": max(values),
                           label + "_joint": choices[joint][i]})
    if not cases:
        print(name, dict(sorted(total.items())))
        print("bounds", dict(sorted(bounds.items())))
        print("date clean multi lost complete_multi complete_lost single_lost omit_lost omit_clean")
        for d, c in sorted(by_day.items()):
            other = sum((x for k, x in by_day.items() if encounter(k) != encounter(d)), Counter())
            print(d, c["clean"], c["multi"], c["lost"], c["complete_multi"], c["complete_lost"],
                  c["lost"] - c["multi_lost"], other["lost"], other["clean"])


def diagnose(rows, pairs):
    """Post hoc, following posthoc.md. One priority order per date."""
    from itertools import permutations, product
    from fractions import Fraction

    bad = {(TABLES[p["table"]], int(p["click_twice"])) for p in pairs if p["click_twice"]}
    orders, kinds, entries = defaultdict(set), Counter(), []
    for g, views, reasons, survivors, joint in build("RDC", rows, pairs):
        if not views or reasons:
            continue
        d = day(rows["R", joint])
        names = {n: tag(rows["R", n]) for n in views}
        if survivors not in views.values():
            # Recover the tag of C only through its exact R key.
            tags = {(day(rows[k]), int(rows[k]["codaNUM2018"])): tag(rows[k]) for k in g if k[0] == "R"}

            def name(k):
                r = rows[k]
                return tag(r) if k[0] != "C" else tags.get((day(r), int(r["codaNUM2018"])), "?")

            print("lost", d, "R", sorted(names), "common", sorted(names.values()),
                  "retained", sorted((k[0], name(k)) for k in survivors),
                  "earliest", [name(min(k for k in g if k[0] == t)) for t in "RDC"],
                  "twice", sorted((k[0], name(k)) for k in g & bad))
        f = {n: flags(rows["R", n]) for n in views}
        if len(views) > 1:
            orders[d].update(names.values())
            kinds[d, len(views), sum(v[0] for v in f.values()), sum(v[3] for v in f.values())] += 1
        entries.append((d, views, names, f, joint))
    print("day / views / ones / blanks", sorted(kinds.items()))

    def summary(chosen):
        focal = sum(x for x, _, _, _ in chosen)
        denominators = [sum(f == i and five and not blank for f, five, fast, blank in chosen)
                        for i in (0, 1)]
        numerators = [sum(f == i and fast and not blank for f, five, fast, blank in chosen)
                      for i in (0, 1)]
        gap = None
        if all(denominators):
            rates = [Fraction(a, b) for a, b in zip(numerators, denominators)]
            gap = rates[1] - rates[0]
        return focal, gap, list(zip(numerators, denominators))

    days = sorted(orders)
    for mode in ("all", "multi"):
        pool = [row for row in entries if mode == "all" or len(row[1]) > 1]
        print(mode, "joint", summary([f[j] for _, _, _, f, j in pool]))
        for prefer in (False, True):
            policies = []
            for order in product(*(permutations(sorted(orders[d])) for d in days)):
                ranks = dict(zip(days, order))
                chosen = []
                for d, v, names, f, j in pool:
                    if len(v) > 1:
                        j = min(v, key=lambda n: (prefer and bool(v[n] & bad), ranks[d].index(names[n])))
                    chosen.append(f[j])
                policies.append(summary(chosen))
            gaps = [x for x in policies if x[1] is not None]
            print(mode, "prefer unflagged", prefer, "policies", len(policies),
                  "abstain", len(policies) - len(gaps), "ascending", policies[0], "descending", policies[-1])
            print("focal range", min(x[0] for x in policies), max(x[0] for x in policies))
            if gaps:
                gaps.sort(key=lambda x: x[1])
                print("gap range", gaps[0], gaps[-1])


def mapping(rows, pairs):
    """Emit local row locators only. Components with uncertain links stay out."""
    print("group_R_min,R,D,C,joint,lost")
    for g, views, reasons, survivors, joint in build("RDC", rows, pairs):
        if not views or reasons:
            continue
        lost = int(survivors not in views.values())
        for n, v in sorted(views.items()):
            lines = dict(v)
            print(min(views), n, lines["D"], lines["C"], int(n == joint), lost, sep=",")


def guard(rows, pairs, records):
    """Check a proposed assignment of any subset of rows, retaining unassigned bridges."""
    chosen = {}
    for item in records:
        try:
            key = item["table"].strip(), int(item["line"])
            part = item["split"].strip()
        except (AttributeError, KeyError, TypeError, ValueError):
            raise ValueError("expected table,line,split with an integer line") from None
        if not part or key not in rows or key in chosen or None in item:
            raise ValueError("unknown, repeated or malformed assignment")
        chosen[key] = part
    if not chosen:
        raise ValueError("empty assignment")

    days = defaultdict(set)
    for (t, _), row in rows.items():
        if t == "R":
            days[tag(row)].add(day(row))
    buckets, out = defaultdict(set), Counter()
    for group, _, reasons, _, _ in build("RDC", rows, pairs):
        assigned = group & chosen.keys()
        if not assigned:
            continue
        out["assigned"] += len(assigned)
        out["flagged_groups"] += bool(reasons)
        labels = {chosen[k] for k in assigned}
        out["split_groups"] += len(labels) > 1
        dates = set()
        for k in group:
            if k[0] == "D":
                inferred = days[tag(rows[k])]
                if len(inferred) != 1:
                    out["unresolved_dates"] += 1
                dates.update(inferred)
            else:
                dates.add(day(rows[k]))
        if len(dates) != 1:
            out["date_conflicts"] += 1
        for d in dates:
            buckets[encounter(d)].update(labels)
    out["split_encounters"] = sum(len(v) > 1 for v in buckets.values())
    return out


def rejected(result):
    return any(result[k] for k in ("split_groups", "split_encounters", "unresolved_dates", "date_conflicts"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs=3, type=Path, metavar="R-D-C")
    parser.add_argument("--pairs", type=Path,
                        default=Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--cases", action="store_true", help="Private TSV for independent check")
    action.add_argument("--diagnose", action="store_true", help="Post hoc mechanism checks")
    parser.add_argument("--clock", action="store_true", help="Subtract the published D sw133a offset")
    action.add_argument("--views", action="store_true", help="Local three-table mapping, header is line 1")
    action.add_argument("--split", type=Path, help="Check a table,line,split CSV")
    args = parser.parse_args()
    rows = {(t, n): row for t, path, sha in zip("RDC", args.files, HASHES)
            for n, row in enumerate(read(path, sha), 2)}
    pairs = read(args.pairs, HASHES[-1])
    if args.clock:
        for (t, _), row in rows.items():
            if t == "D" and tag(row) == "sw133a":
                row["TsTo"] = str(Decimal(row["TsTo"]) - Decimal("7446.3355"))
    if args.views:
        return mapping(rows, pairs)
    if args.split:
        with args.split.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ["table", "line", "split"]:
                parser.error("expected CSV header table,line,split")
            try:
                result = guard(rows, pairs, reader)
            except ValueError as e:
                parser.error(str(e))
        print(dict(sorted(result.items())))
        if rejected(result):
            raise SystemExit("Split rejected")
        print("No detected conflict. Reuse and missing links are still possible.")
        return
    if args.diagnose:
        return diagnose(rows, pairs)
    for name in ("RD", "RC", "RDC", "RD-full", "RDC-full"):
        groups = build(name.split("-")[0], rows, pairs, name.endswith("-full"))
        score(name, groups, rows, args.cases)


if __name__ == "__main__":
    main()
