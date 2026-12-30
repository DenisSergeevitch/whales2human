"""Independent censoring, cost, postural overlap and horizon audit."""

import json
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_raw import read, M
from audit_departure import events, label
from audit_protect import pack, solve, merge
from audit_windows import witnesses


def presence(x, i, j, L):
    h = i
    while h <= j:
        k = bisect_right(x, h)
        if not k or x[k - 1] + L <= h:
            return True
        h = x[k - 1] + L
    return False


def repeat_cross(a, b, pts):
    stats = Counter()
    for s in pts:
        stats["total"] += 1
        t = s * M + b.offset - a.offset
        low = max(t - 155 * M, (a.on + 30) * M)
        hi = min(t - 5 * M, a.off * M - 1)
        incomplete = low > t - 155 * M or hi < t - 5 * M
        stats["incomplete"] += int(incomplete)
        if low > hi:
            stats["no_cutoff"] += 1
            continue
        if not presence(a.x, low, hi, 30 * M):
            continue
        stats["with_pause"] += 1
        stats["incomplete_pause"] += int(incomplete)
        found = set()
        p = a.z
        for q in range(low // M, hi // M + 1):
            if q < 121 or not a.follow(q - 121, 121):
                if presence(a.x, max(low, q * M), min(hi, (q + 1) * M - 1), 30 * M):
                    found.add("missing")
                continue
            flag = (
                max(p[q - 60], p[q - 120]) - p[q] > 5
                or min(p[q - 10] - p[q], p[q - 20] - p[q - 10]) >= 3
            )
            if flag:
                found.add("flag_any")
            if presence(a.x, max(low, q * M), min(hi, (q + 1) * M - 1), 30 * M):
                found.add("flag" if flag else "no_flag")
                full = min(p[u] - p[u + 10] for u in range(q - 60, q - 9)) >= 5
                found.add("full" if full else "no_full")
        for k in found:
            stats["pause_and_" + k] += 1
    return stats


def recount(rows, early, late, L):
    hits = lost = 0
    for a, b, pts in rows:
        for s in pts:
            t = s * M + b.offset - a.offset
            if t - early - L < a.on * M or t - late >= a.off * M:
                lost += 1
            elif presence(a.x, t - early, t - late, L):
                hits += 1
    return hits, lost


def budgets(rows):
    costs = []
    checks = [[], []]
    lost = n = 0
    for a, b, pts in rows:
        slots = []
        for s in pts:
            n += 1
            t = s * M + b.offset - a.offset
            if t - 185 * M < a.on * M or t - 5 * M >= a.off * M:
                lost += 1
            else:
                slots.append((t - 155 * M, t - 5 * M))
        costs.append(witnesses(a.x, slots, 30 * M))
        for shift in [0, 1]:
            x = [u + shift * M for u in a.x]
            tri = [
                [pack(x, lft, r, (30 - 2 * shift) * M) for lft, _ in slots[: k + 1]]
                for k, (_, r) in enumerate(slots)
            ]
            checks[shift].append(solve(tri))
    result = [merge(v) for v in checks]
    return merge(costs)[max(0, (n + 1) // 2 - lost)], [
        p[n // 2 + 1] if len(p) > n // 2 + 1 else None for p in result
    ]


def audit(repo, folder, root):
    panels = defaultdict(list)
    cross = defaultdict(Counter)
    answers = json.loads((root / "all_ends.json").read_text())
    for group in read(repo, folder):
        a, b = group[:2]
        if a.name.startswith("sw15_091"):
            continue
        for x, y in [(a, b), (b, a)]:
            f, _ = label(x, y)
            for w in [10, 20]:
                f[f"all{w}"] = events(y, w)[1]
            f["outside"] = sorted(set(f["all10"]) - set(f["terminal10"]))
            for k in answers:
                panels[k].append((x, y, f[k]))
            for k in ("local", "terminal10", "outside"):
                cross[k].update(repeat_cross(x, y, f[k]))
    want = json.loads((root / "overlap.json").read_text())
    assert all(x == Counter(want[k]) for k, x in cross.items())
    for key, rows in panels.items():
        d = answers[key]
        for name, early, late in [
            ("fixed", 130, 20),
            ("translated", 135, 15),
            ("free", 155, 5),
            ("stress", 210, -20),
        ]:
            for k, w in d[name]["by_day"].items():
                selection = [(a, b, p) for a, b, p in rows if a.name[:-1] == k]
                assert recount(selection, early * M, late * M, 30 * M) == (w["fit"], w["unknown"])
                assert sum(len(p) for a, b, p in selection) == w["n"]
        for w, y in d["length"].items():
            assert recount(rows, 155 * M, 5 * M, int(w) * M) == (y["fit"], y["unknown"])
        for offset in (0, -1):
            r = d["radius_us"] + offset
            if r >= 0:
                result = sum(recount(rows, 155 * M + r, 5 * M - r, 30 * M))
                assert result == d["at" if offset == 0 else "before"]
        assert budgets(rows) == (d["free"]["price_half"], d["free"]["protect"])
        print(key, "confirmed all exposures, thresholds, budgets and covers")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    audit(*map(Path, sys.argv[1:]))
