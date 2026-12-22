"""Recount from the written plans without reading the scorer or #548's code.

Rotations are omitted; they depend on the parent's random generator.
"""

import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction
from itertools import combinations
from math import exp, sqrt
from pathlib import Path
from statistics import median

import numpy as np

SECOND = 10**22
MINUTE = 60 * SECOND
NEAR_BAND = Fraction(".10")
INPUTS = (
    ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
)
type Voice = tuple[str, int]


@dataclass(frozen=True)
class Coda:
    line: int
    start: int
    reach: int
    complete: bool
    focal: bool | None
    voice: Voice
    clicks: int
    gaps: tuple[int, ...]
    ipi: Fraction | None


@dataclass(frozen=True)
class Tag:
    day: date
    rows: list[Coda]
    cluster: dict[int, int]
    cluster_ends: list[int]


@dataclass(frozen=True)
class Silence:
    voice: Voice
    origin: int
    elapsed: int
    event: bool


@dataclass(frozen=True)
class Timeline:
    day: date
    silences: list[Silence]
    wearer_starts: list[int]
    wearer_ends: list[int]
    other_starts: list[int]
    voice_starts: dict[Voice, list[int]]


def ticks(raw: str) -> int:
    x = Fraction(raw or "0") * SECOND
    assert x.denominator == 1, raw
    return x.numerator


def make_tag(day: date, rows: list[Coda]) -> Tag:
    rows.sort(key=lambda c: (c.start, c.line))
    cluster: dict[int, int] = {}
    ends: list[int] = []
    for c in rows:
        if not ends or c.start > ends[-1] + 30 * SECOND:
            ends.append(c.reach)
        else:
            ends[-1] = max(ends[-1], c.reach)
        cluster[c.line] = len(ends) - 1
    return Tag(day, rows, cluster, ends)


def load(root: Path) -> dict[str, Tag]:
    for name, digest in INPUTS:
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise SystemExit(f"SHA-256 mismatch: {name}")
    with (root / INPUTS[1][0]).open(encoding="utf-8-sig", newline="") as stream:
        dates = {
            r["codaNUM2018"]: datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
            for r in csv.DictReader(stream)
            if r["Date"]
        }
    tags: dict[str, list[Coda]] = defaultdict(list)
    votes: dict[str, Counter[date]] = defaultdict(Counter)
    with (root / INPUTS[0][0]).open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag, start, clicks = r["Tag"], ticks(r["TsTo"]), int(r["nClicks"])
            gaps = tuple(ticks(r[f"ICI{i}"]) for i in range(1, min(clicks, 41)))
            reach, known = start, 1
            for gap in gaps:
                if gap <= 0:
                    break
                reach += gap
                known += 1
            ipis = [v for i in range(1, 41) if 0 < (v := Fraction(r[f"IPI{i}"] or "0")) != 65535]
            focal = bool(Fraction(r["Focal"])) if r["Focal"] else None
            tags[tag].append(
                Coda(
                    line,
                    start,
                    reach,
                    clicks <= 40 and known == clicks,
                    focal,
                    (r["REC"], int(r["Whale"])),
                    clicks,
                    gaps,
                    median(ipis) if ipis else None,
                )
            )
            if r["codaNUM2018"] in dates:
                votes[tag][dates[r["codaNUM2018"]]] += 1
    result = {tag: make_tag(votes[tag].most_common(1)[0][0], rows) for tag, rows in tags.items()}
    assert all(result[tag].day.year == 2016 for tag in ("sw115b", "sw133b", "sw134a"))
    return result


