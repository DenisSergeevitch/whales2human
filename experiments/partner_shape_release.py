"""T-271. Refit on all development marks and under two suspected release screens.

Pass the S01 and S19A CSV paths in that order. Only aggregate JSON goes to
stdout. The original scorer retains CSV row numbers, counting the header as 1.
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_shape as p
import partner_shape_release_check as ind

# Suspected release times in file seconds, experiments/dive.py lines 38–40 at
# 76e9ce978a61d6973c819677d0dc63fc46076192. See the T-271 sensitivity section.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
         "sw119a": 33470, "sw119b": 31620}
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def keep(mark, margin):
    """Mark.end uses the onset and ALL active ICI fields, not just the first four."""
    flag = FLAGS.get(mark.rec[:6])
    return margin is None or flag is None or mark.end < flag - margin


def extra_date(path):
    """The published coverage check is confined to sw103a, which has no flag."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != S19A:
        raise ValueError("Check S19A version and line endings")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, d in enumerate(csv.DictReader(f), 2):
            if d["Tag"] != "sw103a":
                continue
            role = int(d["Whale"])
            if (not d["REC"].startswith("sw103a") or d["Date"] != "12-04-2016"
                    or (Decimal(d["Focal"]) == 1) != (role == 1)):
                raise ValueError(f"Check S19A assignment at row {i}")
            gaps = tuple(Decimal(d[f"ICI{k}"]) for k in range(1, int(d["nClicks"])))
            groups[d["REC"]].append(p.Mark(i, d["REC"], role, Decimal(d["TsTo"]), gaps))
    counts = dict(marks=0, adjacent=0, both_five=0, timing=0, both_histories=0)
    for group in groups.values():
        seq = sorted(group, key=lambda a: (a.start, a.row))
        counts["marks"] += len(seq)
        times = Counter(a.start for a in seq)
        for i, (a, b) in enumerate(zip(seq, seq[1:])):
            if a.role == 1 or b.role != 1:
                continue
            counts["adjacent"] += 1
            if min(len(a.gaps), len(b.gaps)) < 4:
                continue
            counts["both_five"] += 1
            if times[a.start] != 1 or times[b.start] != 1 or not 0 < b.start - a.five <= 10:
                continue
            counts["timing"] += 1
            last = {m.role: m for m in seq[:i] if 0 < a.start - m.start <= 30}
            if all(t in last and times[last[t].start] == 1 and len(last[t].gaps) >= 4
                   and last[t].five <= a.start for t in (a.role, 1)):
                counts["both_histories"] += 1
    return counts


def compact(scores):
    s = p.summarize(scores)
    return dict(n=s["n"], days=s["days"], **s["dates_mean"])


def diagnostics(rows, scores, marks):
    """Rebuild the post-result checks from partner_shape_audit.py in memory."""
    index = {m.row: m for m in marks}
    loose, _ = p.select(marks, set())
    prior = [r for r in rows if all(index[r[key]].end < index[r["a"]].start
                                    for key in ("a0", "b0", "b1") if r[key])]
    strict = [r for r in prior if r["ended"]]
    reparam = [{**r, "f": r["f"][:-1] + [index[r["a0"]].shape]} for r in rows]
    short = [{**r, "f": r["f"][:5] + [0.] + r["f"][6:]} for r in rows]
    groups = defaultdict(list)
    for r in rows:
        groups[r["rec"], r["role"]].append(r)
    linked = sum(a["a"] == b["a0"] for g in groups.values() if len(g) > 1
                 for a, b in zip(g, g[1:] + g[:1]))
    multi = {r["a"] for g in groups.values() if len(g) > 1 for r in g}
    return dict(
        prior_finished=compact(p.forecast(prior)),
        both_finished=compact(p.forecast(strict)),
        skip_credit_check=compact(p.forecast(loose)),
        substitute_A0=compact(p.forecast(reparam)),
        H_no_A0_lag=compact(p.forecast(short))["H"],
        prior_ends_after_A5={key: sum(index[r[key]].end > index[r["a"]].five
                                     for r in rows if r[key])
                             for key in ("a0", "b0", "b1")},
        rotation_linked=linked,
        rotation_fixed=compact([r for r in scores if r["a"] in multi]),
        singletons_fixed=compact([r for r in scores if r["a"] not in multi]),
    )


