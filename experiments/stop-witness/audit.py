"""Recount the pending-click tables. Run with python3 -I from anywhere."""

import csv
import hashlib
import re
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PINS = dict(re.findall(r"^([0-9a-f]{64})  (\S+)$", (HERE / "plan.md").read_text(), re.MULTILINE))


# Additional tables consulted after scoring, to check the prose in #3324.
PINS.update(
    {
        "bc71a6b2dc5a780475c9e0426833fe27316144b2c4e6dcfe452ec91147a9a733": "familiar.tsv",
        "6fa154b94547ec3151723e784c28dfa0df77d47787b4845170002962be2bebbe": "examples.tsv",
        "bc64fd04e5d9b3af13af2e1cb56366cd414435537e47ccf9cbac1857465f65de": "early_cases.tsv",
    }
)


def read(name):
    path = (
        HERE.parent / "coda-in-progress/results" / (name + ".tsv")
        if name != "links"
        else HERE.parents[1] / "tools/coda-pairs.csv"
    )
    if PINS.get(hashlib.sha256(path.read_bytes()).hexdigest()) != path.name:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(newline="") as src:
        return list(csv.DictReader(src, delimiter="," if name == "links" else "\t"))


def check_intervals():
    # The earlier example can contain marks from another row (clear=0).
    (pair,) = [
        x
        for x in read("familiar")
        if x["C"] == "3100"
        and x["source"] == "primary"
        and x["panel"] == "entry"
        and x["scope"] == "local"
        and x["clear"] == "0"
    ]
    assert pair["closest"] == "3099"
    examples = {(x["C"], x["panel"]): x for x in read("examples") if x["source"] == "primary"}
    gaps = list(map(Decimal, examples["3100", "entry"]["prior_gaps_ms"].split(",")))
    first = Decimal(examples["3099", "opening"]["actual_interval_ms"])
    later = {x["k"]: Decimal(x["observed"]) for x in read("early_cases") if x["C"] == "3099"}
    # Only interior values of the parent clamp represent uncensored intervals.
    assert all(205 < later[k] < 550 for k in ("2", "3"))
    earlier = [first, later["2"], later["3"]]
    errors = [abs(a - b) for a, b in zip(gaps, earlier, strict=True)]
    assert abs(max(errors) - Decimal(pair["max_error_ms"])) <= Decimal("0.005")
    print(
        "C3100 vs C3099: starts apart (s)",
        pair["recent_s"],
        "max error (ms)",
        pair["max_error_ms"],
        "from rounded intervals (ms)",
        *errors,
    )


def warn(rows):
    return [
        (x["recipient"], x["entry"], x["k"], x["elapsed_ms"])
        for x in rows
        if x["panel"] == "wearer" and x["k"] in ("3", "4")
    ]


def partners():
    edges = defaultdict(list)
    for r in read("links"):
        if r["table"] != "S19A":
            continue
        whole = (
            r["part"] == "0"
            and not r["click_twice"]
            and r["clicks"] == r["other_clicks"] == r["together"]
        )
        for a, b in [("", "other_"), ("other_", "")]:
            edges[r[a + "line"]].append(
                (r[b + "tag"], r[b + "line"], whole, int(r[a + "clicks"]), int(r[b + "clicks"]))
            )
    return edges


def shared(edges, b, a, full):
    return [
        (t, i, j)
        for t, i, x, *_ in edges[b]
        for u, j, y, *_ in edges[a]
        if t == u and i != j and (not full or (x and y))
    ]


def summary(label, data):
    if not data:
        print(label, "no sets")
        return
    groups = defaultdict(list)
    for g, x, y in data:
        groups[g].append(x - y)
    scores = [mean(xs) for xs in groups.values()]
    drop = [mean(scores[:i] + scores[i + 1 :]) for i in range(len(scores)) if len(scores) > 1]
    print(
        label,
        "sets",
        len(data),
        "groups",
        len(groups),
        "stops",
        sum(x for _, x, _ in data),
        "vs",
        sum(y for _, _, y in data),
        "group mean",
        mean(scores),
        "omit",
        (min(drop), max(drop)) if drop else "undefined",
    )


