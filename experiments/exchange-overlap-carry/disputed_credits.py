"""POST HOC, 26 December 2026, after the result and a second review. Not planned.

Nine codas in sw140a clips 15 and 16 are credited to the wearer of sw140a AND, on
the overlapping views sw140b 19 and 21, to the wearer of sw140b. The plan did not
exclude them, although the repository asks for it. What does the planned May
score become without them?

The rows are read from the saved output of T-1806 (experiments/after-overlap/
check-notes-output.txt), which compared both views. This script does not read
sw140b 19 and 21 itself: they are not among the launch worksheets. It checks that
every listed row is credited to the sw140a wearer here, and that there are 3 and
6, the counts printed separately in experiments/reply-gap-audio-checks.md.

usage: python3 -I disputed_credits.py --data DIR --result result.json --out FILE
"""
import argparse
import itertools
import json
import os
import re
import sys

import numpy as np
import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score  # noqa: E402
import timing_split as ts  # noqa: E402

LISTING = os.path.join(HERE, "..", "after-overlap", "check-notes-output.txt")


def listed_rows():
    """{clip: sheet rows, header counted as row 1}, from T-1806's saved output."""
    with open(LISTING) as f:
        line = [x for x in f if "credited to both wearers:" in x][0]
    tail = line.split("credited to both wearers:")[1]
    return {m[0]: [int(n) for n in m[1].split()]
            for m in re.findall(r"(sw\w+_Coda_\d+) rows ([\d ]+)", tail)}


def find(data, units, rows):
    """The coda objects behind the listed rows."""
    out = {}
    for clip, numbers in rows.items():
        sh = xlrd.open_workbook(os.path.join(data, "S04", clip + ".xls")).sheet_by_name("Sheet1")
        for n in numbers:
            r = sh.row_values(n - 1)
            assert float(r[1]) == 1.0, (clip, n)
            first = min(float(x) for x in r[4:] if x not in ("", None))
            hit = [c for c in units[clip] if c["s"] == first and c["voice"] == "1"]
            assert len(hit) == 1, (clip, n)
            out[clip, n] = hit[0]
    return out


def reading(mod, rows):
    """The planned score and rule on another set of May changes."""
    d = mod.gains(rows)
    g = np.array([r["group"] for r in rows])
    ci = ts.cluster_ci(d, [r["unit"] for r in rows])
    by = {i: float(d[g == i].mean()) for i in sorted(set(g))}
    y = sum(r["y"] for r in rows)
    if len(rows) < 40 or y < 10 or len(rows) - y < 10:
        v = "INSUFFICIENT"
    elif d.mean() <= 0 or ci[1] < 0:
        v = "FAILED"
    elif ci[0] > 0 and min(by.values()) > 0:
        v = "HELD if the shuffle condition is met"
    else:
        v = "UNDECIDED"
    return dict(n=len(rows), overlaps=y, gain=float(d.mean()), ci_clips=ci,
                by_date=by, planned_rule_reads=v)


