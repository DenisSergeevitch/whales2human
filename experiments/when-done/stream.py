"""Remove one form of future knowledge, and check shared training dates."""

from __future__ import annotations
from datetime import date
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stability
import transfer as t

LIMIT = 3 * t.U // 4


def group(clicks):
    rows = []
    for x in sorted(set(clicks)):
        if not rows or x - rows[-1][-1] > LIMIT:
            rows.append([])
        rows[-1].append(x)
    return rows


def ungroup(g, verify):
    rows, flags, waits, why, ctx = g
    new = {}
    checks = 0
    counts = [0, 0, 0, 0]
    for name, tag in ctx.items():
        marked = [r for r in tag["group"] if r["focal"] == 0]
        taps = [s for r in marked for s in r["clicks"]]
        chains = group(taps)
        counts[0] += len(marked)
        counts[1] += len(chains)
        counts[2] += len(taps)
        counts[3] += sum(map(len, chains))
        if verify:
            for w in waits:
                if w["tag"] == name and w["event"]:
                    for d in [0, 10 * t.U]:
                        cut = w["E"] + w["L"] - d
                        short = group(x for x in taps if x < cut)
                        assert t.visible(chains, cut) == t.visible(short, cut)
                        checks += 1
        new[name] = {"group": [dict(focal=0, complete=True, clicks=r) for r in chains]}
    return (rows, flags, waits, why, new), counts, checks


def blocks(dates):
    result = []
    for d in sorted(dates):
        if (
            not result
            or (date.fromisoformat(d) - date.fromisoformat(result[-1][-1])).days > 3
        ):
            result.append([])
        result[-1].append(d)
    return result


def test(bench, data, gaps, transfer):
    cu, may, oc = t.load_forecast(bench, data)
    g, own, _ = cu.cohorts(may, oc, data)
    old = t.inputs(gaps)["S19A"]
    dates = sorted({d for d, r, z in old})
    bank = stability.bank_for(old, dates, None)
    old_stream, n1, _ = ungroup(g["S19A"], False)
    new_stream, n2, cuts = ungroup(g["S04"], True)
    assert cuts == 468
    x, h, _ = t.make(old_stream, own, oc, bank, None)
    y, s, _ = t.make(new_stream, own, oc, bank, None)
    first = stability.compare(y, s, transfer["all"]["weights"])
    new = stability.compare(y, s, stability.fit_models(x, h))
    allblocks = blocks(dates)
    pairs = [v for v in allblocks if len(v) > 1]
    assert len(pairs) == 3
    cross = {}
    for omit in [[], *pairs, ["2015-03-19", "2015-03-26"]]:
        keep = [v for v in g["S19A"][2] if v["date"] not in omit]
        sub = (*g["S19A"][:2], keep, *g["S19A"][3:])
        b = {}
        for day in [None, *dates]:
            drop = set(omit + next((z for z in allblocks if day in z), []))
            b[day] = t.Estimate(s for d, s, z in old if d not in drop)
        x, h, _ = t.make(sub, own, oc, b, None)
        y, s, _ = t.make(g["S04"], own, oc, b, None)
        cross["+".join(omit) or "none"] = {
            "train": len(h),
            "results": stability.compare(y, s, stability.fit_models(x, h)),
        }
        print("done", omit, file=sys.stderr, flush=True)
    return dict(
        training=n1,
        may=n2,
        truncations=cuts,
        changed_only_at_test=first,
        refitted=new,
        blocks=allblocks,
        cross=cross,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for name in ("bench", "data", "gaps", "transfer"):
        cli.add_argument(name, type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            test(a.bench.resolve(), a.data, a.gaps, json.loads(a.transfer.read_text())),
            indent=2,
        )
    )
