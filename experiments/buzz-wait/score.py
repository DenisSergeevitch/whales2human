"""Compare restricted waits at matched risk moments on spent Norway tags."""

import csv
import sys
from bisect import bisect_left
from collections import Counter
from math import isfinite
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import GROUPS, read


class Track:
    def __init__(self, mins, events, delta=0, mode="recent"):
        self.m = [(t + delta, d, good) for t, d, good in mins]
        self.first = self.m[0][0]
        self.rc, self.buzz, self.possible = [], [], []
        rank = 0
        for s, e, k in sorted(events, key=lambda x: x[0]):
            s, e = s + delta, e + delta
            if k == "RC":
                if self.rc and self.rc[-1][1] >= s:
                    s, e = self.rc[-1][0], max(e, self.rc.pop()[1])
                self.rc.append((s, e))
            else:
                if k == "BUZZ":
                    rank += 1
                    if mode == "thin" and rank % 5 == 0:
                        continue
                if k == "BUZZ" or mode == "possible":
                    self.buzz.append((s, e))
                self.possible.append((s, e))
        self.ends = sorted(e for _, e in self.buzz)

    def history(self, t):
        j = (t - self.first) // 60000
        if not 3 <= j <= len(self.m):
            return
        rows = self.m[j - 3 : j]
        if all(ok and isfinite(d) for _, d, ok in rows) and rows[-1][1] >= 100:
            dz = rows[-1][1] - rows[0][1]
            return rows[-1][1], (dz > 30) - (dz < -30)

    def covered(self, t):
        i = (t - self.first) // 60000
        j = (t + 29999 - self.first) // 60000
        return 0 <= i <= j < len(self.m) and self.m[i][2] and self.m[j][2]

    def wait(self, t):
        i = bisect_left(self.buzz, (t,))
        return min(30000, self.buzz[i][0] - t) if i < len(self.buzz) else 30000

    def last_rc(self, t):
        j = bisect_left(self.rc, (t,))
        return self.rc[j - 1] if j else (t, t - 60000)

    def starts(self, t):
        p = self.possible
        return [s for s, _ in p[bisect_left(p, (t - 180000,)) : bisect_left(p, (t,))]]


def risk(a, b, t, lag):
    x, y = a.history(t), b.history(t)
    if not x or not y or a.last_rc(t)[1] <= t - 60000:
        return
    s, e = b.last_rc(t)
    if s > t - 5000 or e < t:
        return
    if any(v > t - 10000 for _, v in b.possible[: bisect_left(b.possible, (t,))]):
        return
    aa, bb = a.starts(t), b.starts(t)
    if any(abs(u - v) <= 2000 for u in aa for v in bb):
        return
    j = bisect_left(b.ends, t)
    age = min(180000, t - b.ends[j - 1]) if j else 180000
    cue = bisect_left(a.ends, t - lag) > bisect_left(a.ends, t - lag - 30000)
    return cue, y[1], (x[0], y[0], min(180000, t - s), age)


def match(a, b, lag, minimum=30000):
    counts, pool, rows = Counter(), {}, []
    for t in range(b.first, b.m[-1][0] + 60000, 30000):
        counts["grid"] += 1
        r = risk(a, b, t, lag)
        if r is None:
            continue
        cue, phase, z = r
        counts["risk"] += 1
        if not cue:
            pool[t] = phase, z
            continue
        counts["cue"] += 1
        choices = []
        for u in range(t - minimum, t - 900001, -30000):
            if u not in pool or pool[u][0] != phase:
                continue
            d = [
                abs(x - y) / limit
                for x, y, limit in zip(z, pool[u][1], (100, 100, 30000, 60000))
            ]
            if max(d) <= 1:
                choices.append((sum(d), -u))
        if not choices:
            continue
        u = -min(choices)[1]
        del pool[u]
        counts["matched"] += 1
        ok, control = (a.covered(v) and b.covered(v) for v in (t, u))
        counts["lost_exp"] += not ok
        counts["lost_ctl"] += not control
        if ok and control:
            rows.append(
                ((t - b.first) // 1000, (u - b.first) // 1000, b.wait(t), b.wait(u))
            )
    return counts, rows


def run(m, e, mode):
    shift = {"early": -5000, "late": 5000}.get(mode, 0)
    lag = 120000 if mode == "stale" else 0
    totals, results, log, bounds = Counter(), {}, [], []
    for group in GROUPS:
        tags = group.split()
        counts, waits = Counter(), []
        for i, j in zip(tags, tags[1:] + tags[:1]):
            a, b = Track(m[i], e[i], shift, mode), Track(m[j], e[j], 0, mode)
            c, rows = match(a, b, lag)
            counts.update(c)
            log.extend((mode, i, j, *row) for row in rows)
            waits.extend((x, y) for _, _, x, y in rows)
        totals.update(counts)
        name = tags[0][:3]
        n = len(waits)
        if n:
            x, y = zip(*waits)
            diff = mean(v - u for u, v in waits) / 1000
            results[name] = n, diff
            bounds.append((-30 * (30000 in y) / n, 30 * (30000 in x) / n))
            summary = (
                f"hits {sum(u < 30000 for u in x)}/{sum(v < 30000 for v in y)} "
                f"wait {mean(x) / 1000:.3f}/{mean(y) / 1000:.3f} gain {diff:+.3f}"
            )
        else:
            summary = "-"
        print(
            mode,
            name,
            *(
                counts[k]
                for k in ("grid", "risk", "cue", "matched", "lost_exp", "lost_ctl")
            ),
            n,
            summary,
        )
    gains = [d for _, d in results.values()]
    if gains:
        avg = mean(gains)
        print(mode, dict(totals), "scored", len(log), f"mean {avg:+.4f}")
        if mode == "recent":
            print(
                "one missed per group",
                *(round(avg + mean(col), 4) for col in zip(*bounds)),
            )
            for key in results:
                others = [d for k, (_, d) in results.items() if k != key]
                if others:
                    print("without", key, round(mean(others), 4))
    return log, results


if __name__ == "__main__":
    minutes, events = read(sys.argv[1])
    for tag in sorted(minutes):
        print(
            tag,
            len(minutes[tag]),
            sum(ok for _, _, ok in minutes[tag]),
            dict(Counter(k for _, _, k in events[tag])),
        )
    all_rows = []
    by_mode = {}
    print("mode group grid risk exposed matched lost_exp lost_ctl scored")
    for mode in ("recent", "stale", "early", "late", "possible", "thin"):
        rows, by_mode[mode] = run(minutes, events, mode)
        all_rows.extend(rows)
    common = sorted(by_mode["recent"].keys() & by_mode["stale"].keys())
    print("common", common)
    if common:
        print(
            "recent stale",
            *(
                round(mean(by_mode[k][i][1] for i in common), 4)
                for k in ("recent", "stale")
            ),
        )
        for g in common:
            if len(common) > 1:
                print(
                    "common without",
                    g,
                    round(mean(by_mode["recent"][i][1] for i in common if i != g), 4),
                )
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as out:
            w = csv.writer(out, lineterminator="\n")
            w.writerow(
                ["mode", "A", "B", "issue_s", "control_s", "wait_ms", "control_ms"]
            )
            w.writerows(all_rows)
