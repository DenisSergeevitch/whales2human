"""T03. Rescore W01 on the birth encounter under three readings of quick same-layer follow-ups.

Follows endings-rescore-plan.md. Forecast and peers are closing.py's. Times in seconds.
"""
import argparse
import csv
import hashlib
import importlib.util
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

spec = importlib.util.spec_from_file_location("closing", Path(__file__).with_name("closing.py"))
closing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(closing)

TIGHT = .3


def calls(path):
    """closing.calls for the birth encounter, keeping each call's suspect end (next same-label call within 0.3 s) and the next call's clicks."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != closing.HASHES["birth"]:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    parsed = []
    for row in table:
        gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
        while gaps and gaps[-1] == 0:
            gaps.pop()
        start = float(row["TfS"])
        parsed.append((start, start + sum(float(row[f"ICI{i}"]) for i in range(1, 40)), gaps))
    by_label = defaultdict(list)
    for i, row in enumerate(table):
        by_label[row["Recording"], row["SegmentWhale"]].append(i)
    suspect = {}
    for idx in by_label.values():
        idx.sort(key=lambda i: parsed[i][0])
        for a, b in zip(idx, idx[1:]):
            if parsed[b][0] > parsed[a][0] and 0 <= parsed[b][0] - parsed[a][1] < TIGHT:
                suspect[a] = len(parsed[b][2]) + 1
    for i, (_, _, gaps) in enumerate(parsed):
        if len(gaps) < 8 or closing.opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        gaps = [round(x, 7) for x in gaps]
        pace = closing.opening(gaps)
        if pace is not None:
            yield gaps, pace, suspect.get(i)


def score(group, reading):
    if reading == "excluded":
        group = [c for c in group if c[2] is None]
    issued = hits = 0
    observed, reference = [], []
    for g, pace, next_clicks in group:
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
        if k is None:
            continue
        issued += 1
        left = len(g) - k
        if reading == "merged" and next_clicks is not None:
            left += next_clicks
        hit = left <= 2
        hits += hit
        elapsed = sum(g[:k])
        peers = []
        for h, other_pace, _ in group:
            if len(h) < k or max(h[7:k]) >= .100:
                continue
            dt = abs(sum(h[:k]) - elapsed)
            dp = abs(other_pace - pace)
            if dt <= .100 and dp <= .010:
                peers.append((dt + 4 * dp, len(h) - k))
        if peers:
            near = sorted(peers, key=lambda x: x[0])[:3]
            observed.append(hit)
            reference.append(mean(n <= 2 for _, n in near))
    matched, successes, expected = len(observed), sum(observed), sum(reference)
    advantage = (successes - expected) / matched if matched else float("nan")
    print(f"  {reading}: {len(group)} eligible, {hits}/{issued} within two, "
          f"matched {successes}/{matched} vs {expected:.2f} expected, advantage {advantage:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--birth", type=Path, metavar="CSV", required=True)
    group = list(calls(parser.parse_args().birth))
    print(f"birth: {sum(c[2] is not None for c in group)} of {len(group)} eligible calls have a suspect end")
    for reading in ("annotated", "excluded", "merged"):
        score(group, reading)