def duplicates(tags: dict[str, Tag]) -> tuple[set[int], set[int]]:
    groups: dict[tuple[date, int], list[tuple[str, Coda]]] = defaultdict(list)
    for name, tag in tags.items():
        for c in tag.rows:
            groups[tag.day, c.clicks].append((name, c))
    parent, extended = set(), set()
    for group in groups.values():
        for (tag, a), (other, b) in combinations(group, 2):
            if tag != other and all(abs(x - y) <= SECOND // 500 for x, y in zip(a.gaps, b.gaps, strict=True)):
                extended.update((a.line, b.line))
                if a.focal or b.focal:
                    parent.update((a.line, b.line))
    return parent, extended


def classify(tags: dict[str, Tag], parent_flags: set[int]) -> dict[int, str]:
    classes = {}
    for tag in tags.values():
        ipis = [c.ipi for c in tag.rows if c.focal and c.line not in parent_flags and c.ipi is not None]
        signature = median(ipis) if len(ipis) >= 10 else None
        for c in tag.rows:
            if c.focal is False:
                if signature is None or c.ipi is None:
                    classes[c.line] = "unknown"
                else:
                    classes[c.line] = "near" if abs(c.ipi - signature) <= NEAR_BAND else "far"
    return classes


def make_timeline(
    tag: Tag, classes: dict[int, str], keep: frozenset[str], flags: set[int], censor_removed: bool
) -> Timeline:
    voices: dict[Voice, list[Coda]] = defaultdict(list)
    wearer_starts, wearer_ends, other_starts = [], [], []
    flag_starts, flag_reaches, blocked, removed = [], [], [], []
    for c in tag.rows:
        flagged = c.line in flags
        if flagged:
            flag_starts.append(c.start)
            flag_reaches.append(max(c.reach, flag_reaches[-1]) if flag_reaches else c.reach)
        if c.focal:
            if not c.complete:
                blocked.append(c.reach)
            if not flagged:
                wearer_starts.append(c.start)
                if c.complete:
                    wearer_ends.append(c.reach)
        elif c.focal is False:
            if classes[c.line] in keep:
                voices[c.voice].append(c)
                if not flagged:
                    other_starts.append(c.start)
            elif censor_removed:
                removed.append(c.start)
    blocked.sort()
    wearer_ends.sort()
    silences = []
    voice_starts = {voice: [c.start for c in codas if c.line not in flags] for voice, codas in voices.items()}
    for voice, codas in voices.items():
        for i, c in enumerate(codas):
            if not c.complete or c.line in flags:
                continue
            origin, cluster = c.reach, tag.cluster[c.line]
            nxt = codas[i + 1] if i + 1 < len(codas) else None
            if nxt is not None and nxt.start <= origin:
                continue
            flag = bisect_right(flag_starts, origin)
            if flag and flag_reaches[flag - 1] >= origin - MINUTE:
                continue
            block = bisect_right(blocked, origin)
            if block and origin < blocked[block - 1] + 3 * SECOND:
                continue
            stop, event = min(origin + MINUTE, tag.cluster_ends[cluster]), False
            if nxt is not None and tag.cluster[nxt.line] == cluster and nxt.start <= stop:
                stop, event = nxt.start, True
            if flag < len(flag_starts) and flag_starts[flag] < stop:
                stop, event = flag_starts[flag], False
            if block < len(blocked) and blocked[block] <= stop:
                stop, event = blocked[block], False
            # A flagged target excludes only if follow-up still reaches it.
            if nxt is not None and nxt.line in flags and nxt.start <= stop:
                continue
            cut = bisect_right(removed, origin)
            if cut < len(removed) and removed[cut] < stop:
                stop, event = removed[cut], False
            if stop > origin:
                silences.append(Silence(voice, origin, stop - origin, event))
    return Timeline(tag.day, silences, wearer_starts, wearer_ends, other_starts, voice_starts)


def cohort(
    tags: dict[str, Tag],
    classes: dict[int, str],
    keep: frozenset[str],
    flags: set[int],
    *,
    censor_removed: bool = False,
) -> list[Timeline]:
    return [make_timeline(tag, classes, keep, flags, censor_removed) for tag in tags.values()]


def risk_sets(
    timeline: Timeline, *, by_voice: bool, end_lag: int, rate: bool
) -> Iterator[tuple[list[list[float]], np.ndarray]]:
    strata: dict[Voice | None, list[Silence]] = defaultdict(list)
    for s in timeline.silences:
        strata[s.voice if by_voice else None].append(s)
    ws, we, others = timeline.wearer_starts, timeline.wearer_ends, timeline.other_starts
    logs = np.log1p(np.arange(max(len(ws), len(others)) + 1)).tolist()
    count = bisect_right

    def covariates(s: Silence, elapsed: int) -> list[float]:
        t = s.origin + elapsed
        left, lag1 = t - MINUTE, t - SECOND
        own = timeline.voice_starts[s.voice]
        own_t = count(own, t)
        r = own_t - count(own, left)
        others_t = count(others, t)
        w1 = count(ws, lag1)
        row = [
            count(ws, t) > w1,
            count(we, t - end_lag) > count(we, t - 2 * SECOND),
            logs[w1 - count(ws, left)],
            logs[others_t - count(others, left) - r],
            others_t - count(others, lag1) > own_t - count(own, lag1),
        ]
        if rate:
            row.append(logs[r])
        return row

    for silences in strata.values():
        for elapsed in sorted({s.elapsed for s in silences if s.event}):
            at_risk = [s for s in silences if s.elapsed >= elapsed]
            rows = [covariates(s, elapsed) for s in at_risk]
            targets = [row for s, row in zip(at_risk, rows, strict=True) if s.event and s.elapsed == elapsed]
            yield rows, np.r_[np.sum(targets, axis=0), len(targets)]


@dataclass(frozen=True)
class Design:
    day: date
    x: np.ndarray
    bounds: np.ndarray
    sizes: np.ndarray
    events: np.ndarray
    observed: np.ndarray
    expected: np.ndarray


def design(timelines: list[Timeline], *, by_voice: bool = True, end_lag: int = 0, rate: bool = False) -> list[Design]:
    dates: dict[date, list[tuple[list[list[float]], np.ndarray]]] = defaultdict(list)
    for timeline in timelines:
        if any(s.event for s in timeline.silences):
            dates[timeline.day].extend(risk_sets(timeline, by_voice=by_voice, end_lag=end_lag, rate=rate))
    result = []
    for day, sets in sorted(dates.items()):
        x = np.concatenate([rows for rows, _ in sets])
        sizes = np.array([len(rows) for rows, _ in sets])
        bounds = np.r_[0, sizes.cumsum()[:-1]]
        targets = np.array([target for _, target in sets])
        events = targets[:, -1]
        expected = events @ (np.add.reduceat(x[:, :2], bounds, axis=0) / sizes[:, None])
        result.append(Design(day, x, bounds, sizes, events, targets[:, :-1].sum(axis=0), expected))
    return result


def fit(blocks: list[Design], columns: slice | list[int] = slice(None)) -> np.ndarray:
    data = [(d, d.x[:, columns], d.observed[columns]) for d in blocks]
    width = data[0][1].shape[1]
    beta = np.zeros(width)
    for _ in range(100):
        gradient = -beta
        information = np.eye(width)
        for d, x, observed in data:
            eta = x @ beta
            peak = np.maximum.reduceat(eta, d.bounds)
            weights = np.exp(eta - np.repeat(peak, d.sizes))
            totals = np.add.reduceat(weights, d.bounds)
            mean = np.add.reduceat(weights[:, None] * x, d.bounds, axis=0) / totals[:, None]
            gradient += observed - d.events @ mean
            w = weights * np.repeat(d.events / totals, d.sizes)
            information += x.T @ (w[:, None] * x) - mean.T @ (d.events[:, None] * mean)
        step = np.linalg.solve(information, gradient)
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            return beta
    raise RuntimeError("Cox fit did not converge")


def held_out(d: Design, beta: np.ndarray) -> float:
    eta = d.x @ beta
    peak = np.maximum.reduceat(eta, d.bounds)
    normalizers = peak + np.log(np.add.reduceat(np.exp(eta - np.repeat(peak, d.sizes)), d.bounds))
    return float(d.observed @ beta - d.events @ normalizers)


def jackknife(blocks: list[Design], beta: np.ndarray, cue: int) -> tuple[tuple[float, float], list[np.ndarray]]:
    deleted = [fit(blocks[:i] + blocks[i + 1 :]) for i in range(len(blocks))]
    values = np.array([b[cue] for b in deleted])
    n = len(values)
    se = sqrt((n - 1) / n * np.sum((values - values.mean()) ** 2))
    return (exp(beta[cue] - 1.96 * se), exp(beta[cue] + 1.96 * se)), deleted


def totals(timelines: list[Timeline]) -> tuple[int, int]:
    return sum(len(t.silences) for t in timelines), sum(s.event for t in timelines for s in t.silences)


def score(
    name: str, timelines: list[Timeline], blocks: list[Design], *, cue: int = 1, forecast: bool = False
) -> tuple[int, float, np.ndarray, float, float, float]:
    silences, events = totals(timelines)
    observed = int(sum(b.observed[cue] for b in blocks))
    expected = sum(b.expected[cue] for b in blocks)
    beta = fit(blocks)
    hr = exp(beta[cue])
    (low, high), deleted = jackknife(blocks, beta, cue)
    coefficient_names = "z,c,w,o,q,r" if len(beta) == 6 else "z,c,w,o,q"
    coefficients = ",".join(f"{v:.6f}" for v in beta)
    print(
        f"{name} silences={silences} starts={events} cue={'zc'[cue]} O={observed} E_own={expected:.6f} "
        f"beta({coefficient_names})=[{coefficients}] HR={hr:.6f} CI={low:.6f}–{high:.6f}"
    )
    if forecast:
        gains, counts = [], []
        for i, d in enumerate(blocks):
            base = np.insert(fit(blocks[:i] + blocks[i + 1 :], [0, 2, 3, 4]), 1, 0.0)
            gain = held_out(d, deleted[i]) - held_out(d, base)
            count = int(d.events.sum())
            gains.append(gain)
            counts.append(count)
            print(
                f"held_out {d.day} starts={count} gain={gain / count:+.8f}"
                + (" (below 10 starts)" if count < 10 else "")
            )
        dominant = max(range(len(counts)), key=counts.__getitem__)
        print(f"held_out pooled starts={sum(counts)} gain={sum(gains) / sum(counts):+.8f}")
        print(f"without {blocks[dominant].day} starts_removed={counts[dominant]} c={deleted[dominant][1]:+.6f}")
    return observed, expected, beta, hr, low, high


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args()
    tags = load(args.data_dir)
    parent_flags, strict_flags = duplicates(tags)
    assert len(parent_flags) == 457, len(parent_flags)
    classes = classify(tags, parent_flags)
    all_classes = frozenset(("near", "far", "unknown"))
    far = frozenset(("far",))
    all_voices = cohort(tags, classes, all_classes, parent_flags)
    not_near = cohort(tags, classes, all_classes - {"near"}, parent_flags)
    for name, timelines, by_voice, target_counts, target_o, target_e, target in (
        (
            "anchor-all-tag",
            all_voices,
            False,
            (1774, 1617),
            275,
            "156.3488",
            ("0.711644", "-0.419522", "-0.097600", "-0.065570", "0.296140"),
        ),
        ("anchor-all-voice", all_voices, True, (1774, 1617), 275, "183.5428", ("1.9233", "1.0288", "3.5954")),
        ("anchor-not-near-voice", not_near, True, (1156, 1003), 139, "113.5446", ("1.3766", "0.8249", "2.2971")),
    ):
        o, e, beta, hr, low, high = score(name, timelines, design(timelines, by_voice=by_voice), cue=0)
        values = tuple(f"{v:.4f}" for v in (hr, low, high)) if by_voice else tuple(f"{v:.6f}" for v in beta)
        if (totals(timelines), o, f"{e:.4f}", values) != (target_counts, target_o, target_e, target):
            raise SystemExit("failed instrument: anchor mismatch")
    primary = cohort(tags, classes, far, parent_flags)
    silences, starts = totals(primary)
    voices = sum(len({s.voice for s in t.silences}) for t in primary)
    dates = len({t.day for t in primary if t.silences})
    print(f"primary cohort silences={silences} starts={starts} voices={voices} dates={dates}")
    if (silences, starts, voices, dates) != (1106, 957, 137, 12):
        raise SystemExit("failed instrument: primary cohort count mismatch")
    if args.gate:
        return
    score("primary", primary, design(primary), forecast=True)
    for name, timelines, end_lag, rate in (
        ("1-all", all_voices, 0, False),
        ("1-near", cohort(tags, classes, frozenset(("near",)), parent_flags), 0, False),
        ("2-end-lag", primary, SECOND // 4, False),
        ("3-own-rate", primary, 0, True),
        ("4-censor-removed", cohort(tags, classes, far, parent_flags, censor_removed=True), 0, False),
        ("5-strict-duplicates", cohort(tags, classes, far, strict_flags), 0, False),
    ):
        score(name, timelines, design(timelines, end_lag=end_lag, rate=rate))


if __name__ == "__main__":
    main()
