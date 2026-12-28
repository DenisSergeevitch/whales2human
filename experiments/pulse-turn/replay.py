"""Reconstruct the T02 pulse-turn decisions. See plan.md for conventions."""

import csv
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import ROUND_CEILING
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
BOUNDS = {
    "119": ((697, 33363), (0, 31572)),
    "078": ((0, 35538), (642, 18930)),
    "090": ((0, 36851), (0, 32423)),
    "091": ((0, 31504), (5373, 29500)),
}
PAIR_HASH = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version of {path.name}")
    return path


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    t: D
    who: int | None
    clicks: tuple
    pulse: D | None
    segment: tuple

    @property
    def issue(self):
        return self.clicks[2] + D(".020")


def mark(i, row, bounds):
    t = D(row["TsTo"])
    if row["Tag"] == "sw091a":
        bounds = (0, 6432) if t < 6432 else (6432, 31504)
    clicks = [t]
    for j in range(1, min(41, int(row["nClicks"]))):
        gap = D(row[f"ICI{j}"] or 0)
        if not gap.is_finite() or gap <= 0:
            break
        clicks.append(clicks[-1] + gap)
    values = [D(row[f"IPI{j}"] or 0) for j in (1, 2, 3)]
    pulse = median(values) if all(x.is_finite() and 0 < x != 65535 for x in values) else None
    who = {"0.0": 0, "1.0": 1}.get(row["Focal"])
    return Mark(i, row["REC"], t, who, tuple(clicks), pulse, bounds)


def screen(x, stream):
    if (
        x.pulse is None
        or len(x.clicks) < 3
        or min(x.clicks[j + 1] - x.clicks[j] for j in (0, 1)) < D(".015")
    ):
        return "prefix"
    lo, hi = x.segment
    if not lo <= x.t < x.issue < hi:
        return "bounds"
    for r in stream:
        if r.t >= x.issue:
            break
        if r.line == x.line or r.t < lo:
            continue
        if r.t >= x.t or any(x.t <= c < x.issue for c in r.clicks):
            return "overlap"
    return "valid"


def vectors(x, sensors, shift):
    end = int((10 * (x.t - shift)).to_integral_value(rounding=ROUND_CEILING))
    if end - 10 < 10 * x.segment[0] or end > len(sensors):
        return None
    avg = sensors[end - 10 : end].mean(axis=0)
    norm = np.linalg.norm(avg, axis=1)
    if not np.isfinite(norm).all() or min(norm) == 0:
        return None
    return avg / norm[:, None]


def rotation(rows, sensors, shift):
    q, *examples = [vectors(r, sensors, shift) for r in rows]
    if q is None or any(v is None for v in examples):
        return float("inf")
    cosines = np.sum(q * examples, axis=2)
    return float(np.degrees(np.arccos(cosines.clip(-1, 1))).max())


def histories(x, prior):
    return [
        [
            r
            for r in prior
            if r.who == label
            and r.rec == x.rec
            and r.segment == x.segment
            and x.t - 60 <= r.t
            and r.issue < x.t
        ][-3:]
        for label in (0, 1)
    ]


def guess(h, pulse):
    a, b = h
    return tuple(
        int(abs(pulse - centre(b)) <= abs(pulse - centre(a)))
        for centre in (lambda rows: median(r.pulse for r in rows), lambda rows: rows[-1].pulse)
    )


def clocks(h, start, choices):
    gaps = [median(y.t - x.t for x, y in itertools.pairwise(group)) for group in h]
    prev = [group[-1].t for group in h]

    def pick(reset):
        a, b = [(start if reset == k else prev[k]) + gaps[k] for k in (0, 1)]
        return int(b <= a)

    stale = int(prev[1] > prev[0])
    return tuple(pick(k) for k in (*choices, None, stale)), pick, stale


def outcome(x, future):
    if not future or future[0].t > x.issue + 8:
        return "missing"
    y = future[0]
    if y.rec != x.rec or y.segment != x.segment or y.t >= y.segment[1]:
        return "boundary"
    if y.who is None or (len(future) > 1 and future[1].t == y.t):
        return "ambiguous"
    return y


