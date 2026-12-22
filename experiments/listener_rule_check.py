"""Usage: python3 -I experiments/listener_rule_check.py DATA_DIR [--gate | --addendum REMOTE_TSV]

Independent recount of listener-rule-plan.md and listener-rule-addendum.md. Written from those plans, the plans of T-465,
T-737, T-1056 and T-1068 and the result pages of the first two, without reading listener_rule*.py or the parents' code.
DATA_DIR holds S19A/ and S01/, checked by SHA-256. REMOTE_TSV is the table of measured remote pulse intervals printed by
listener_rule_addendum.py --remote-table; #1056's own recount verified that instrument. --gate prints the anchors and
counts only, --addendum the addendum's rows and splits. Nothing is written.
"""

import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from itertools import combinations, pairwise, takewhile
from math import exp, sqrt
from pathlib import Path
from statistics import median
from string import ascii_letters

import numpy as np

SECOND = 10**22
OWN, CUE, UNKNOWN = range(3)
DIST_OWN, DIST_CUE = Fraction(".05"), Fraction(".10")
type Pulse = Fraction | float
INPUTS = (
    ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
)


@dataclass(frozen=True)
class Coda:
    line: int
    start: int
    reach: int
    complete: bool
    focal: bool | None
    clicks: int
    gaps: tuple[int, ...]
    ipi: Pulse | None
    reliable: bool
    whale: int | None = None


@dataclass(frozen=True)
class Listener:
    date: date | str
    codas: list[Coda]
    roles: list[int]


@dataclass(frozen=True)
class Silence:
    origin: int
    length: int
    event: bool


def ticks(value: str) -> int:
    scaled = Fraction(value or "0") * SECOND
    assert scaled.denominator == 1, value
    return scaled.numerator


def load(root: Path) -> tuple[dict[str, list[Coda]], dict[str, date]]:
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
            known = list(takewhile(lambda gap: gap > 0, gaps))
            ipis = [v for i in range(1, 41) if 0 < (v := Fraction(r[f"IPI{i}"] or "0")) != 65535]
            assert all(v < 20 for v in ipis)  # On these inputs, both parents' IPI filters coincide.
            ipi = median(ipis) if ipis else None
            agree = sum(abs(v - ipi) <= DIST_OWN for v in ipis) if ipi is not None else 0
            focal = bool(Fraction(r["Focal"])) if r["Focal"] else None
            reliable = clicks >= 4 and bool(ipis) and 5 * agree >= 3 * len(ipis)
            tags[tag].append(
                Coda(
                    line,
                    start,
                    start + sum(known),
                    clicks <= 40 and len(known) == clicks - 1,
                    focal,
                    clicks,
                    gaps,
                    ipi,
                    reliable,
                    int(r["Whale"]),
                )
            )
            if r["codaNUM2018"] in dates:
                votes[tag][dates[r["codaNUM2018"]]] += 1
    tag_dates = {tag: votes[tag].most_common(1)[0][0] for tag in tags}
    assert all(tag_dates[tag].year == 2016 for tag in ("sw115b", "sw133b", "sw134a"))
    for codas in tags.values():
        codas.sort(key=lambda c: (c.start, c.line))
    return tags, tag_dates


