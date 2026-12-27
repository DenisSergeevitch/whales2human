"""Fixed-pool deletion diagnostic for #3342. Standard library only."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy

HERE = Path(__file__)
BOTH = "f3545f4f4e94cb29c578615e47481cde7d143c41c287031cf9a210b7205b56d8"
METHODS = ("nearest", "prefix", "confirmed")


def challenge(inputs, both, blind):
    if sha256(both.read_bytes()).hexdigest() != BOTH:
        raise ValueError("Expected #3342 id-centre-pathboth.py")
    module = runpy.run_path(str(both))
    ctx = module["load"](inputs, blind)
    frozen, _ = module["predict"](ctx)
    _, unique = ctx["catalogue"]()
    rows = ctx["rows"]
    targets = {(a, rows[b]["Tag"]): b for a, b in unique}
    assert len(targets) == len(unique) == 455
    dates = defaultdict(list)
    for (a, tag), b in sorted(targets.items()):
        intact = frozen[a, tag]
        day = rows[a]["Date"]
        assert rows[b]["Date"] == day
        if b not in intact["pool"]:
            dates[day].append(None)
            continue
        remaining = intact["residual"].copy()
        del remaining[b]
        after = module["choose"](ctx, a, remaining)
        assert after["pool"] == intact["pool"] - {b}
        for decision in (intact, after):
            assert all(decision[k] is None or decision[k] in decision["pool"] for k in METHODS)
            assert decision["confirmed"] in (None, decision["prefix"])
        dates[day].append((b, intact, after))
    return dates


def counts(cases):
    out = {"eligible": len(cases)}
    for k in METHODS:
        agree = sum(before[k] == b for b, before, _ in cases)
        refuse = sum(before[k] is None for _, before, _ in cases)
        calls = sum(after[k] is not None for _, _, after in cases)
        out.update({k + "_agree": agree, k + "_disagree": len(cases) - agree - refuse,
                    k + "_refuse": refuse, k + "_after": calls, k + "_after_refuse": len(cases) - calls})
    return out


def expected(out):
    n = out["eligible"]
    prefix = n - out["prefix_refuse"]
    keep = n - out["confirmed_refuse"]
    return Fraction(out["prefix_after"] * keep, prefix) if prefix else None


def summarize(dates):
    days = sorted(dates, key=lambda x: datetime.strptime(x, "%d-%m-%Y"))
    scopes = [(d, [d]) for d in days] + [("all", days), ("outside_Mar31", [d for d in days if d != "31-03-2015"])]
    for scope, selected in scopes:
        queries = [x for d in selected for x in dates[d]]
        for subset in ("reachable", "alternatives", "singleton"):
            def include(x):
                return x is not None and (subset == "reachable" or bool(x[2]["pool"]) == (subset == "alternatives"))

            out = counts([x for x in queries if include(x)])
            strata = [[x for x in dates[d] if include(x)] for d in selected]
            terms = [expected(counts(group)) for group in strata if group]
            # Do not impute a retention rate on dates with no intact prefix calls.
            null = "NA" if not terms or None in terms else f"{float(sum(terms)):.6f}"
            yield dict(scope=scope, subset=subset, unique_queries=len(queries),
                       unreachable=queries.count(None), **out, expected_after=null)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    for name in ("both", "blind"):
        parser.add_argument(name, nargs="?", type=Path, default=HERE.with_name(f"id-centre-path{name}.py"))
    data = list(summarize(challenge(**vars(parser.parse_args()))))
    with HERE.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