def run(day, rows, links, sensors):
    streams = [sorted(rows["sw" + day + c], key=lambda r: (r.t, r.line)) for c in "ab"]
    a, _b = streams
    stats = Counter()
    usable = {}
    for tag, stream in zip("ab", streams):
        for x in stream:
            reason = screen(x, stream)
            stats[tag + "_" + reason] += 1
            if reason == "valid":
                usable[x.line] = x

    def alternate(r):
        return usable.get(links.get(r.line))

    def opposite(r):
        other = alternate(r)
        return r.line in usable and other and r.who in (0, 1) and other.who == 1 - r.who

    prior = []
    for i, x in enumerate(a):
        if x.line not in usable:
            continue
        h = histories(x, prior)
        prior.append(x)
        if min(map(len, h)) < 2:
            stats["short"] += 1
            continue
        query = [x, *h[0], *h[1]]
        choices = guess(h, x.pulse)
        bets, reset, stale = clocks(h, x.t, choices)
        # Rebuild history from the truncated record, with a start exactly at issue.
        truncated = [r for r in a[:i] if r.t < x.issue]
        stub = replace(x, line=-1, t=x.issue, clicks=(x.issue,), who=None, pulse=None)
        prefix = truncated + [replace(x, who=None, clicks=x.clicks[:3]), stub]
        assert screen(prefix[-2], prefix) == "valid"
        rebuilt = histories(
            x,
            [
                r
                for r in truncated
                if len(r.clicks) >= 3 and r.issue < x.t and screen(r, prefix) == "valid"
            ],
        )
        assert rebuilt == h and clocks(rebuilt, x.t, guess(rebuilt, x.pulse))[0] == bets
        angle = rotation(query, sensors, 0)
        keep = angle <= 30
        early = rotation(query, sensors, 1) <= 30
        # The issue-time view cannot use samples from the rest of the record.
        assert (
            rotation([prefix[-2], *rebuilt[0], *rebuilt[1]], sensors[: int(10 * x.issue)], 0)
            == angle
        )
        other = alternate(x)
        y = outcome(x, a[i + 1 :])
        answer = y.who if isinstance(y, Mark) else None
        stats["issued" if keep else "turned"] += 1
        stats[
            ("keep" if keep else "drop")
            + "_"
            + str(choices[0])
            + "_"
            + ("scored" if answer is not None else y)
        ] += 1
        swap = guess(h, other.pulse) if other else None
        yield {
            "day": day,
            "line": x.line,
            "alt": other.line if other else None,
            "follow": y.line if answer is not None else None,
            "keep": keep,
            "degrees": round(angle, 3),
            "early": early,
            "high": bool(other and min(x.pulse, other.pulse) >= 2),
            "opposite": bool(opposite(x)),
            "strict": bool(opposite(x) and answer is not None and opposite(y)),
            "who": x.who,
            "choice": choices,
            "swap": swap,
            "answer": answer,
            "bets": (*bets, reset(x.who), stale),
            "swapped": reset(swap[0]) if swap else None,
            "all_refs": all(opposite(r) for r in query[1:]),
            "refs": tuple(r.line for r in query[1:]),
        }
    print(day, dict(sorted(stats.items())))


def report(name, rows):
    pairs = [r for r in rows if r["alt"]]
    hits = [r for r in rows if r["answer"] is not None]
    flips = [sum(r["choice"][j] != r["swap"][j] for r in pairs) for j in range(2)]
    correct = [
        sum(r[view][j] == r["who"] for r in pairs) for view in ("choice", "swap") for j in range(2)
    ]
    scores = [sum(r["bets"][j] == r["answer"] for r in hits) for j in range(6)]
    changes = sum(r["swapped"] != r["bets"][0] for r in hits if r["alt"])
    print(name, len(rows), len(pairs), flips, correct, len(hits), scores, changes)


def main(csv_path, folder):
    pins = {
        key: value
        for value, key in (
            s.split()
            for s in (ROOT / "experiments/inputs.sha256").read_text().splitlines()
            if s and not s.startswith("#")
        )
    }
    rows, links = defaultdict(list), {}
    with checked(csv_path, pins["S19A/dswp-2014-2016-retagged-maor-2025.csv"]).open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day, tag = r["Tag"][2:5], r["Tag"][-1]
            if day in BOUNDS and tag in "ab":
                rows[r["Tag"]].append(mark(i, r, BOUNDS[day][tag == "b"]))
    with checked(ROOT / "tools/coda-pairs.csv", PAIR_HASH).open() as f:
        for r in csv.DictReader(f):
            if (
                r["table"] == "S19A"
                and r["tag"].endswith("a")
                and r["other_tag"].endswith("b")
                and r["part"] == "0"
                and not r["click_twice"]
            ):
                source, partner = int(r["line"]), int(r["other_line"])
                assert source not in links and partner not in links.values()
                links[source] = partner
    records = []
    for day in BOUNDS:
        name = f"sw{14 if day == '119' else 15}_{day}aprh10.mat"
        m = loadmat(checked(folder / name, pins["S06/" + name]), variable_names=["A", "M", "fs"])
        assert m["fs"].item() == 10
        records.extend(run(day, rows, links, np.stack((m["A"], m["M"]), axis=1)))
    print(
        "sample rows paired flips[history last] correct[a_history a_last b_history b_last]",
        "scored hits[history last unreset stale label repeatPrior] changed_forecast_on_pairs",
    )
    kept = [r for r in records if r["keep"]]
    paired = [r for r in kept if r["alt"]]
    report("all", records)
    report("kept", kept)
    report("before", [r for r in records if r["alt"]])
    report("removed", [r for r in records if r["alt"] and not r["keep"]])
    report("paired", paired)
    report("early", [r for r in records if r["early"] and r["alt"]])
    for key in ("high", "opposite", "strict"):
        report(key, [r for r in paired if r[key]])
    # Descriptive controls added after the first score and independent recount.
    report("strict+refs", [r for r in paired if r["strict"] and r["all_refs"]])
    for key in (0, 1):
        report(f"query_{key}", [r for r in paired if r["who"] == key])
    for same in (True, False):
        report(
            f"prior_matches_query_{same}",
            [r for r in paired if (r["who"] == r["bets"][-1]) == same],
        )
    for day in BOUNDS:
        report(day + "_before", [r for r in records if r["day"] == day and r["alt"]])
        report(day, [r for r in paired if r["day"] == day])
        report("omit_" + day, [r for r in paired if r["day"] != day])
    print(
        "paired: predicted class, follow-up",
        Counter((r["choice"][0], r["answer"] is not None) for r in paired),
    )
    print("case", *records[0].keys())
    for r in records:
        print("case", *r.values())


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
