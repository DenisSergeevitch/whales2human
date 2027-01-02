"""Second program for the main number of duet.py, written from the text of plan.md with plain loops.

usage: python3 -I check.py NOTES_CSV          # intervals and pull on the real tracks (only after the score)
"""
import bisect, csv, math, statistics, sys
from datetime import datetime, timezone


def tracks(path):
    out, last = [], None
    for r in csv.DictReader(open(path)):
        t = datetime.fromisoformat(r["time_utc"]).replace(tzinfo=timezone.utc).timestamp()
        p = (t, (float(r["lon"]) + 159.95) * 102.75, (float(r["lat"]) - 22.55) * 110.75)
        if last is None or t < last[0] or t - last[0] > 2400 or math.dist(p[1:], last[1:]) > 3:
            out.append([])
        out[-1].append(p)
        last = p
    return out


def usual_length(t, k):
    """Median of the intervals 2, 4, 6, 8 places before and after interval k, not crossing a break."""
    inside = lambda n: 0 <= n < len(t) - 1 and 8 <= t[n + 1] - t[n] <= 40
    if not inside(k):
        return None
    got = []
    for way in (1, -1):
        for step in range(1, 9):
            if not inside(k + way * step):
                break
            if step % 2 == 0:
                got.append(t[k + way * step + 1] - t[k + way * step])
    return statistics.median(got) if len(got) >= 4 else None


def where(track, times, t):
    n = min(max(bisect.bisect_right(times, t) - 1, 0), len(track) - 2)
    a, b = track[n], track[n + 1]
    w = min(max((t - a[0]) / (b[0] - a[0]), 0), 1) if b[0] > a[0] else 0
    return a[1] + w * (b[1] - a[1]), a[2] + w * (b[2] - a[2])


def heard(tr, near=3, far=40):
    """(place in the interval, shift) for each listener interval and neighbour."""
    T = [[p[0] for p in q] for q in tr]
    rows, saved = [], {}
    for i, me in enumerate(tr):
        for j, other in enumerate(tr):
            if i == j or T[j][0] > T[i][-1] + 60 or T[j][-1] < T[i][0] - 60:
                continue
            arrive = []
            for t, x, y in other:
                if T[i][0] - 60 <= t <= T[i][-1] + 60:
                    d = math.dist((x, y), where(me, T[i], t))
                    if near <= d < far:
                        arrive.append(t + d / 1.5)
            arrive.sort()
            for k in range(len(me) - 1) if arrive else ():
                n = bisect.bisect_left(arrive, T[i][k])
                if n == len(arrive) or arrive[n] - T[i][k] > 40:
                    continue
                if (i, k) not in saved:
                    saved[i, k] = usual_length(T[i], k)
                b = saved[i, k]
                if b is None:
                    continue
                e = T[i][k + 1] - T[i][k] - b
                if arrive[n] - T[i][k] < b and abs(e) <= 5:
                    rows.append(((arrive[n] - T[i][k]) / b, e))
    return rows


def pull(rows):
    """Least squares by elimination: shift = a + b cos + c sin."""
    A = [[0.0] * 4 for _ in range(3)]
    for p, e in rows:
        v = (1, math.cos(2 * math.pi * p), math.sin(2 * math.pi * p), e)
        for r in range(3):
            for c in range(4):
                A[r][c] += v[r] * v[c]
    for r in range(3):
        A[r] = [z / A[r][r] for z in A[r]]
        for q in range(3):
            if q != r:
                A[q] = [z - A[q][r] * w for z, w in zip(A[q], A[r])]
    return A[1][3], A[2][3], math.hypot(A[1][3], A[2][3])


if __name__ == "__main__":
    tr = tracks(sys.argv[1])
    rows = heard(tr)
    b, c, r = pull(rows)
    print(f"tracks {len(tr)}, intervals {len(rows)}, pull {r:.3f} s (cos {b:+.3f}, sin {c:+.3f})")