def duplicate_flags(tags: dict[str, list[Coda]], dates: dict[str, date]) -> set[int]:
    groups: dict[tuple[date, int], list[tuple[str, Coda]]] = defaultdict(list)
    for tag, codas in tags.items():
        for c in codas:
            groups[dates[tag], c.clicks].append((tag, c))
    return {
        line
        for group in groups.values()
        for (tag, c), (other_tag, other) in combinations(group, 2)
        if tag != other_tag
        and (c.focal or other.focal)
        and all(abs(x - y) <= SECOND // 500 for x, y in zip(c.gaps, other.gaps, strict=True))
        for line in (c.line, other.line)
    }


def clusters(codas: list[Coda]) -> Iterator[tuple[list[Coda], int]]:
    if not codas:
        return
    first, reach = 0, codas[0].reach
    for i, c in enumerate(codas):
        if c.start > reach + 30 * SECOND:
            yield codas[first:i], reach
            first, reach = i, c.reach
        else:
            reach = max(reach, c.reach)
    yield codas[first:], reach


def reliable_ipis(codas: list[Coda]) -> list[Pulse]:
    return [c.ipi for c in codas if c.reliable and c.ipi is not None]


def centres(codas: list[Coda], *, remote: bool = False) -> Iterator[Pulse]:
    gap, width, own, cue = (
        (0.04, 0.035, 0.05, 0.10) if remote else (Fraction(".04"), Fraction(".035"), DIST_OWN, DIST_CUE)
    )
    values = sorted(reliable_ipis(codas))
    splits = [0, *(i for i in range(1, len(values)) if values[i] - values[i - 1] > gap), len(values)]
    voices = [(median(group), group) for a, b in pairwise(splits) if b - a >= 8 and (group := values[a:b])]
    for i, (centre, group) in enumerate(voices):
        if (
            median([abs(v - centre) for v in group]) <= width
            and all(abs(v - centre) >= cue for j, (v, _) in enumerate(voices) if j != i)
            and sum(abs(v - centre) <= own for v in values) >= 8
        ):
            yield centre


def classify(c: Coda, centre: Pulse) -> int:
    if not c.reliable or c.ipi is None:
        return UNKNOWN
    distance = abs(c.ipi - centre)
    own, cue = (0.05, 0.10) if isinstance(centre, float) else (DIST_OWN, DIST_CUE)
    return OWN if distance <= own else CUE if distance >= cue else UNKNOWN


def listener(day: date | str, codas: list[Coda], centre: Pulse, use_labels: bool = False) -> Listener:
    roles = [classify(c, centre) for c in codas]
    if use_labels:
        roles = [OWN if c.focal else CUE if role == CUE else UNKNOWN for c, role in zip(codas, roles, strict=True)]
    return Listener(day, codas, roles)


def study_rows(tags: dict[str, list[Coda]], dates: dict[str, date]) -> dict[str, list[Listener]]:
    rows: dict[str, list[Listener]] = {k: [] for k in ("B", "C", "D-wearer", "D-pure", "D-all", "B on D's clusters")}
    for tag, codas in tags.items():
        day = dates[tag]
        ref = reliable_ipis([c for c in codas if c.focal])
        if len(ref) >= 8:
            rows["B"].append(listener(day, codas, median(ref), use_labels=True))
            rows["C"].append(listener(day, codas, median(ref)))
        for cluster, _ in clusters(codas):
            for centre in centres(cluster):
                blind = listener(day, cluster, centre)
                own = [c for c, role in zip(cluster, blind.roles, strict=True) if role == OWN]
                wearers = sum(c.focal is True for c in own)
                rows["D-all"].append(blind)
                if 2 * wearers >= len(own):
                    rows["D-wearer"].append(blind)
                    rows["B on D's clusters"].append(listener(day, cluster, centre, use_labels=True))
                if 10 * wearers >= 9 * len(own):
                    rows["D-pure"].append(blind)
    return rows


def cut_unknown(origin: int, stop: int, starts: list[int]) -> int:
    i = bisect_right(starts, origin)
    return min(stop, starts[i]) if i < len(starts) else stop


def silences(subject: Listener, flags: set[int], joining: bool) -> list[Silence]:
    role_of = dict(zip((c.line for c in subject.codas), subject.roles, strict=True))
    known = [c for c in subject.codas if role_of[c.line] != UNKNOWN]
    unknown = [c.start for c in subject.codas if role_of[c.line] == UNKNOWN]
    flagged = [c for c in known if c.line in flags]
    flagged_starts = [c.start for c in flagged]
    # Prefix maximum reach tests intersection with the full lookback window.
    flagged_reach: list[int] = []
    for c in flagged:
        flagged_reach.append(max(c.reach, flagged_reach[-1]) if flagged_reach else c.reach)
    blocked = sorted(c.reach for c in known if role_of[c.line] == CUE and not c.complete)
    own = [c for c in known if role_of[c.line] == OWN]
    following = dict(zip((c.line for c in own), own[1:]))
    results = []
    for cluster, reach in clusters(known):
        last_start = cluster[-1].start
        for c in cluster:
            if role_of[c.line] != OWN or not c.complete or c.line in flags:
                continue
            origin = c.reach
            nxt = following.get(c.line)
            if nxt is not None and nxt.start <= origin:
                continue
            stop, event = min(origin + 60 * SECOND, reach), False
            if nxt is not None and nxt.start <= min(stop, last_start):
                stop, event = nxt.start, True
            i = bisect_right(blocked, origin)
            if i and origin < blocked[i - 1] + 7 * SECOND:
                continue
            if i < len(blocked) and blocked[i] <= stop:
                stop, event = blocked[i], False
            if not joining and nxt is not None and nxt.line in flags:
                continue
            i = bisect_right(flagged_starts, origin if joining else stop)
            if i and flagged_reach[i - 1] >= origin - 60 * SECOND:
                continue
            if joining and i < len(flagged_starts) and flagged_starts[i] <= stop:
                stop, event = flagged_starts[i], False
            if (cut := cut_unknown(origin, stop, unknown)) < stop:
                stop, event = cut, False
            if stop > origin:
                results.append(Silence(origin, stop - origin, event))
    return results


@dataclass(frozen=True)
class Risks:
    x: np.ndarray
    bounds: np.ndarray
    events: np.ndarray
    observed: np.ndarray


def risks(
    subject: Listener,
    cases: list[Silence],
    flags: set[int],
    joining: bool,
    anchor_split: bool,
    secondary: set[int] | None,
) -> Iterator[tuple[list[list[float]], np.ndarray]]:
    others = [c for c, role in zip(subject.codas, subject.roles, strict=True) if role == CUE]
    own = [c for c, role in zip(subject.codas, subject.roles, strict=True) if role == OWN]
    ends = sorted(c.reach for c in others if c.complete)
    starts = [c.start for c in others]
    own_ends = sorted(c.reach for c in own if c.complete and c.line not in flags)
    cue_ends, cue_starts = ends, starts
    if anchor_split:
        reference = [c.ipi for c in own if c.ipi is not None and (not joining or (c.complete and c.line not in flags))]
        centre = median(reference) if len(reference) >= (1 if joining else 10) else None

        def near(c: Coda) -> bool:
            return centre is not None and c.ipi is not None and abs(c.ipi - centre) <= DIST_CUE

        if joining:
            secondary = {c.line for c in others if near(c)}
        else:
            cue_ends = sorted(c.reach for c in others if c.complete and not near(c))
    if secondary is not None:
        if joining:
            cue_starts = [c.start for c in others if c.line not in secondary]
            secondary_edges = [c.start for c in others if c.line in secondary]
        else:
            cue_ends = sorted(c.reach for c in others if c.complete and c.line not in secondary)
            secondary_edges = sorted(c.reach for c in others if c.complete and c.line in secondary)
    logs = np.log1p(np.arange(len(subject.codas) + 1)).tolist()
    count = bisect_right

    def exposure(t: int) -> list[float]:
        left = t - 60 * SECOND
        end2 = t - 2 * SECOND
        w = logs[count(own_ends, t) - count(own_ends, left)]
        a = logs[count(ends, end2) - count(ends, left)]
        z_end = count(cue_ends, t) > count(cue_ends, end2)
        if joining:
            edge = t - SECOND
            b = logs[count(starts, edge) - count(starts, left)]
            row = [count(cue_starts, t) > count(cue_starts, edge), z_end, a, b, w]
        else:
            edge = end2
            row = [z_end, a, w]
        if secondary is not None:
            row.append(count(secondary_edges, t) > count(secondary_edges, edge))
        return row

    for elapsed in sorted({c.length for c in cases if c.event}):
        at_risk = [c for c in cases if c.length >= elapsed]
        x = [exposure(c.origin + elapsed) for c in at_risk]
        targets = [row for c, row in zip(at_risk, x, strict=True) if c.event and c.length == elapsed]
        yield x, np.r_[np.sum(targets, axis=0), len(targets)]


def design(
    subjects: list[Listener],
    cohorts: list[list[Silence]],
    flags: set[int],
    joining: bool,
    anchor_split: bool,
    secondary: list[set[int]] | None = None,
) -> tuple[list[Risks], np.ndarray, np.ndarray]:
    by_date: dict[date | str, list[tuple[list[list[float]], np.ndarray]]] = defaultdict(list)
    for i, (subject, cases) in enumerate(zip(subjects, cohorts, strict=True)):
        if any(c.event for c in cases):
            by_date[subject.date].extend(
                risks(subject, cases, flags, joining, anchor_split, secondary[i] if secondary is not None else None)
            )
    blocks = []
    columns = (0, -1) if secondary is not None else (0,)
    observed, expected = np.zeros(len(columns), dtype=int), np.zeros(len(columns))
    for day in sorted(by_date):
        groups = by_date[day]
        x = np.concatenate([risk for risk, _ in groups])
        # Breslow tie multiplicities equal the number of cases at each elapsed time.
        sizes = np.array([len(risk) for risk, _ in groups])
        bounds = np.r_[0, sizes.cumsum()[:-1]]
        targets = np.array([target[:-1] for _, target in groups])
        multiplicity = np.array([target[-1] for _, target in groups])
        for i, col in enumerate(columns):
            observed[i] += int(targets[:, col].sum())
            expected[i] += float(multiplicity @ (np.add.reduceat(x[:, col], bounds) / sizes))
        blocks.append(Risks(x, bounds, multiplicity, targets.sum(axis=0)))
    return blocks, observed, expected


def fit(blocks: list[Risks], width: int) -> np.ndarray:
    beta = np.zeros(width)
    for _ in range(100):
        gradient = -beta
        information = np.eye(width)
        for block in blocks:
            x, first, events = block.x, block.bounds, block.events
            sizes = np.diff(np.r_[first, len(x)])
            eta = x @ beta
            weights = np.exp(eta - np.repeat(np.maximum.reduceat(eta, first), sizes))
            totals = np.add.reduceat(weights, first)
            wx = weights[:, None] * x
            means = np.add.reduceat(wx, first, axis=0) / totals[:, None]
            gradient += block.observed - events @ means
            normalized = weights * np.repeat(events / totals, sizes)
            information += x.T @ (normalized[:, None] * x) - means.T @ (events[:, None] * means)
        step = np.linalg.solve(information, gradient)
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            return beta
    raise RuntimeError("Cox fit did not converge")


def measure(cases: list[list[Silence]]) -> tuple[int, int]:
    return sum(map(len, cases)), sum(c.event for cohort in cases for c in cohort)


def jackknife_ci(beta: float, deleted: np.ndarray) -> tuple[float, float]:
    n = len(deleted)
    se = sqrt((n - 1) / n * np.sum((deleted - deleted.mean()) ** 2)) if n else float("nan")
    return beta - 1.96 * se, beta + 1.96 * se


def score(
    name: str,
    subjects: list[Listener],
    cases: list[list[Silence]],
    flags: set[int],
    joining: bool,
    gate: bool = False,
    *,
    cue_split: tuple[tuple[str, str], list[set[int]]] | None = None,
) -> tuple[int, float, float]:
    anchor_split = name == "A'"
    blocks, observed, expected = design(
        subjects, cases, flags, joining, anchor_split, cue_split[1] if cue_split is not None else None
    )
    width = (5 if joining else 3) + ((anchor_split and joining) or cue_split is not None)
    beta = fit(blocks, width)
    hr = exp(beta[0])
    model = "T-737" if joining else "T-465"
    if gate:
        print(f"{name} {model} O={observed[0]} E_own={expected[0]:.6f} HR={hr:.6f}")
    else:
        deleted = np.array([fit(blocks[:i] + blocks[i + 1 :], width) for i in range(len(blocks))]).reshape(-1, width)
        n, events = measure(cases)
        end = f" end_HR={exp(beta[1]):.6f}" if joining else ""
        classes = (
            ((0, 0, ""),)
            if cue_split is None
            else ((0, 0, f" cue={cue_split[0][0]}"), (1, -1, f" cue={cue_split[0][1]}"))
        )
        for i, col, cue in classes:
            low, high = jackknife_ci(beta[col], deleted[:, col])
            print(
                f"{name} {model}{cue} silences={n} events={events} O={observed[i]} E_own={expected[i]:.6f} "
                f"beta={beta[col]:.6f} HR={exp(beta[col]):.6f} CI={exp(low):.6f}–{exp(high):.6f}{end}"
            )
        if cue_split is not None:
            difference = beta[0] - beta[-1]
            low, high = jackknife_ci(difference, deleted[:, 0] - deleted[:, -1])
            print(f"{name} {model} beta_difference={difference:.6f} CI=[{low:.6f}, {high:.6f}]")
    return int(observed[0]), float(expected[0]), hr


def gate_counts(name: str, subjects: list[Listener]) -> None:
    counts = Counter(
        (role, c.focal) for subject in subjects for c, role in zip(subject.codas, subject.roles, strict=True)
    )
    labels = ("own", "cue", "unknown")
    print(
        f"{name} listeners={len(subjects)} "
        + " ".join(f"{label}(wearer={counts[i, True]},other={counts[i, False]})" for i, label in enumerate(labels))
    )


@dataclass(frozen=True)
class CueClasses:
    subject: Listener
    scattered: set[int]

    def cues(self) -> Iterator[Coda]:
        return (c for c, role in zip(self.subject.codas, self.subject.roles, strict=True) if role == CUE)


def cue_classes(day: date | str, codas: list[Coda], *, remote: bool = False) -> Iterator[CueClasses]:
    peers = list(centres(codas, remote=remote))
    radius = 0.05 if remote else DIST_OWN
    for i, centre in enumerate(peers):
        subject = listener(day, codas, centre)
        scattered = {
            c.line
            for c, role in zip(codas, subject.roles, strict=True)
            if role == CUE
            and c.ipi is not None
            and not any(abs(c.ipi - other) <= radius for j, other in enumerate(peers) if j != i)
        }
        yield CueClasses(subject, scattered)


def tags_for_addendum(
    tags: dict[str, list[Coda]], dates: dict[str, date]
) -> tuple[list[tuple[CueClasses, int]], list[tuple[CueClasses, int]]]:
    other, wearer = [], []
    for tag, codas in tags.items():
        for bout, _ in clusters(codas):
            for group in cue_classes(dates[tag], bout):
                own = [c for c, role in zip(bout, group.subject.roles, strict=True) if role == OWN]
                labels = Counter(c.whale for c in own if c.whale is not None)
                label = min(labels, key=lambda x: (-labels[x], x))
                is_wearer = 2 * sum(c.focal is True for c in own) >= len(own)
                (wearer if is_wearer else other).append((group, label))
    return other, wearer


def remote_for_addendum(path: Path) -> list[CueClasses]:
    recordings: dict[str, list[Coda]] = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream, delimiter="\t"), 2):
            clicks = row["click_times_s"].split()
            recordings[row["recording"]].append(
                Coda(
                    line,
                    ticks(clicks[0]),
                    ticks(clicks[-1]),
                    True,
                    None,
                    len(clicks),
                    (),
                    float(row["ipi_ms"]),
                    row["reliable"] == "1",
                )
            )
    groups = []
    for name, codas in recordings.items():
        codas.sort(key=lambda c: (c.start, c.line))
        encounter = name.partition("-")[2].rstrip(ascii_letters)
        groups.extend(cue_classes(encounter, codas, remote=True))
    return groups


