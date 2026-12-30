"""Independent duration scan, including final climbs and all quiet-window checks."""

from pathlib import Path
import json
import sys
from bisect import bisect_right
import math
from collections import Counter, defaultdict
from functools import lru_cache

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_raw import read, M


def events(b, w):
    p = b.z
    gains = 0
    allstarts = []
    ends = []
    left = 0
    for t, d in enumerate(p):
        if t >= w and p[t - w] - d >= w / 2:
            gains += 1
        else:
            gains = 0
        if gains == 61 - w:
            allstarts.append(t - 60)
        if not d >= 100:
            if left > 0 and math.isfinite(p[left - 1]) and math.isfinite(d):
                # gains counts good sliding windows ending here, not seconds.
                start = max(left, t - w - gains + 1)
                if t - start >= 60:
                    ends.append(start)
            left = t + 1
    return allstarts, ends


def label(a, b):
    x, terminal = events(b, 10)
    assert b.ons == x
    y, end20 = events(b, 20)
    off = a.offset - b.offset

    def permitted(t):
        k = (t * M - off) // M
        return k in a.able and a.on + 60 <= k < a.off - 480 and b.follow(t, 680)

    slots = sorted(t for t in b.still if permitted(t))

    def target(rows):
        return [s for s in rows if bisect_right(slots, s - 23) > bisect_right(slots, s - 611)]

    first = {}
    for s in target(x):
        if b.z[s] >= 100:
            first.setdefault(int(b.beg[s]), s)
    wider = [
        s
        for s in x
        if (a.on + 185) * M <= s * M - off < a.off * M
        and s >= 1
        and all(math.isfinite(q) for q in b.z[s - 1 : s + 61])
    ]
    return dict(
        local=target(x),
        joined=target([s for i, s in enumerate(x) if i == 0 or s - x[i - 1] >= 120]),
        twenty=target(y),
        first_deep=list(first.values()),
        wear=wider,
        terminal10=target(terminal),
        terminal20=target(end20),
    ), (len(terminal), len(end20))


def test(a, b, choices):
    @lru_cache(maxsize=None)
    def flags(y):
        end = y * M - a.offset + b.offset
        cells = {}
        for w, lft, r in (
            ("nominal", 130, 20),
            ("stress", 210, -20),
            ("free", 155, 5),
            ("at20_pause", 20, 20),
        ):
            low = max((a.on + 30) * M, end - lft * M)
            right = min(a.off * M - 1, end - r * M)
            if w == "at20_pause":
                cells["at20_wear"] = int(right >= low)
            if low > right:
                if w != "at20_pause":
                    cells[w + "_missing"] = 1
                continue
            if w != "at20_pause":
                cells[w + "_clipped"] = int(low != end - lft * M or right != end - r * M)
            # Jump to the end of the last mark's exclusion band.
            t = low
            while t <= right:
                q = bisect_right(a.x, t)
                if not q or a.x[q - 1] + 30 * M <= t:
                    cells[w] = 1
                    break
                t = a.x[q - 1] + 30 * M
        p = a.z
        for t in range((end - 155 * M) // M, (end - 5 * M) // M + 1):
            if t < 121 or not a.follow(t - 121, 121):
                continue
            for k in ["any", "at20"] if t == end // M - 20 else ["any"]:
                cells[k + "_pressure"] = 1
                if (
                    p[t - 60] - p[t] > 5
                    or p[t - 120] - p[t] > 5
                    or min(p[t - 20] - p[t - 10], p[t - 10] - p[t]) >= 3
                ):
                    cells[k + "_up"] = 1
                if all(p[v - 10] - p[v] >= 5 for v in range(t, t - 51, -1)):
                    cells[k + "_sustained"] = 1
        cells["n"] = 1
        return cells

    out = defaultdict(Counter)
    for key, series in choices.items():
        for t in series:
            out[key].update(flags(t))
    return out


def recount_returns(a, b, starts, seconds):
    """Try the earliest cutoff and every instant when a mark leaves the window."""
    duration = seconds * M
    totals = Counter()
    for s in starts:
        t = s * M - a.offset + b.offset
        lo, hi = t - 155 * M, t - 5 * M
        probes = [lo]
        probes.extend(
            x + duration
            for x in a.x[bisect_right(a.x, lo - duration) : bisect_right(a.x, hi - duration)]
        )
        # A quiet cutoff has equal ranks at the two ends. The rank identifies its gap.
        ranks = {
            bisect_right(a.x, u)
            for u in probes
            if bisect_right(a.x, u - duration) == bisect_right(a.x, u)
        }
        totals["possible"] += int(bool(ranks))
        totals["witnesses"] += len(ranks)
        internal = [j for j in ranks if 0 < j < len(a.x)]
        totals["bracketed"] += int(bool(internal))
        totals["right_edge"] += int(len(a.x) in ranks)
        totals["left_edge"] += int(0 in ranks)
        # beg is reset by every missing or shallow bin in the second pressure parser.
        totals["same_spell"] += int(any(a.beg[a.x[j] // M] <= a.x[j - 1] // M for j in internal))
    return totals


def check(repo, folder, root):
    q = json.loads((root / "departure.json").read_text())
    detail = json.loads((root / "departure-private.json").read_text())
    seen = [0, 0]
    returns = {10: Counter(), 30: Counter()}
    for tags in read(repo, folder):
        a, b = tags[:2]
        if a.name.startswith("sw15_091"):
            continue
        for m, n in ((a, b), (b, a)):
            labels, counts = label(m, n)
            assert labels == detail.pop(m.name)
            for seconds, record in returns.items():
                record.update(recount_returns(m, n, labels["terminal10"], seconds))
            stats = test(m, n, labels)
            answer = q["parts"][m.name[:-1]][m.name]
            assert all(stats[k] == Counter(answer[k]) for k in labels)
            seen[0] += counts[0]
            seen[1] += counts[1]
    gaps = json.loads((root / "interruptions.json").read_text())["gaps"]
    for seconds, record in returns.items():
        assert all(gaps[str(seconds)][key] == value for key, value in record.items())
    assert not detail
    assert seen == [q["starts"]["10"], q["starts"]["20"]]
    print(
        "all labels, final ascents, quiet opportunities, returns and pressure histories confirmed"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    check(*map(Path, sys.argv[1:]))
