"""Aggregate the disjoint initial and repeat sets. No record rows are emitted."""
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeat import run


def matches(a, b):
    return a["ipi"] is not None and b["ipi"] is not None and abs(a["ipi"] - b["ipi"]) < .08


def groups(a):
    high = [x for x in a if x["conf"] == "confident"]
    low = [x for x in a if x["conf"] == "low"]
    valued = [x for x in a if x["ipi"] is not None]
    top = sorted(valued, key=lambda x: -x["snr_db"])[:len(high)]
    return dict(high=high, low=low, snr=top, uniform=valued)


def rates(a, b):
    return {k: mean(matches(x, y) for x in group for y in b) for k, group in groups(a).items()}


def contrasts(rows):
    avg = {k: mean(r[k] for r in rows) for k in rows[0]}
    return dict(avg, high_minus_low=avg["high"]-avg["low"], high_minus_snr=avg["high"]-avg["snr"])


def paired(rows):
    out = contrasts(rows)
    for k in ("low", "snr"):
        out["versus_"+k] = dict(Counter("win" if r["high"] > r[k] else
                                        "loss" if r["high"] < r[k] else "tie" for r in rows))
    return out


def statuses(items):
    return dict(counts=dict(Counter(x["conf"] for x in items)),
                median_snr_db=median(x["snr_db"] for x in items),
                flagged_clicks=sum(x["n_clipped"] for x in items),
                any_clipped=sum(x["n_clipped"] > 0 for x in items))


def coverage(pairs):
    counts = Counter()
    for a, b in pairs:
        for x in a:
            for y in b:
                if x["ipi"] is None:
                    counts["no_initial"] += 1
                elif y["ipi"] is None:
                    counts["no_repeat"] += 1
                elif matches(x, y):
                    counts["within"] += 1
                else:
                    counts["discrepant"] += 1
    return dict(counts, no_initial=counts["no_initial"], no_repeat=counts["no_repeat"],
                attempts=counts.total(), measured=counts["within"]+counts["discrepant"],
                success=counts["within"]/counts.total() if counts else None)


def diagnostics(panel):
    # Post hoc restrictions on whole codas. The original decision stays fixed.
    out = {}
    for key, subset in [
        ("no_flags", [r for r in panel if not r["original"]["n_clipped"]
                      and not any(x["n_clipped"] for x in r["copies"])]),
        ("original_valued", [r for r in panel if r["original"]["ipi"] is not None]),
    ]:
        rows = []
        for r in subset:
            a, b = r["copies"][:16], r["copies"][16:]
            if groups(a)["high"] and groups(a)["low"]:
                rows.append(rates(a, b))
        out[key] = dict(codas=len(subset), mixed=len(rows), rates=contrasts(rows) if rows else None)
    out["copies_after_abstention"] = dict(Counter(
        x["conf"] for r in panel if r["original"]["ipi"] is None for x in r["copies"]))
    return out


def summarize(panel):
    all_pairs = [(r["copies"][:16], r["copies"][16:]) for r in panel]
    mixed = [(r["rec"], a, b) for r, (a, b) in zip(panel, all_pairs)
             if {x["conf"] for x in a} >= {"confident", "low"}]
    counts = Counter(rec for rec, a, b in mixed)
    measurable = [(a, [x for x in b if x["ipi"] is not None]) for _, a, b in mixed]
    measurable = [(a, b) for a, b in measurable if b]
    result = dict(codas=len(panel), chunks=len({r["rec"] for r in panel}),
                  original=statuses([r["original"] for r in panel]),
                  initial=statuses([x for a, b in all_pairs for x in a]),
                  repeat=statuses([x for a, b in all_pairs for x in b]),
                  mixed=len(mixed), mixed_by_chunk=sorted(counts.values()),
                  mixed_with_repeat=len(measurable))
    if len(mixed) < 40 or sum(n >= 5 for n in counts.values()) < 3 or len(measurable) < 30:
        return dict(result, verdict="insufficient coverage")
    rows = [(rec, rates(a, b)) for rec, a, b in mixed]
    primary = paired([r for rec, r in rows])
    deleted = [contrasts([r for rec, r in rows if rec != omit]) for omit in sorted(counts)]
    passed = (primary["high_minus_low"] >= .10 and primary["high_minus_snr"] >= .05
              and all(min(d["high_minus_low"], d["high_minus_snr"]) > 0 for d in deleted))
    pooled = {k: coverage((groups(a)[k], b) for a, b in all_pairs) for k in ("high", "low")}
    return dict(result, full=coverage(all_pairs), pooled=pooled, primary=primary,
                mixed_initial=statuses([x for _, a, b in mixed for x in a]),
                post_hoc=diagnostics(panel),
                measured_only=paired([rates(a, b) for a, b in measurable]),
                omit_chunk=[[d["high_minus_low"], d["high_minus_snr"]] for d in deleted],
                verdict="descriptive support" if passed else "failed")


if __name__ == "__main__":
    panel, exclusions = run(*map(Path, sys.argv[1:]))
    print(json.dumps(dict(summarize(panel), exclusions=exclusions), indent=2, sort_keys=True, allow_nan=False))
