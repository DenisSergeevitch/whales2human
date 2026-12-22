"""Report pooled bounds and constructed contrasts for the S01 development dates."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from math import log
from pathlib import Path
from statistics import fmean, median
from itertools import chain, combinations, product
from typing import NamedTuple
import json
import runpy
import sys

bound = runpy.run_path(str(Path(__file__).with_name("co_onset_bound.py")))
solve = bound["solve"]
U = 1_000_000
PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
ONE = "106a 114b 119b 061b 078a 085a 090b".split()


class Call(NamedTuple):
    onset: int
    role: str
    end: int
    penultimate: int


def ns(x):
    y = Decimal(x) * 1000 * U
    assert y == int(y)
    return int(y)


def read(data):
    raw = (data / "S01/sperm-whale-dialogues.csv").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Check S01 table revision")
    sections = defaultdict(list)
    for r in DictReader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True):
        name = r["REC"]
        if name[2:6] not in TAGS:
            continue
        onset, remainder = divmod(ns(r["TsTo"]), 1000)
        gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
        assert not remainder and all(g > 0 for g in gaps)

        def end(values):
            return onset + (sum(values) + 999)//1000

        sections[name].append(Call(onset, r["Whale"], end(gaps), end(gaps[:-1])))
    return {k: sorted(v, key=lambda x: x.onset) for k, v in sorted(sections.items())}


def active(part):
    count = Counter(x.role for x in part)
    return {r for r, n in count.items() if n >= 3}


def split(rows):
    fails = Counter()
    result = {}
    for name, calls in rows.items():
        cut = (len(calls)+1)//2
        halves = (calls[:cut], calls[cut:])
        why = "single" if len({x.role for x in calls}) == 1 else None
        for part in halves:
            if why:
                break
            if len(active(part)) < 2:
                why = "few"
            elif part[-1].onset - part[0].onset < 20*U:
                why = "short"
        if why:
            fails[why] += 1
        else:
            result[name] = halves
    assert len(result) == 39 and len(rows) == 153
    assert [fails[k] for k in ("single", "few", "short")] == [60, 49, 5]
    return result


def estimate(part, width, retain_all, last, extra, late):
    keep = active(part)
    v = [x for x in part if retain_all or x.role in keep]
    refine = (width == U//2 and not retain_all and last == "end" and not extra)
    return solve([x.onset for x in v], [getattr(x, last) for x in v],
                 [x.role for x in v], width, extra, refine, late and extra in (5, 6))


def score(row):
    return log((row["C"] + .5) / (float(row["E"]) + .5))


def contrast_checks(rows):
    # The earlier turnover and endpoint hypotheses, always at 0.5 s.
    def one(part, roles, full=False, drop=None, pooled=False):
        selected = [x for x in part if x.role in roles]
        support = part if full else selected
        t = support[0].onset
        length = support[-1].onset - t
        assert length >= 20*U
        keep = [x for i, x in enumerate(selected) if i != drop]
        w = U//2
        arcs = [list(bound["_arcs"](x.onset-t, length)) for x in keep]
        c = num = 0
        for i, x in enumerate(keep):
            for j in range(i):
                if pooled or x.role != keep[j].role:
                    c += x.onset - keep[j].onset <= w
                    if not pooled:
                        num += sum(bound["_area"](a, b, d, e, w)
                                   for a, b in arcs[i] for d, e in arcs[j])
        expected = num / bound["DEN"]
        if pooled:
            expected = len(keep)*(len(keep)-1)/2 * w*(2*length-w) / length**2
        return score(dict(C=c, E=expected))

    out = defaultdict(list)
    for a, b in rows.values():
        u, v = active(a), active(b)
        common = u & v
        out["changed"].append(int(u != v))
        out["complete"].append(one(b, v, True)-one(a, u, True))
        if len(common) >= 2:
            out["common"].append(one(b, common, True)-one(a, common, True))
        last = sum(x.role in v for x in b)-1
        out["outer"].append(one(b, v, drop=last)-one(a, u, drop=0))
        out["pooled"].append(one(b, v, pooled=True)-one(a, u, pooled=True))
    return dict(changed=sum(out.pop("changed")), common_n=len(out["common"]),
                **{name: fmean(v) for name, v in out.items()})


def summary(panel, checks):
    dates = sorted({name[2:5] for name in panel})
    def side(index):
        group = [v[index] for v in panel.values()]
        total = {k: sum(z[k] for z in group)
                 for k in ("n", "forced", "C", "E", "strong", "cap", "whole", "budget")}
        total["floor"] = total["forced"] / total["strong"]
        total["min_k"] = min(z["k"] for z in group)
        total["max_k"] = max(z["k"] for z in group)
        for key in ("low", "high"):
            total[key] = {k: sum(z[key][k] for z in group)
                          for k in ("C", "E", "used", "min3", "all_k")}
        if checks:
            for field, equal in [("only", True), ("omit", False)]:
                ratios = []
                for d in dates:
                    subset = [v[index] for name, v in panel.items()
                              if (name[2:5] == d) == equal]
                    ratios.append(sum(z["forced"] for z in subset)
                                  / sum(z["strong"] for z in subset))
                total[field] = ratios
        return total

    result = dict(recordings=len(panel), early=side(0), late=side(1),
                  contrast=fmean(score(b)-score(a) for a, b in panel.values()))
    if all("plus" in a and "plus" in b for a, b in panel.values()):
        for left, right in (("plus", "minus"), ("minus", "plus")):
            result["swaps_" + left] = dict(
                contrast=fmean(score(b[right])-score(a[left]) for a, b in panel.values()),
                changes=sum(a[left]["changes"] + b[right]["changes"] for a, b in panel.values()))
    if checks:
        result["dates"] = dates
        for rule in ("any", "three"):
            def choices(row):
                values = [score(row)]
                for key in ("low", "high", "from_original", "from_low"):
                    if key in row and (rule == "any" or row[key]["min3"]):
                        values.append(score(row[key]))
                return values
            result[rule] = [
                fmean(late(choices(b))-early(choices(a)) for a, b in panel.values())
                for early, late in ((max, min), (min, max))]
    return result


def duplicate_pairs(rows):
    # Recover the groups in the #1002 discussion without hard-coding REC names.
    def align(xs, ys, shift):
        # Greedily match sorted starts within a fixed symmetric tolerance.
        # Matching the earliest compatible pair maximizes cardinality.
        i = j = 0
        differences = []
        while i < len(xs) and j < len(ys):
            delta = ys[j].onset - xs[i].onset
            if abs(delta-shift) <= U//10:
                differences.append(delta)
                i += 1
                j += 1
            elif delta < shift:
                j += 1
            else:
                i += 1
        return differences

    pairs = []
    for left, right in combinations(sorted(rows), 2):
        if left[:5] != right[:5] or left[5] == right[5]:
            continue
        approx = {"090": -1449700000, "119": -1870160000}.get(left[2:5])
        if approx is None:
            continue
        a, b = [rows[name][0] + rows[name][1] for name in (left, right)]
        deltas = [y.onset-x.onset for x in a for y in b
                  if abs(y.onset-x.onset-approx) <= U//4]
        if not deltas:
            continue
        first = align(a, b, median(deltas))
        if not first:
            continue
        hits = align(a, b, median(first))
        if len(hits)*20 >= max(len(a), len(b))*19:
            pairs.append((left, right))
    assert len(pairs) == 4 and len(set(chain.from_iterable(pairs))) == 8
    return pairs


def single_views(panel, pairs, extra):
    values = defaultdict(list)
    for drop in product(*pairs):
        selected = {name: v for name, v in panel.items() if name not in drop}
        assert len(selected) == 35
        tab = summary(selected, extra == 0)
        values["D"].append(tab["contrast"])
        if not extra:
            values["raised"].append(tab["three"][1])
        for i, key in enumerate(("early", "late")):
            s = tab[key]
            values[key + "_C"].append(s["C"])
            values[key + "_forced"].append(s["forced"])
            values[key + "_floor"].append(s["floor"])
            values[key + "_margin"].append(s["forced"] - s["cap"])
            if extra == 5 and i:
                values["late_refined"].append(s["forced"] - sum(
                    v[1]["refined"] for v in selected.values()))
            if not extra:
                values[key + "_omit"].append(min(s["omit"]))
        suffix = "search" if extra in (5, 6) else "low"
        witnesses = [v[1][suffix] for v in selected.values()]
        values["late_example"].append(sum(z["C"]-z["E"] for z in witnesses))
    return {k: (min(v), max(v)) for k, v in values.items()}


def report(rows, width=500, retain_all=False, last="end", extra=0):
    panel = {r: [estimate(part, width*1000, retain_all, last, extra, i == 1)
                 for i, part in enumerate(halves)]
             for r, halves in rows.items()}
    checks = not (extra or retain_all) and last == "end"
    out = dict(width_ms=width, all_roles=retain_all, last=last, extra=extra,
               pooled=summary(panel, checks))
    if checks:
        view = {r: v for r, v in panel.items() if r[2:6] in ONE}
        out["one_per_date"] = summary(view, False)
    if checks and width == 500:
        out["earlier_checks"] = contrast_checks(rows)
    if not retain_all and last == "end" and width in (500, 1000):
        out["single_views"] = single_views(panel, duplicate_pairs(rows), extra)
    if width == 1000 or extra in (5, 6):
        key = "low" if width == 1000 else "search"
        digest = sha256()
        results = []
        for name, (_, late) in panel.items():
            result = late[key]
            labels = result["labels"]
            assert len(labels) == late["n"] and len(set(labels)) <= late["k"]
            digest.update((name + " " + ",".join(map(str, labels)) + "\n").encode("ascii"))
            results.append(result)
        exact = sum(x["E"] for x in results)
        out["late_witness"] = dict(exact_E=str(exact),
            C=sum(x["C"] for x in results), E=sum(x["E"] for x in results),
            minimum_counts=Counter(x["minimum"] for x in results),
            sha256=digest.hexdigest())
    print(json.dumps(out, default=float, allow_nan=False), flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Pass the data directory and enable assertions")
    rows = split(read(Path(sys.argv[1])))
    for width in (500, 250, 1000):
        report(rows, width)
    report(rows, retain_all=True)
    report(rows, last="penultimate")
    for extra in (1, 2, 3, 4, 5, 6, 8, 12):
        report(rows, extra=extra)
