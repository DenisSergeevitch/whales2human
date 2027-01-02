"""Form disjoint two-track comparisons without looking at side audio."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from s09_wideband_hear import FS, load_records_from_rows

DATES = dict(zip("2023-11-30 2023-12-01 2023-12-11 2023-12-18 2023-12-24 "
                 "2023-12-29 2024-01-01 2024-01-02 2024-01-11".split(),
                 "CADDDDAAD", strict=True))


def select(rows):
    counts = [Counter(col) for col in zip(*rows)]
    unique = [(r, p, t) for r, p, t in rows if counts[0][r] == counts[1][p] == 1]
    marks = sorted((p, r, t) for r, p, t in unique if 4000 <= p <= 240 * FS - 4000)
    rounds = defaultdict(list)
    for i, a in enumerate(marks):
        for b in marks[i+1:]:
            if b[0] - a[0] > 60000:
                break
            if b[0] - a[0] >= 8000 and a[2] != b[2]:
                u, v = (a, b) if a[2] < b[2] else (b, a)
                rounds[u[2], v[2]].append((u, v))
    candidates = []
    for times in rounds.values():
        for early, late in combinations(times, 2):
            p, r, _ = zip(*early, *late)
            if min(p[2:]) - max(p[:2]) < 20000 or max(p) - min(p) > 300000:
                continue
            if min(r[2:]) <= max(r[:2]) or min(abs(x-y) for x, y in combinations(r, 2)) < 8000:
                continue
            candidates.append((max(p), max(abs(p[0]-p[1]), abs(p[2]-p[3])), p, r))
    kept, used_p, used_r = [], [], []
    for _, _, p, r in sorted(candidates):
        if any(abs(x-y) < 8000 for group, used in ((p, used_p), (r, used_r))
               for x in group for y in used):
            continue
        kept.append(p)
        used_p.extend(p)
        used_r.extend(r)
    return kept, (len(rows), len(rows)-len(unique), len(unique)-len(marks),
                  len(candidates), len(candidates)-len(kept), len(kept))


def panel(verbose=False):
    records = load_records_from_rows(ROOT / "s09-wideband-rows")
    if FS != 100000 or len(records) != 19:
        raise ValueError("unexpected #2110 input")
    if verbose:
        print("date partner matches repeated edge quartets conflicts kept")
    digest = sha256()
    selected = {}
    for date, buoy in DATES.items():
        rec = records[date]
        clicks = rec["sw_clicks"]
        rows = [(clicks[i]["c"], other["c"], clicks[i]["whale"])
                for i, other in rec["partner_matches"][buoy]]
        kept, counts = select(rows)
        if verbose:
            print(date, buoy, *counts)
        for p in kept:
            digest.update((date + " " + " ".join(map(str, p)) + "\n").encode())
        if len(kept) >= 5:
            selected[date] = kept
    if verbose:
        print("all kept partner ticks sha256", digest.hexdigest())
        print("eligible dates", len(selected), "quartets", sum(map(len, selected.values())))
        print("coverage", "pass" if len(selected) >= 5 else "stop")
    return selected


if __name__ == "__main__":
    panel(True)