def count_tag_cues(name: str, labelled: list[tuple[CueClasses, int]]) -> None:
    counts = Counter(
        (c.line in group.scattered, c.whale == label, c.focal) for group, label in labelled for c in group.cues()
    )
    non_wearer = sum(n for (_, _, focal), n in counts.items() if focal is False)
    same_non_wearer = sum(n for (_, same, focal), n in counts.items() if same and focal is False)
    print(f"{name} listeners={len(labelled)} own_label_non_wearer_cues={same_non_wearer}/{non_wearer}")
    for scattered, stand_in in ((False, "another_voice"), (True, "scattered")):
        fields = " ".join(
            f"{relation}_{role}={counts[scattered, same, focal]}"
            for same, relation in ((False, "other_label"), (True, "own_label"))
            for focal, role in ((True, "wearer"), (False, "non_wearer"))
        )
        total = sum(n for (s, _, _), n in counts.items() if s == scattered)
        same_total = sum(n for (s, same, _), n in counts.items() if s == scattered and same)
        print(f"{name} cue={stand_in} own_label_cues={same_total}/{total} {fields}")


def labels_as_roles(group: CueClasses, label: int) -> Listener:
    subject = group.subject
    return replace(
        subject,
        roles=[
            OWN if c.whale == label else CUE if role == CUE else UNKNOWN
            for c, role in zip(subject.codas, subject.roles, strict=True)
        ],
    )