def matches(rows, clean, verified):
    stopped = {(x["case"], x["row"]): 1 - int(x["listed"]) for x in read("risk_sets")}
    history = {x["C"]: set(x["controls"].split(",")) for x in read("prior_matching")}
    panels = defaultdict(list)
    for x in rows:
        c, g, k = x["recipient"], x["group"], x["k"]
        targets = x["controls"].split(",")
        stop = stopped[c, c]
        assert stop == 1 - int(x["more"])
        values = [stopped[c, i] for i in targets]
        assert all(stopped[c, i] in (0, 1) for i in targets)

        def add(key, ys, group=g, ended=stop):
            if ys:
                panels[key].append((group, ended, mean(map(Fraction, ys))))

        add("k" + k, values)
        if k == "2":
            continue
        add("all", values)
        add("sw" + x["tag"], values)
        prior = [v for i, v in zip(targets, values) if i in history[c]]
        add("history", prior)
        if clean[c]:
            add("clean", values)
            add("both", prior)
        if verified[c]:
            add("witness", values)
        if len(values) >= 2:
            add("true", values)
            panels["mock"].append((g, values[0], mean(map(Fraction, values[1:]))))
        if any(v != stop for v in values) or stop:
            print(
                "ending",
                c,
                "entry",
                x["entry"],
                "k",
                k,
                x["tag"],
                stop,
                "vs",
                dict(zip(targets, values)),
                "history",
                prior,
                "clean",
                clean[c],
            )
    for key in [
        "k2",
        "k3",
        "k4",
        "all",
        "history",
        "clean",
        "both",
        "witness",
        "true",
        "mock",
        *sorted(i for i in panels if i.startswith("sw")),
    ]:
        summary(key, panels[key])


def bound(possible, forced, screen, omit=None):
    """Allow every uncorroborated continuation to be a spliced tail."""
    n = sum(x["group"] != omit for x in possible)
    kept = [x for x in forced if x["group"] != omit]
    uncertain = sum(not screen[x["C"]] for x in kept) if screen is not None else 0
    return Fraction(n + uncertain, n + len(kept)) if n or kept else None


def bounds(clean, verified):
    ledger = read("capacity_cases")
    for path in ["direct", "surface"]:
        core = [
            x
            for x in ledger
            if x["data"] == "S19A" and x["path"] == path and x["scope"] == "matched"
        ]
        for floor in [2, 3]:
            rows = [x for x in core if int(x["k"]) >= floor]
            p = [x for x in rows if not x["high"] and x["status"] != "wrong order"]
            f = [x for x in rows if x["status"] == "certain" and Decimal(x["low"]) >= 100]
            print(path, floor, len(rows), "P F rest", len(p), len(f), len(rows) - len(p) - len(f))
            if floor == 3:
                for x in p + f:
                    c = x["C"]
                    print(
                        c,
                        x["group"],
                        x["status"],
                        x["low"],
                        "clean",
                        clean[c],
                        "witness",
                        verified[c],
                    )
            for name, test in [("parent", None), ("clean", clean), ("witness", verified)]:
                omissions = {x["group"]: bound(p, f, test, x["group"]) for x in rows}
                ok = [v for v in omissions.values() if v is not None]
                print(
                    name,
                    bound(p, f, test),
                    "omit",
                    (min(ok), max(ok)) if ok else "-",
                    "undefined",
                    [g for g, v in omissions.items() if v is None],
                )


def run():
    check_intervals()
    rows = [x for x in read("cases") if x["panel"] == "wearer"]
    assert warn(rows) == warn(
        [dict(x, more=1 - int(x["more"]), measure=-1, difference=-1) for x in rows]
    )
    print("unmatched", [(x["tag"], x["recipient"], x["k"]) for x in rows if not x["controls"]])
    matched = [x for x in rows if x["controls"]]
    intact = [x for x in matched if not x["broken"]]
    print("issued", Counter(x["k"] for x in rows), "matched", len(matched), "intact", len(intact))
    flags = {x["C"]: x for x in read("contexts") if x["panel"] == "entry"}
    stereo = {
        x["C"]
        for x in read("stereo")
        if x["panel"] == "entry" and x["scored"] == x["supported"] == "1"
    }
    edges = partners()
    clean, verified = {}, {}
    counts = defaultdict(Counter)
    for x in matched:
        c, b, k = x["recipient"], x["entry"], x["k"]
        r = flags[c]
        assert r["B"] == b
        clean[c] = r["ms2"] == r["shape"] == "0"
        any_pair, whole = [shared(edges, c, b, full) for full in (False, True)]
        verified[c] = bool(whole and clean[c] and r["dual"] == "0")
        counts[k].update(
            {
                "total": 1,
                "paired": int(bool(any_pair)),
                "whole": int(bool(whole)),
                "screened": int(verified[c]),
                "stereo": int(c in stereo),
            }
        )
        if k != "2" and (any_pair or c in stereo):
            print(
                "views",
                c,
                b,
                any_pair,
                "full",
                whole,
                "screened",
                verified[c],
                "stereo",
                c in stereo,
            )
        for tag, line, _, i, j in edges[c]:
            if (i > int(k)) != (j > int(k)):
                print("cross", c, k, i, tag, line, j)
    print(dict(counts))
    matches(intact, clean, verified)
    bounds(clean, verified)


if __name__ == "__main__":
    run()
