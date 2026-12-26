"""Independent interval-enumeration check of the private per-tick ledger."""
from bisect import bisect_left, bisect_right
import importlib.util
from itertools import groupby
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True

# Share input pinning and serialization conventions. Derive all observations anew.
SPEC = importlib.util.spec_from_file_location("surface_input", Path(__file__).with_name("score.py"))
source = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(source)


def wet_runs(pressure):
    for wet, samples in groupby(enumerate(pressure), key=lambda item: item[1] >= 10):
        first, last = next(samples), None
        for last in samples:
            pass
        if wet:
            yield first[0], (last if last is not None else first)[0] + 1


def rebuild(tag, lo, hi, raw, fs, marks):
    hi = min(hi, int((len(raw)-1)/fs))
    native_start, native_stop = round(lo * fs), round((hi-1) * fs)
    observed = [float(raw[round(s * fs)]) for s in range(lo, hi)]
    wet = list(wet_runs(observed))
    starts = [a for a, _ in wet]
    returns = [b for _, b in wet]
    completed = [b for a, b in wet if a > 60 and b < len(observed)
                 and any(z >= 200 for z in observed[a:b])]
    deep = {a for a, b in wet if a > 0 and any(z >= 200 for z in observed[a:min(b, a+601)])}
    native_returns = [b + native_start for _, b in wet_runs(raw[native_start:native_stop+1])
                      if b <= native_stop - native_start]
    translated = [(line, onset-lo, dur, (onset-lo)+dur, focal == 0)
                  for line, onset, dur, focal in marks]
    group = source.GROUPS[tag[2:8].replace("_", "-")]
    for current, following in zip(completed, completed[1:] + [len(observed)]):
        for t in range(current+60, min(current+2400, following-1)+1, 10):
            if t < 300 or observed[t-1] >= 10:
                continue
            before = bisect_right(returns, t-1)
            assert before >= 1
            u = returns[before-1]
            prev_native = bisect_right(native_returns, round((lo+t-1)*fs))
            if prev_native:
                v = native_returns[prev_native-1]
                native = [(v-1)/fs-lo, v/fs-lo]
            else:
                native = [None, None]
            chosen = [m for m in translated if 0 <= m[3] < len(observed) and t-61 < m[3] <= t-1]
            chosen.sort(key=lambda m: (m[3], m[0]))
            per_call, by_margin = {}, {}
            for name, delta in source.MARGINS.items():
                low, high = native if name == "native_1s" else (u-1, u)
                states = []
                for _, a, dur, e, _ in chosen:
                    state = "unresolved"
                    if low is not None and 0 <= a and 0 <= dur < math.inf:
                        if a >= high + delta:
                            state = "current"
                        elif e + delta <= low:
                            state = "earlier"
                    states.append(state)
                per_call[name] = states
                if set(states) == {"earlier"}:
                    overall = "earlier"
                elif any(s == "current" for s in states):
                    overall = "current"
                else:
                    overall = "ambiguous" if states else "unlisted"
                by_margin[name] = overall
            crossings = starts[bisect_left(starts, t):bisect_left(starts, t+10)]
            crossings_deep = [a for a in crossings if a in deep]
            yield {
                "group": group, "tag": tag, "lo": lo, "t": lo + t,
                "returned": lo + current, "u": lo + u, "native": native,
                "cross": [lo+a for a in crossings] if t+609 < len(observed) else None,
                "deep": [lo+a for a in crossings_deep] if t+609 < len(observed) else None,
                "calls": [m[0] for m in chosen],
                "exclusive": bool(chosen) and all(m[4] for m in chosen),
                "phase": by_margin, "call_phase": per_call,
            }


def transition_counts(records, event, margin):
    crossing = [r for r in records if r[event] and r["calls"]]
    ids = {(r["tag"], r["lo"], r["returned"]): r["group"] for r in crossing}
    survivors = {(r["tag"], r["lo"], r["returned"]) for r in crossing
                 if r["phase"][margin] != "earlier"}
    lost = ids.keys() - survivors
    groups = sorted({ids[key] for key in lost})
    return len(ids), len(lost), groups, len(lost) >= 2 and len(groups) >= 2


def prefix_checks():
    # Deep return at 130, then a separate shallow excursion at 275–280.
    # At t=300 the old, ambiguous and current cues exercise the boundary.
    raw = [0.] * 1050
    raw[65:130] = [201.] * 65
    raw[275:280] = [12.] * 5
    raw[302:307] = [11.] * 5
    marks = [(1, 239., 0., 0.), (2, 278., 0., 0.), (3, 279., 2., 0.),
             (4, 281., 0., 0.), (5, 298., 1., 0.), (6, 300., 0., 0.)]

    def at(samples, events):
        a = next(r for r in rebuild("sw15_061b", 0, len(samples), samples, 1., events)
                 if r["t"] == 300)
        import numpy as np
        b = next(r for r in source.segment("sw15_061b", 0, len(samples), np.asarray(samples),
                                          1., events) if r["t"] == 300)
        assert a == b, (a, b)
        return a

    case = at(raw, marks)
    assert (case["u"], case["calls"], case["call_phase"]["1hz_1s"]) == (
        280, [2, 3, 4, 5], ["earlier", "unresolved", "current", "current"])
    assert case["cross"] == [302] and not case["deep"]
    for alternative in [at(raw[:300] + [210.] * 750, marks[:5]),
                        at(raw[:301] + [0.] * 749, marks + [(7, 301., 0., 1.)]),
                        at(raw[:640], marks[:5])]:
        for key in case.keys() - {"cross", "deep"}:
            assert alternative[key] == case[key], key


def main(root, output):
    prefix_checks()
    archive, inventory, calls = source.inputs(root)
    scored = [json.loads(row) for row in (output / "ticks.jsonl").read_text().splitlines()]
    observed = {(r["tag"], r["lo"], r["t"]): r for r in scored}
    assert len(observed) == len(scored)
    checked = []
    for tag, (_, path) in sorted(archive.items()):
        raw, fs = source.pressure(path)
        b = source.cuts(tag, inventory[tag])
        for lo, hi in zip(b, b[1:]):
            for row in rebuild(tag, lo, hi, raw, fs, calls["sw" + tag[-4:]]):
                key = row["tag"], row["lo"], row["t"]
                comparator = observed.pop(key, None)
                if row != comparator:
                    differing = [k for k in row if comparator is None or row[k] != comparator[k]]
                    raise ValueError(f"Mismatch for {key}: {differing}")
                checked.append(row)
    assert not observed
    report = json.loads((output / "summary.json").read_text())
    for margin, summaries in report["margins"].items():
        for name, counts in summaries.items():
            subset = checked if name == "all" else [r for r in checked if r["exclusive"]]
            for outcome, label in [("cross", "H_comparison"), ("deep", "D_comparison")]:
                assert transition_counts(subset, outcome, margin) == tuple(
                    counts[label][key] for key in
                    ("parent_periods", "lost_periods", "lost_groups", "material"))
    print(f"Verified {len(checked)} issued keys, all cue phases, and 20 decision summaries.")
    print("Synthetic window edges, native timing, crossing and unchanged prefix also verified.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