def wearer_twins(units):
    """S01 codas credited to Whale 1, the wearer, on two tags of one date: equal
    count, every gap within 2 ms. Both copies."""
    seen = {}
    for u in units:
        for c in units[u]:
            if c["voice"] == "1":
                seen.setdefault((u[2:5], len(c["clicks"])), []).append(
                    (u[:6], np.diff(c["clicks"]), c))
    return {id(c) for q in seen.values() for t, g, c in q
            if any(t2 != t and np.all(np.abs(g2 - g) < 0.002) for t2, g2, _ in q)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sets = ts.load(a.data)
    s04, date = sets["may"]
    dev = ts.build(*sets["dev"])
    mod = ts.Model(dev, ts.BASE)
    may = ts.build(s04, date)
    ref = json.load(open(a.result))["primary"]["may"]
    assert len(may) == ref["n"] and abs(mod.gains(may).mean() - ref["gain"]) < 1e-9

    rows = listed_rows()
    assert {k: len(v) for k, v in rows.items()} == {"sw140a_Coda_15": 3, "sw140a_Coda_16": 6}
    codas = find(a.data, s04, rows)
    bad = {id(c) for c in codas.values()}
    clips = sorted(rows)

    def touching(r, n):
        """n = 2: the scored pair, 4: with the cue pair, 7: every coda used."""
        return any(id(c) in bad for c in r["used"][:n])

    cut = {u: [c for c in cs if id(c) not in bad] for u, cs in s04.items()}
    gains = mod.gains(may)
    res = dict(
        note="POST HOC, after result.json and a second review",
        listed_rows=rows,
        changes_in_the_two_clips=[
            dict(clip=r["unit"], A_starts=float(r["pair"][0]["s"]), cue=r["x"], overlap=r["y"],
                 gain=float(g),
                 disputed_in_pair=touching(r, 2),
                 disputed_in_pair_or_cue=touching(r, 4), disputed_in_any_coda_used=touching(r, 7))
            for r, g in zip(may, gains) if r["unit"] in clips],
        disputed_rows_end=dict((c, max(float(q["e"]) for (cc, _), q in codas.items() if cc == c))
                               for c in clips),
        may={
            "as_scored": reading(mod, may),
            "changes_that_use_a_disputed_coda_dropped":
                reading(mod, [r for r in may if not touching(r, 7)]),
            "disputed_rows_deleted_before_building": reading(mod, ts.build(cut, date)),
            "without_clip_15": reading(mod, [r for r in may if r["unit"] != clips[0]]),
            "without_clip_16": reading(mod, [r for r in may if r["unit"] != clips[1]]),
            "without_both_clips": reading(mod, [r for r in may if r["unit"] not in clips])})

    # Each disputed coda may be the other wearer's. Give any subset of the nine
    # to the other voice and rebuild both clips: 2 ** 9 readings.
    keep = [r for r in may if r["unit"] not in clips]
    base = mod.gains(keep).sum()
    parts = []
    for clip in clips:
        mine = [codas[k] for k in sorted(codas) if k[0] == clip]
        part = []
        for flip in itertools.product((False, True), repeat=len(mine)):
            swap = {id(c) for c, f in zip(mine, flip) if f}
            new = [dict(c, voice="0") if id(c) in swap else c for c in s04[clip]]
            ev = ts.build({clip: new}, date)
            part.append((len(ev), float(mod.gains(ev).sum()) if ev else 0.0))
        parts.append(part)
    every = [(len(keep) + n + m, (base + g + h) / (len(keep) + n + m))
             for n, g in parts[0] for m, h in parts[1]]
    res["any_disputed_coda_given_to_the_other_voice"] = dict(
        readings=len(every), gain_min=min(g for _, g in every), gain_max=max(g for _, g in every),
        gain_above_zero=int(sum(g > 0 for _, g in every)),
        changes_min=min(n for n, _ in every), changes_max=max(n for n, _ in every))

    twins = wearer_twins(sets["dev"][0])
    clean = [r for r in dev if not any(id(c) in twins for c in r["used"])]
    other = ts.Model(clean, ts.BASE)
    res["fit_without_changes_that_use_a_coda_credited_to_two_S01_wearers"] = dict(
        codas=len(twins), n_dev=len(clean), cue_weight=float(other.wF[-1]),
        may_as_scored=reading(other, may),
        may_disputed_dropped=reading(other, [r for r in may if not touching(r, 7)]),
        may_without_both_clips=reading(other, keep))
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    for k, r in res["may"].items():
        print("%-44s %d changes, gain %+.4f (%+.3f to %+.3f) %s"
              % (k, r["n"], r["gain"], r["ci_clips"][0], r["ci_clips"][1], r["planned_rule_reads"]))
    print(json.dumps(res["any_disputed_coda_given_to_the_other_voice"]))


if __name__ == "__main__":
    main()
