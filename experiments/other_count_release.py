"""Recompute PR #298 before and after the suspected tag-release limits.

Usage: python3 -IB experiments/other_count_release.py S01.csv S19A.csv
Use the original inputs and sibling modules. Write aggregates to stdout.
Keep the CSV line numbers (header = 1) throughout selection and refitting.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import other_count as oc
import other_count_audit as audit
import other_count_frequency as frequency
import other_shape as shape

# In recorder seconds. These are suspected releases, not verified detachments.
# https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47
LIMITS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
          "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
          "sw119a": 33470, "sw119b": 31620}
DEV = set(oc.DAYS) - {"sw103a"}


def screen(path, buffer):
    """Filter primary and alternate tags before assigning disputed credits."""
    if sha256(path.read_bytes()).hexdigest() != oc.S01:
        raise ValueError("Unexpected S01 release")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return screen_rows(csv.DictReader(stream), buffer)


def screen_rows(rows, buffer):
    """None keeps all marks. Otherwise require end strictly before limit minus buffer."""
    selected = {t[:5]: t for t in DEV}
    recs, refs = defaultdict(list), defaultdict(list)
    removed = {t: 0 for t in LIMITS}
    for i, r in enumerate(rows, 2):
        rec, role = r["REC"], int(r["Whale"])
        tag, primary = rec[:6], selected.get(rec[:5])
        if not primary:
            continue
        gaps = tuple(Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
        mark = oc.Mark(i, role, Decimal(r["TsTo"]), gaps)
        if buffer is not None and tag in LIMITS and mark.end >= LIMITS[tag] - buffer:
            removed[tag] += 1
            continue
        if tag == primary:
            recs[rec].append(mark)
        elif role == 1:
            refs[primary, mark.n].append(gaps)
    ordered = []
    for rec in sorted(recs, key=lambda x: (oc.DAYS[x[:6]], x)):
        seq = sorted(recs[rec], key=lambda x: (x.t, x.row))
        disputed = {m.row for m in seq if m.role == 1 and any(
            all(abs(a-b) < Decimal(".002") for a, b in zip(m.gaps, gs))
            for gs in refs[rec[:6], m.n])}
        ordered.append((rec, seq, disputed))
    return ordered, removed


def check_screen():
    """Synthetic boundary, row numbering, alternate tag and unflagged tag checks."""
    def row(tag, start, gap):
        return dict(REC=tag+"001", Whale="1", TsTo=str(start), nClicks="2", ICI1=gap)

    end = LIMITS["sw106a"]
    rows = [row("sw106a", end-1, "1"),          # exactly at the limit
            row("sw106a", end-31, "1"),         # exactly at the buffer
            row("sw106a", end-31, "0.9999999"),
            row("sw106b", LIMITS["sw106b"]-1, "1"),
            row("sw090a", LIMITS["sw090b"], "1")]
    def retained(buffer):
        records, _ = screen_rows(rows, buffer)
        return [([m.row for m in seq], disputed) for _, seq, disputed in records]
    if (retained(None) != [([3, 4, 2], {2, 3, 4}), ([6], set())] or
            retained(0) != [([3, 4], set()), ([6], set())] or
            retained(30) != [([4], set()), ([6], set())]):
        raise AssertionError("Synthetic release screen failed")


def compact(s):
    """No individual examples, source rows, fit objects, or model predictions."""
    fields = ("n", "dates", "recs", "changes", "changed", "equal_date", "pooled",
              "helped", "hurt", "ties", "mean_slope", "positive_days", "verdict",
              "adequate_support")
    return {k: s[k] for k in fields if k in s}


def rates(rows):
    for date in sorted({r["day"] for r in rows}):
        f = Counter(r["b_count"] for r in rows if r["day"] not in (date, oc.EXTRA))
        mode = min(f, key=lambda x: (-f[x], x))
        for r in rows:
            if r["day"] == date:
                r["mode"] = mode
                r["typical"] = ("own" if mode == r["p_count"] else
                                "other" if mode == r["a_count"] else "neither")
    return {label: frequency.describe([r for r in rows if (r["day"] == oc.EXTRA) == extra])
            for label, extra in (("dev", False), ("transfer", True))}


def score(s01, s19a, buffer, original):
    """Rebuild the history for every mode before date splits, forecasts and controls."""
    records, removed = screen(s01, buffer)
    if buffer is None and records != oc.load(s01, oc.S01):
        raise AssertionError("Unscreened records must reproduce the published reader")
    records += oc.load(s19a, oc.S19A)  # sw103a only, no known flag.
    rows, counts = oc.extract(records, 10)
    longer, _ = oc.extract(records, 30)
    older = [r for r in rows if r["d"] is not None]
    dev = [r for r in rows if r["day"] != oc.EXTRA]
    extra = [r for r in rows if r["day"] == oc.EXTRA]
    result = {"omissions": {}}
    for label, sample in (("main", rows), ("window30", longer), ("older", older),
                          ("no_duration", rows)):
        preds, pars, models = oc.forecast(sample, label)
        for key, transfer in ((label, False), (label+"_extra", True)):
            result[key] = oc.report([r for r in preds if (r["day"] == oc.EXTRA) == transfer],
                                    pars, models)
    for date in result["main"]["days"]:
        preds, _, models = oc.forecast([r for r in dev if r["day"] != date], "main")
        result["omissions"][date] = oc.summary(preds, models)

    z, _, _ = shape.extract(records)
    scores, fits = shape.forecast(z)
    main = shape.report([r for r in scores if r["day"] != oc.EXTRA], fits)
    transfer = shape.report([r for r in scores if r["day"] == oc.EXTRA], fits)
    shape_omit = {}
    for date in main["days"]:
        part = [r for r in z if r["day"] not in (date, oc.EXTRA)]
        shape_omit[date] = compact(shape.with_slopes(*shape.forecast(part)))
    influence = audit.influence(dev, extra)
    turns = {r["b"]: (r["p"], r["a"], r["d"]) for r in dev}
    if len(turns) != len(dev):
        raise AssertionError("Repeated focal target")
    prior = turns if original is None else original
    common = turns.keys() & prior.keys()
    totals = sum((Counter(c) for day, c in counts.items() if day != oc.EXTRA), Counter())
    mixture = {}
    samples = {"main": dev, "transfer": extra, "separate": [r for r in dev if r["separate"]]}
    for label, sample in samples.items():
        diag = audit.describe(sample)
        mixture[label] = {"counts": diag["counts"],
                          **{k: {p: v for p, v in diag[k].items() if p not in ("exact", "breakpoints")}
                             for k in ("equal_date", "pooled")}}
    output = dict(
        removed_by_tag=removed, dev_totals=totals, dev_april16=counts.get("2014-04-16", {}),
        removed_targets=len(prior)-len(common), added_targets=len(turns)-len(common),
        changed_history=sum(turns[k] != prior[k] for k in common),
        count_verdict=oc.verdict(result),
        count={k: compact(v) for k, v in result.items() if k != "omissions"},
        count_by_day=result["main"]["days"],
        sign_flip_fraction=result["main"]["flips"]["fraction"],
        guards={g: compact(v) for g, v in result["main"]["guards"].items()},
        omission_gain={day: v["equal_date"]["gain"] for day, v in result["omissions"].items()},
        influence={k: compact(v) for k, v in influence.items()},
        mixture=mixture, frequency=rates(rows),
        shape=compact(main), shape_by_day=main["days"], shape_extra=compact(transfer),
        shape_five=compact(main["five"]), shape_omissions=shape_omit,
        future=compact(main["future"]), future_without_largest=compact(main["future_without_largest"]),
        future_extra=compact(transfer["future"]))
    return output, turns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    check_screen()
    np.seterr(divide="raise", invalid="raise", over="raise")
    base, turns = score(args.s01, args.s19a, None, None)
    if (base["count"]["main"]["n"] != 264 or base["shape"]["n"] != 204 or
        abs(base["count"]["main"]["equal_date"]["gain"] - .00317) > .000005 or
        abs(base["shape"]["equal_date"]["gain"] + .00292) > .000005):
        raise AssertionError("Published control did not reproduce")
    report = {"limits_seconds": LIMITS, "original": base}
    for key, buffer in (("at_limit", 0), ("minus_30s", 30)):
        report[key], retained = score(args.s01, args.s19a, buffer, turns)
        # Verify the affected target locators stated in the paper. These
        # are checked after scoring and never used to choose any rows.
        if turns.keys() - retained.keys() != {3214, 3234, 3236}:
            raise AssertionError("Affected targets disagree with the release note")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
