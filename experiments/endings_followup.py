"""T03. After a W01 forecast, how soon does the same whale resume?

Follows endings-followup-plan.md. Forecast, duplicate removal and peers are
closing.py's, on the Dominica development dates. All times are in seconds.
"""
import argparse
import csv
import hashlib
import importlib.util
from collections import defaultdict
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median

spec = importlib.util.spec_from_file_location("closing", Path(__file__).with_name("closing.py"))
closing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(closing)

WINDOWS = (.3, .5)


def rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != closing.HASHES["dominica"]:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def follow_ups(table):
    """Seconds from each call's last click to the next start by the same label in its file."""
    starts = defaultdict(list)
    for row in table:
        starts[row["REC"], row["Whale"]].append(float(row["TsTo"]))
    out = []
    for row in table:
        n = int(row["nClicks"])
        start = float(row["TsTo"])
        end = start + sum(float(row[f"ICI{i}"]) for i in range(1, n))
        later = [s for s in starts[row["REC"], row["Whale"]] if s > start]
        out.append(min(later) - end if later else None)
    return out


def calls(table, follow):
    """closing.calls for Dominica, keeping each call's follow-up interval."""
    seen = defaultdict(list)
    for row, after in zip(table, follow):
        tag = row["REC"][:6]
        if tag not in closing.DATES or int(row["nClicks"]) < 9:
            continue
        day = closing.DATES[tag]
        gaps = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
        times = [float(row["TsTo"]) + t for t in accumulate(gaps, initial=0)]
        gaps = [b - a for a, b in pairwise(times)]
        previous = seen[day, len(gaps)]
        if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
               for other, old in previous):
            continue
        previous.append((tag, gaps))
        if closing.opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        gaps = [round(x, 7) for x in gaps]
        pace = closing.opening(gaps)
        if pace is not None:
            yield day, gaps, pace, after


def score(path):
    table = rows(path)
    by_day = defaultdict(list)
    for day, gaps, pace, after in calls(table, follow_ups(table)):
        by_day[day].append((gaps, pace, after))
    eligible = sum(map(len, by_day.values()))
    issued = hits = matched = 0
    covered = covered_hits = 0
    forecast_after, peer_after = [], []
    cases = {w: [] for w in WINDOWS}  # (day, early, expected) per matched case with follow-up
    for day, group in sorted(by_day.items()):
        for g, pace, after in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            issued += 1
            hit = len(g) - k <= 2
            hits += hit
            if after is not None:
                covered += 1
                covered_hits += hit
                forecast_after.append(after)
            elapsed = sum(g[:k])
            peers = []
            for h, other_pace, other_after in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, other_after))
            if not peers:
                continue
            matched += 1
            near = [a for _, a in sorted(peers, key=lambda x: x[0])[:3]]
            known = [a for a in near if a is not None]
            peer_after.extend(known)
            if after is None or not known:
                continue
            for w in WINDOWS:
                cases[w].append((day, 0 <= after < w, mean(0 <= a < w for a in known)))

    print(f"dominica: {eligible} eligible, {issued} forecasts, {hits}/{issued} within two, "
          f"{matched} matched")
    print(f"  documented follow-up: {covered}/{issued} forecasts, "
          f"within two among them {covered_hits}/{covered}")
    for name, xs in (("forecasts", forecast_after), ("peers", peer_after)):
        xs = sorted(xs)
        print(f"  follow-up interval, {name}: n={len(xs)} median {median(xs):.3f} "
              f"min {xs[0]:.3f} below 0 {sum(x < 0 for x in xs)}")
    for w, rs in cases.items():
        early = sum(e for _, e, _ in rs)
        expected = sum(x for _, _, x in rs)
        print(f"  resumed within {w:.1f} s: {early}/{len(rs)} vs {expected:.2f} expected from peers")
        days = defaultdict(list)
        for day, e, x in rs:
            days[day].append((e, x))
        for day, v in sorted(days.items()):
            print(f"    {day}: {sum(e for e, _ in v)}/{len(v)} vs {sum(x for _, x in v):.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica", type=Path, metavar="CSV", required=True)
    score(parser.parse_args().dominica)
