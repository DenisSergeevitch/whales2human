"""T02. Second implementation of the later-date paired-form counts.

Written separately from paired_forms.py on purpose. It rebuilds the eligible
pairs of the six later dates with different code, then compares its counts and
its decisive row pairs with the derived table written by paired_forms.py.
Standard library only.

    python3 -I experiments/paired_forms_recount.py "$D/S01/sperm-whale-dialogues.csv" experiments/paired-forms.csv

It also reports a within-segment permutation null (close labels shuffled inside
each segment), which is a different null from the rotation used in the plan.
"""
import csv
import hashlib
import random
import sys
from collections import defaultdict
from pathlib import Path

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEVELOPMENT = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
               "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}
DRAWS = 20000


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("This recount uses the release in SOURCES.md")
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            clicks = int(row["nClicks"])
            gaps = [float(row[f"ICI{k}"]) for k in range(1, clicks)]
            calls.append({"row": number, "segment": row["REC"], "tag": row["REC"][:6], "role": row["Whale"],
                          "clicks": clicks, "gaps": gaps, "start": float(row["TsTo"]),
                          "end": float(row["TsTo"]) + sum(gaps)})
    return calls


def is_split(call):
    if call["clicks"] != 5:
        return False
    first, second, third, fourth = call["gaps"]
    return (200 <= first * 1000 <= 320 and 200 <= second * 1000 <= 320
            and 100 <= third * 1000 <= 200 and 100 <= fourth * 1000 <= 200
            and first + second >= 1.4 * (third + fourth))


def is_regular(call):
    if call["clicks"] < 5:
        return False
    gaps = call["gaps"][:4]
    return 360 <= sum(gaps) * 1000 <= 600 and max(gaps) <= 1.5 * min(gaps)


def build(calls):
    segments = defaultdict(list)
    for call in calls:
        if call["tag"] not in DEVELOPMENT:
            segments[call["segment"]].append(call)
    pairs = []
    for segment, ordered in segments.items():
        ordered.sort(key=lambda c: (c["start"], c["row"]))
        for index in range(1, len(ordered)):
            earlier, later = ordered[index - 1], ordered[index]
            lag = later["start"] - earlier["start"]
            if earlier["role"] == later["role"] or not 0 < lag <= 1.5:
                continue
            if earlier["clicks"] < 2 or later["clicks"] < 2:
                continue
            previous = {}
            for new in (earlier, later):
                own = [c for c in ordered[:index] if c["role"] == new["role"] and c["start"] < new["start"]]
                if not own or not (own[-1]["end"] < earlier["start"] and own[-1]["start"] >= new["start"] - 16.0):
                    break
                previous[new["role"]] = own[-1]
            if len(previous) != 2:
                continue
            pairs.append({
                "segment": segment, "tag": earlier["tag"], "earlier": earlier, "later": later,
                "lag_ms": lag * 1000, "both": is_split(earlier) and is_split(later),
                "later_split": is_split(later), "previous_later_split": is_split(previous[later["role"]]),
                "previous_earlier_split": is_split(previous[earlier["role"]]),
                "strict": is_regular(previous[earlier["role"]]) and is_regular(previous[later["role"]]),
            })
    return pairs


def same_exchange(one, other):
    def same_call(a, b):
        return a["clicks"] == b["clicks"] and all(abs(x - y) < 0.002 for x, y in zip(a["gaps"], b["gaps"]))

    return abs(one["lag_ms"] - other["lag_ms"]) < 2 and (
        (same_call(one["earlier"], other["earlier"]) and same_call(one["later"], other["later"]))
        or (same_call(one["earlier"], other["later"]) and same_call(one["later"], other["earlier"])))


def permutation_tail(pairs, outcome, seed):
    """Shuffle the close labels inside each segment; keep every outcome where it is."""
    rng = random.Random(seed)
    blocks = defaultdict(list)
    for pair in sorted(pairs, key=lambda p: (p["segment"], p["earlier"]["start"])):
        blocks[pair["segment"]].append(pair)
    close = sum(p["lag_ms"] <= 250 for p in pairs)
    far, total = len(pairs) - close, sum(p[outcome] for p in pairs)
    if not close or not far:
        return float("nan")
    observed = sum(p[outcome] for p in pairs if p["lag_ms"] <= 250)
    at_least = 0
    for _ in range(DRAWS):
        hits = 0
        for block in blocks.values():
            labels = [p["lag_ms"] <= 250 for p in block]
            rng.shuffle(labels)
            hits += sum(label for label, p in zip(labels, block) if p[outcome])
        at_least += (hits / close - (total - hits) / far) >= (observed / close - (total - observed) / far) - 1e-12
    return (1 + at_least) / (DRAWS + 1)


if __name__ == "__main__":
    dialogues, table = Path(sys.argv[1]), Path(sys.argv[2])
    pairs = build(load(dialogues))
    pairs.sort(key=lambda p: (p["tag"][2:5], p["tag"], p["segment"], p["earlier"]["start"]))
    kept = []
    for pair in pairs:
        if not any(k["tag"][2:5] == pair["tag"][2:5] and k["tag"] != pair["tag"] and same_exchange(k, pair) for k in kept):
            kept.append(pair)
    close = [p for p in kept if p["lag_ms"] <= 250]
    far = [p for p in kept if p["lag_ms"] > 250]
    stratum = [p for p in kept if not p["previous_later_split"]]
    stratum_close = [p for p in stratum if p["lag_ms"] <= 250]
    stratum_far = [p for p in stratum if p["lag_ms"] > 250]
    change = [p for p in kept if not p["previous_later_split"] and not p["previous_earlier_split"]]
    print(f"recount: {len(pairs)} eligible pairs, {len(pairs) - len(kept)} duplicate views, {len(kept)} kept")
    print(f"  both split five: close {sum(p['both'] for p in close)}/{len(close)}, far {sum(p['both'] for p in far)}/{len(far)}")
    print(f"  later voice split five: close {sum(p['later_split'] for p in close)}/{len(close)}, "
          f"far {sum(p['later_split'] for p in far)}/{len(far)}")
    print(f"  later voice's previous call not a split five: close {sum(p['later_split'] for p in stratum_close)}/{len(stratum_close)}, "
          f"far {sum(p['later_split'] for p in stratum_far)}/{len(stratum_far)}")
    print(f"  change opportunities {len(change)}, both split five among them {sum(p['both'] for p in change)}; "
          f"strict W03 opportunities {sum(p['strict'] for p in kept)}")
    print("  close both-split rows:", sorted((p["earlier"]["row"], p["later"]["row"]) for p in close if p["both"]))
    print("  far both-split rows:", sorted((p["earlier"]["row"], p["later"]["row"]) for p in far if p["both"]))
    with table.open(newline="", encoding="utf-8") as stream:
        published = sorted((r["segment"], int(r["earlier_row"]), int(r["later_row"]))
                           for r in csv.DictReader(stream) if r["sample"] == "later")
    print("  same pairs as the derived table:", published == sorted((p["segment"], p["earlier"]["row"], p["later"]["row"]) for p in kept))
    for seed in range(4):
        print(f"  permutation tails, seed {seed}: both split five {permutation_tail(kept, 'both', seed):.4f}; "
              f"later voice's previous call not a split five {permutation_tail(stratum, 'later_split', seed):.4f}")
