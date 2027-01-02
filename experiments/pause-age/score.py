"""Descent recovery conditional on an existing slowdown. See plan.md."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-descent-pause-resumption"))
from inputs import GROUP, D, np, recordings


def marks_in(times, start, end):
    return bisect_right(times, end) - bisect_left(times, start)


def openings(rec, marks, own, counts):
    def isolated(t, clicks, all_times, wearer_times):
        q = t + 1
        return marks_in(all_times, t - D(".1"), q) == bisect_right(clicks, q) and not marks_in(
            wearer_times, t - 1, q
        )

    for row in sorted(rec.codas, key=lambda r: (r.start, r.line)):
        counts["rows"] += 1
        if not row.outside:
            continue
        counts["outside"] += 1
        t, clicks = row.start, row.marks
        q = t + 1
        if (
            len(clicks) < 3
            or clicks[2] > q
            or min(clicks[1] - t, clicks[2] - clicks[1]) < D(".015")
        ):
            continue
        counts["prefix"] += 1
        # The candidate is the only row allowed, even at the last instant.
        short = marks[: bisect_right(marks, q)]
        recent = own[: bisect_right(own, q)]
        prefix = clicks[: bisect_right(clicks, q)]
        decision = isolated(t, clicks, marks, own)
        if decision != isolated(t, prefix, short, recent) or isolated(
            t, prefix, short + [q], recent
        ):
            raise ValueError("cutoff check failed")
        if decision:
            counts["screened"] += 1
            yield row


class Track:
    def __init__(self, rec, shift):
        self.rate, self.shift = rec.rate, shift
        self.p = rec.pressure.astype(float)
        self.bad = np.r_[0, (~rec.good).cumsum()]
        self.marks = sorted(m for r in rec.codas for m in r.marks)
        self.own = sorted(m for r in rec.codas if r.wearer for m in r.marks)
        self.starts = sorted(r.start for r in rec.codas)
        self.rows = rec.codas
        self.counts = Counter()
        self.cues = list(openings(rec, self.marks, self.own, self.counts))
        self.ages = {}
        self.by_age = defaultdict(list)
        active = []
        a = b = float("nan")
        for k in range(1, int(len(self.p) / float(self.rate)) - 1):
            speed = self.slope(k - 1, k)
            # Multiple possible starts can overlap if descent is still fast.
            if a >= 0.2 and b >= 0.2:
                active.insert(0, (k - 1, (a + b) / 2))
            active = [(s, v) for s, v in active if k - s <= 30 and speed <= v / 2]
            if active and self.p[self.index(k)] >= 3:
                s, v = active[0]
                self.ages[k] = (k - s, v)
                self.by_age[k - s].append(k)
            a, b = b, speed

    def index(self, time):
        return int(time * self.rate) + self.shift

    def slope(self, start, end):
        i, j = self.index(start), self.index(end)
        if i < 0 or j >= len(self.p) or self.bad[j + 1] != self.bad[i]:
            return float("nan")
        x = np.arange(j - i + 1) - (j - i) / 2
        return float(x @ self.p[i : j + 1] * float(self.rate) / (x @ x))

    def clear(self, t):
        return not marks_in(self.marks, t - D(".1"), t + 1) and not marks_in(self.own, t - 1, t + 1)

    def history(self, t, v):
        q = t + 1
        last = self.slope(t, q)
        if not (last <= v / 2 and self.slope(t - 1, t) <= v / 2 and self.p[self.index(q)] >= 3):
            return None
        return (
            self.p[self.index(q)],
            v,
            last,
            bisect_left(self.starts, t) - bisect_left(self.starts, t - 10),
        )

    def controls(self, row, t, age, features, same, counts):
        k = int(t)
        ranked = []
        for prior in self.by_age[age]:
            u = t - k + prior
            if u + 6 >= k - age or t - u > 3600 or not self.clear(u):
                continue
            if same and (
                not any(r.rec == row.rec and r.start <= u - 10 for r in self.rows)
                or any(r.rec != row.rec and u - 10 <= r.start <= u + 1 for r in self.rows)
            ):
                continue
            past = self.history(u, self.ages[prior][1])
            if past is None:
                continue
            counts["prior"] += 1
            diff = [abs(a - b) / c for a, b, c in zip(features, past, (30, 0.30, 0.20, 2))]
            if max(diff[:3]) <= 1:
                ranked.append((sum(diff), -u))
        return [-u for _, u in sorted(ranked)[:5]]

    def recovery(self, t):
        if not np.isfinite(self.slope(t + 1, t + 6)):
            return None
        return int(self.slope(t + 2, t + 6) >= 0.8 * self.ages[int(t)][1])

    def cases(self, lead, same, counts):
        used = set()
        for row in self.cues:
            t = row.start - lead
            k = int(t)
            if lead and not self.clear(t):
                continue
            counts["mark_ok"] += 1
            if k not in self.ages:
                continue
            counts["paused"] += 1
            age, v = self.ages[k]
            features = self.history(t, v)
            if features is None:
                continue
            counts["still"] += 1
            if k - age in used:
                continue
            used.add(k - age)
            counts["first"] += 1
            before = counts["prior"]
            controls = self.controls(row, t, age, features, same, counts)
            counts["with_prior"] += int(counts["prior"] > before)
            counts["matched"] += int(bool(controls))
            y = self.recovery(t)
            prior = [self.recovery(u) for u in controls]
            if y is None or None in prior:
                counts["missing"] += 1
                continue
            counts["recovered"] += y
            if not lead:
                counts["other_later"] += int(
                    bisect_right(self.marks, t + 6) - bisect_right(self.marks, t + 1)
                    > bisect_right(row.marks, t + 6) - bisect_right(row.marks, t + 1)
                )
            yield row.line, age, y, tuple(zip(controls, prior))


def summarize(cases, drop=()):
    dates = defaultdict(list)
    for (tag, _), (_, y, controls) in cases.items():
        if controls and tag not in drop:
            hits = sum(hit for _, hit in controls)
            p = (hits + 1) / (len(controls) + 2)
            dates[tag].append((y, hits / len(controls), (p - y) ** 2, (0.5 * p - y) ** 2))
    groups = defaultdict(list)
    for tag, values in dates.items():
        groups[GROUP.get(tag, tag)].append(np.mean(values, axis=0))
    if not groups:
        return "no matches"
    scores = [np.mean(v, axis=0) for v in groups.values()]
    y, prior, base, cue = np.mean(scores, axis=0)
    gains = [b - c for _, _, b, c in scores]
    loo = [
        round(float(mean(gains[:i] + gains[i + 1 :])), 6)
        for i in range(len(gains))
        if len(gains) > 1
    ]
    return (
        f"{len(groups)} groups, recovery {y:.6f} vs {prior:.6f}, "
        f"Brier {base:.6f} vs {cue:.6f}, gain {base - cue:+.6f}, omissions {loo}"
    )


def main(csv, folder):
    totals, results = defaultdict(Counter), defaultdict(dict)
    input_rows = {}
    for rec in recordings(Path(csv), Path(folder)):
        input_rows[rec.tag] = {r.line: r.start for r in rec.codas}
        for shift in (0, -1, 1):
            track = Track(rec, shift)
            totals[shift].update(track.counts)
            for lead, same in [(0, False), (7, False)] + ([(0, True)] if not shift else []):
                key = shift, lead, same
                counts = Counter()
                for line, age, y, controls in track.cases(lead, same, counts):
                    results[key][rec.tag, line] = age, y, controls
                totals[key].update(counts)
                if shift == 0 and not same:
                    print(rec.tag, lead, len(track.ages), dict(counts))
    for key, counts in totals.items():
        print(key, dict(counts))
        if isinstance(key, tuple):
            cases = results[key]
            print(summarize(cases))
            if key == (0, 0, False):
                print("restricted", summarize(cases, ("061b", "090b", "119b")))
            print("changed keys", len(cases.keys() ^ results[(0, key[1], key[2])].keys()))
            for (tag, line), (age, y, controls) in cases.items():
                print(tag, line, age, y, "vs", len(controls), sum(z for _, z in controls))
                if "--details" in sys.argv:
                    print(
                        "lags and hits",
                        [(input_rows[tag][line] - key[1] - u, hit) for u, hit in controls],
                    )


if __name__ == "__main__":
    main(*sys.argv[1:3])