def censor_scattered(group: CueClasses) -> Listener:
    subject = group.subject
    return replace(
        subject,
        roles=[
            UNKNOWN if c.line in group.scattered else role for c, role in zip(subject.codas, subject.roles, strict=True)
        ],
    )


def run_addendum(tags: dict[str, list[Coda]], dates: dict[str, date], flags: set[int], remote: Path) -> None:
    t0, wearer = tags_for_addendum(tags, dates)
    r0 = remote_for_addendum(remote)
    count_tag_cues("T0", t0)
    count_tag_cues("D-wearer", wearer)
    scattered = sum(len(g.scattered) for g in r0)
    another = sum(g.subject.roles.count(CUE) for g in r0) - scattered
    print(
        f"R0 listeners={len(r0)} encounters={len({g.subject.date for g in r0})} "
        f"cues_another_voice={another} cues_scattered={scattered}"
    )
    if (len(t0), len(r0), another, scattered) != (42, 27, 544, 848):
        raise SystemExit("failed instrument: addendum gate count mismatch")

    t_groups = [g for g, _ in t0]
    rows = {
        "T0": ([g.subject for g in t_groups], flags),
        "R0": ([g.subject for g in r0], set()),
        "T1": ([labels_as_roles(g, label) for g, label in t0], flags),
        "T2": ([censor_scattered(g) for g in t_groups], flags),
        "R2": ([censor_scattered(g) for g in r0], set()),
    }
    anchors = {
        ("T0", False): (36, None, "0.569745"),
        ("T0", True): (71, None, "1.706093"),
        ("R0", False): (20, "33.03", "0.437"),
        ("R0", True): (26, "25.425056", "1.114375"),
    }
    splits = {
        "T0": [
            (
                "T0-label",
                ("another_label", "own_label"),
                [{c.line for c in g.cues() if c.whale == label} for g, label in t0],
            )
        ],
        "R0": [],
    }
    for name, groups in (("T0", t_groups), ("R0", r0)):
        splits[name].append((f"{name}-stand-in", ("another_voice", "scattered"), [g.scattered for g in groups]))

    anchor_cases: dict[tuple[str, bool], list[list[Silence]]] = {}
    for name, (subjects, row_flags) in rows.items():
        for joining in (False, True):
            cases = [silences(s, row_flags, joining) for s in subjects]
            o, e, hr = score(name, subjects, cases, row_flags, joining)
            if (name, joining) in anchors:
                anchor_cases[name, joining] = cases
                want_o, want_e, want_hr = anchors[name, joining]
                if (
                    o != want_o
                    or f"{hr:.{len(want_hr.partition('.')[2])}f}" != want_hr
                    or (want_e is not None and f"{e:.{len(want_e.partition('.')[2])}f}" != want_e)
                    or (name == "R0" and measure(cases) != (321, 192))
                ):
                    raise SystemExit("failed instrument: addendum anchor mismatch")
    for name, specifications in splits.items():
        subjects, row_flags = rows[name]
        for joining in (False, True):
            cases = anchor_cases[name, joining]
            for split_name, classes, secondary in specifications:
                score(split_name, subjects, cases, row_flags, joining, cue_split=(classes, secondary))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--addendum", type=Path, metavar="REMOTE_TSV")
    args = parser.parse_args()
    assert cut_unknown(10, 20, [9, 10, 15, 20]) == 15 and cut_unknown(10, 20, [10, 20]) == 20
    tags, dates = load(args.data_dir)
    flags = duplicate_flags(tags, dates)
    assert len(flags) == 457, len(flags)
    eligible = {tag: codas for tag, codas in tags.items() if any(c.focal is not None for c in codas)}
    if args.addendum is not None:
        run_addendum(eligible, dates, flags, args.addendum)
        return
    anchors = [Listener(dates[tag], codas, [OWN if c.focal else CUE for c in codas]) for tag, codas in eligible.items()]
    models = [(joining, [silences(subject, flags, joining) for subject in anchors]) for joining in (False, True)]
    targets = ((135, "157.54", "0.781"), (262, "135.90", "2.54"), (110, "110.97", "0.946"), (160, "90.57", "2.14"))
    for (name, (joining, cases)), (obs, exp_at, hr_at) in zip(
        ((name, model) for name in ("A", "A'") for model in models), targets, strict=True
    ):
        o, e, hr = score(name, anchors, cases, flags, joining, args.gate)
        # Compare published rounded figures; the full-precision fit is printed unchanged.
        hr_display = Decimal(f"{hr:.4f}").quantize(Decimal(hr_at), rounding=ROUND_HALF_UP)
        if (o, f"{e:.2f}", hr_display) != (obs, exp_at, Decimal(hr_at)):
            raise SystemExit("failed instrument: anchor mismatch")
    for name, subjects in study_rows(eligible, dates).items():
        gate_counts(name, subjects)
        for joining in (False, True):
            cohorts = [silences(subject, flags, joining) for subject in subjects]
            if args.gate:
                n, events = measure(cohorts)
                print(f"{name} {'T-737' if joining else 'T-465'} silences={n} events={events}")
            else:
                score(name, subjects, cohorts, flags, joining)


if __name__ == "__main__":
    main()