def prepare(source, margin):
    """Filter every tag before comparing wearer credits or constructing histories."""
    marks = [m for m in source if keep(m, margin)]
    bad = p.disputed(marks)
    rows, counts = p.select(marks, bad)
    return marks, bad, rows, counts


def evaluate(source, margin):
    marks, bad, rows, counts = prepare(source, margin)
    scores = p.forecast(rows)
    full = p.summarize(scores)
    full["pooled"]["gain"] = full["pooled"]["C"] - full["pooled"]["F"]
    full["positive_dates"] = sum(d["gain"] > p.EPS for d in full["daily"].values())
    full["dates_with_three"] = sum(d["n"] >= 3 for d in full["daily"].values())
    largest = min(full["daily"], key=lambda d: (-full["daily"][d]["n"], d))
    refits = {d: compact(p.forecast([r for r in rows if r["day"] != d]))
              for d in full["daily"]}
    selected = [m for m in marks if m.rec[:6] in p.TAGS]
    result = dict(
        removed_by_tag=dict(Counter(m.rec[:6] for m in source if not keep(m, margin))),
        source_marks=len(marks), selected_marks=len(selected), screened=sum(counts.values()),
        disputed=len(bad), disputed_selected=sum(m.row in bad for m in selected),
        screening=dict(counts), with_b1=sum(r["b1"] is not None for r in rows),
        full=full, largest=largest, refit=refits[largest],
        refit_gain={d: v["gain"] for d, v in refits.items()},
        fixed={k: compact([r for r in scores if r[k]])
               for k in ("two", "lag", "ended", "disjoint")},
        rotation=compact(p.forecast(p.rotate(rows), True)),
        post_hoc=diagnostics(rows, scores, marks),
    )
    # Original row numbers are used for matching only. No raw cases are emitted.
    return result, {(r["a"], r["b"]): r for r in rows}


def crosscheck(source, margin, result, rows):
    """Select using exact rationals and verify the date-weighted MAEs by least squares."""
    marks = [m for m in ind.read_marks(source)
             if margin is None or m.tag not in FLAGS or m.end + margin < FLAGS[m.tag]]
    events = list(ind.select(marks, ind.double_credit(marks), Counter()))
    if len(marks) != result["source_marks"] or {(e.a.id, e.b.id) for e in events} != rows.keys():
        raise ValueError("Independent sample mismatch")
    sizes = Counter((e.a.rec, e.a.role) for e in events)
    groups = [
        ("full", events, result["full"]["dates_mean"]),
        ("refit", [e for e in events if e.a.day != result["largest"]], result["refit"]),
        ("rotation", [e for e in events if sizes[e.a.rec, e.a.role] > 1], result["rotation"]),
    ]
    error = {}
    for name, group, expected in groups:
        days, losses = ind.evaluate(group, rotated=name == "rotation")
        daily = [losses[days == d].mean(axis=0) for d in sorted(set(days))]
        means = sum(daily) / len(daily)
        names = ("repeat", "H", "C", "F", "HX") + (("R",) if name == "rotation" else ())
        error[name] = max(abs(float(x) - expected[k]) for k, x in zip(names, means, strict=True))
        if not error[name] < 1e-12:
            raise ValueError(f"Independent {name} score mismatch")
    return error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path, help="S01 sperm-whale-dialogues.csv")
    parser.add_argument("s19a", type=Path, help="S19A retagged.csv")
    args = parser.parse_args()
    source = p.read(args.s01)
    out = dict(S01_sha256=p.SHA, S19A_sha256=S19A, flags_seconds=FLAGS,
               sw103a_all_scenarios=extra_date(args.s19a))
    base, first = evaluate(source, None)
    base["independent_max_abs_error"] = crosscheck(args.s01, None, base, first)
    out["original"] = base
    for name, margin in (("at_flag", 0), ("before_30s", 30)):
        result, now = evaluate(source, margin)
        common = first.keys() & now.keys()
        result["turns_vs_original"] = dict(
            lost=len(first.keys() - now.keys()), new=len(now.keys() - first.keys()),
            retained=len(common), changed_inputs_or_membership=sum(first[k] != now[k] for k in common))
        result["independent_max_abs_error"] = crosscheck(args.s01, margin, result, now)
        out[name] = result
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
