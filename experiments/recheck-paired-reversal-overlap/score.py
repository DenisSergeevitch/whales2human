"""Reconstruct T-2941 and audit the pressure support of within-tag rotations."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from json import dumps
from math import floor
from pathlib import Path
from runpy import run_path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
PAIRS = (("078a", "078c", "-2466.838"), ("090a", "090b", "-1449.715"),
         ("091a", "091b", "-2000.202"))
TAGS = tuple(tag for left, right, _ in PAIRS for tag in (left, right))
DATES = tuple(left[:3] for left, _, _ in PAIRS)
BOUNDS = dict(zip(TAGS, ((0, 35538), (0, 36143), (0, 36851),
                         (0, 32423), (0, 31504), (5373, 29500))))
BREAKS = {"078c": 163460, "091a": 64320}
GAP_LIMIT = Decimal(".002000000001")
SUPPORTS = {"footprint": ((-99, 51),), "history": ((-99, 1),),
            "outcome": ((1, 51),), "medians": ((-99, -89), (-59, -39), (-9, 11), (41, 51))}
BASELINE = (.090786, .090331, .089279, .089493)


@dataclass(frozen=True)
class Mark:
    line: int
    start: Decimal
    gaps: tuple
    role: str

    @property
    def end(self):
        return self.start + sum(self.gaps)


@dataclass(frozen=True)
class Case:
    tag: str
    a_line: int
    b_line: int
    start: Decimal
    t: int
    w: float
    b: float
    c: float
    y: float
    flag: bool

    @property
    def date(self):
        return self.tag[:3]

    @property
    def risk(self):
        return abs(self.c) < .50 or self.b * self.c < 0

    @property
    def event(self):
        return self.c * self.y < 0


def verify_inputs(table, sensor_dir):
    paths = {"retagged table": table}
    paths.update((f"sw15_{tag}prh10.mat", sensor_dir / f"sw15_{tag}prh10.mat") for tag in TAGS)
    pins = {}
    for line in (HERE / "plan.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and len(line.split(" | ")[1].removesuffix(" |")) == 64:
            _, name, digest, *_ = line.split("|")
            pins[name.strip()] = digest.strip()
    for name, path in paths.items():
        if sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(f"Input hash mismatch: {name}")
    return {tag: paths[f"sw15_{tag}prh10.mat"] for tag in TAGS}


def annotations(table):
    from csv import DictReader

    marks = {tag: [] for tag in TAGS}
    with table.open(newline="", encoding="utf-8") as source:
        for line, row in enumerate(DictReader(source), 2):
            tag = row["Tag"][2:]
            if tag not in marks:
                continue
            n = int(row["nClicks"])
            if not 3 <= n <= 41:
                continue
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, n))
            if min(gaps) <= 0:
                continue
            focal, whale = row["Focal"], row["Whale"]
            role = "A" if (focal, whale) == ("1.0", "1") else (
                "B" if focal == "0.0" and whale not in {"", "1"} else "?")
            marks[tag].append(Mark(line, Decimal(row["TsTo"]), gaps, role))
    return marks


def link(left, right, offset):
    degree, disputed, edges = Counter(), set(), []
    for a, b in product(left, right):
        if len(a.gaps) != len(b.gaps):
            continue
        if any(abs(x - y) > GAP_LIMIT for x, y in zip(a.gaps, b.gaps)):
            continue
        if a.role == b.role == "A":
            disputed.update((a.line, b.line))
        if max(abs(b.start - a.start - offset), abs(b.end - a.end - offset)) <= Decimal(".5"):
            edges.append((a, b))
            degree.update((a.line, b.line))
    credited = all(any(m.role == "A" for m in marks) for marks in (left, right))
    counts = Counter(edges=len(edges))
    links = []
    for a, b in edges:
        if max(degree[a.line], degree[b.line]) > 1:
            counts["ambiguous"] += 1
        elif not credited or {a.role, b.role} != {"A", "B"}:
            counts["roles"] += 1
        elif a.line in disputed or b.line in disputed:
            counts["disputed"] += 1
        elif len(a.gaps) != 4:
            counts["other_clicks"] += 1
        else:
            links.append((a, b))
    return links, dict(counts)


def displacement(depth, k):
    if k < 49 or k >= len(depth):
        return None
    window = depth[k - 49:k + 1]
    if not np.isfinite(window).all():
        return None
    return float(np.median(window[-10:]) - np.median(window[:10]))


def cohort(table, paths):
    reader = run_path(str(HERE.parents[1] / "tools" / "s06.py"))["loadmat"]
    marks = annotations(table)
    depths = {}
    for tag, path in paths.items():
        data = reader(path, repair=("faults", "end"), squeeze_me=True, variable_names=["p", "fs"])
        if data["fs"] != 10:
            raise ValueError(f"Expected 10 Hz for {tag}")
        lo, hi = BOUNDS[tag]
        depth = data["p"].astype(float)
        depth[:10 * lo] = depth[10 * hi:] = np.nan
        if tag in BREAKS:
            depth[BREAKS[tag]] = np.nan
        depths[tag] = depth
    cases, exclusions = [], {}
    for left, right, offset in PAIRS:
        links, counts = link(marks[left], marks[right], Decimal(offset))
        pressure_losses = Counter()
        for a, b in links:
            tag = right
            if a.role == "B":
                a, b, tag = b, a, left
            flag = b.gaps[-1] > b.gaps[-2]
            if flag != (a.gaps[-1] > a.gaps[-2]):
                pressure_losses["flag_disagreement"] += 1
                continue
            t = floor(10 * (b.end + 1))
            depth = depths[tag]
            history = tuple(displacement(depth[:t + 1], t + shift) for shift in (-100, -50, 0))
            assert history == tuple(displacement(depth, t + shift) for shift in (-100, -50, 0))
            if None in history:
                pressure_losses["history"] += 1
                continue
            if 0 in history[1:]:
                pressure_losses["zero_history"] += 1
                continue
            y = displacement(depth, t + 50)
            if y is None:
                pressure_losses["followup"] += 1
                continue
            cases.append(Case(tag, a.line, b.line, b.start, t, *history, y, flag))
        exclusions[left[:3]] = {**counts, **pressure_losses}
    return cases, exclusions


def rotate(groups, k, disjoint=False):
    for group in groups.values():
        for i, row in enumerate(group):
            donor = group[(i - k) % len(group)]
            if not disjoint or abs(row.t - donor.t) >= 150:
                yield row, donor


def average(values):
    values = list(values)
    return sum(values) / len(values)


def fit(training):
    cells = {}
    pooled = Fraction(2 * sum(row.event for row, _ in training) + 1, 2 * (len(training) + 1))
    for risk in (False, True):
        group = [(row, donor) for row, donor in training if row.risk == risk]
        p = Fraction(2 * sum(row.event for row, _ in group) + 1, 2 * (len(group) + 1))
        for flag, rotated in product((False, True), repeat=2):
            matching = [row for row, donor in group if row.flag == flag]
            shifted = [row for row, donor in group if donor.flag == rotated]
            q = (sum(row.event for row in matching) + 10 * p) / (len(matching) + 10)
            r = (sum(row.event for row in shifted) + 10 * p) / (len(shifted) + 10)
            cells[risk, flag, rotated] = (p, q, pooled, r)
    return cells


def evaluate(pairs, verify=False):
    results = {}
    for date in DATES:
        train = [(row, donor) for row, donor in pairs if row.date != date]
        if not train:
            continue
        by_key = fit(train)
        for row, donor in pairs:
            if row.date != date:
                continue
            key = row.risk, row.flag, donor.flag
            forecasts = by_key[key]
            results[row.b_line] = forecasts, tuple((p - row.event) ** 2 for p in forecasts)
        if verify:
            from dataclasses import replace

            perturbed = [(replace(row, y=row.c if row.event else -row.c), donor)
                         if row.date == date else (row, donor) for row, donor in pairs]
            altered_training = [(row, donor) for row, donor in perturbed if row.date != date]
            assert by_key == fit(altered_training)
    return results


def scores(rows, errors):
    return tuple(average(errors[row.b_line][1][i] for row, _ in rows) for i in range(4))


def by_date(rows, errors):
    means = {}
    for date in DATES:
        subset = [(row, donor) for row, donor in rows if row.date == date and row.b_line in errors]
        if subset:
            means[date] = scores(subset, errors)
    return means


def overall(daily):
    return tuple(average(col) for col in zip(*daily.values())) if daily else ()


def gain(model_scores):
    return model_scores[1] - model_scores[3]


def as_floats(value):
    if isinstance(value, Fraction):
        return float(value)
    if isinstance(value, dict):
        return {str(k): as_floats(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [as_floats(item) for item in value]
    return value


def overlap(a, b, spans):
    return sum(max(0, min(a + hi, b + end) - max(a + lo, b + start))
               for (lo, hi), (start, end) in product(spans, repeat=2))


def composition(rows):
    return dict(Counter((row.tag, row.flag, donor.flag, row.event, row == donor) for row, donor in rows))


def counts(rows):
    return [len(rows), sum(row.flag for row, _ in rows), sum(donor.flag for _, donor in rows),
            sum(row.event for row, _ in rows)]


def components(groups):
    parts = []
    for tag, group in groups.items():
        end = None
        for row in sorted(group, key=lambda z: (z.t, z.b_line)):
            if end is None or row.t - 99 >= end:
                parts.append([])
            parts[-1].append(row)
            end = row.t + 51
    return parts


def summarize_rotations(groups, original_errors):
    diagnostics = {}
    acceptable = []
    for k in range(1, max(map(len, groups.values()))):
        retained = list(rotate(groups, k, disjoint=True))
        errors = evaluate(retained)
        daily = by_date(retained, errors)
        per_date = {date: counts([(row, donor) for row, donor in retained if row.date == date])
                    for date in DATES}
        n, true, rotated, _ = counts(retained)
        supported = (len(daily) == len(DATES) and min(true, n - true, rotated, n - rotated) >= 20
                     and all(0 < t < size and 0 < r < size for size, t, r, _ in per_date.values()))
        diagnostics[k] = {"coverage": per_date, "scores": daily, "supported": supported}
        if supported:
            acceptable.append(gain(overall(daily)))
    if acceptable:
        range_gains = (min(acceptable), median(acceptable), max(acceptable))
    else:
        range_gains = ()
    return diagnostics, {"n": len(acceptable), "range_gains": range_gains,
                         "positive": sum(g > 0 for g in acceptable),
                         "tied": sum(g == 0 for g in acceptable),
                         "negative": sum(g < 0 for g in acceptable),
                         "k1_frozen": by_date(list(rotate(groups, 1, disjoint=True)), original_errors)}


def audit(cases, exclusions, private=None):
    groups = defaultdict(list)
    for row in cases:
        groups[row.tag].append(row)
    for group in groups.values():
        group.sort(key=lambda row: (row.start, row.b_line))
    pairs = list(rotate(groups, 1))
    errors = evaluate(pairs, verify=True)
    daily = by_date(pairs, errors)
    means = overall(daily)
    got = tuple(round(float(value), 6) for value in means)
    observed = [counts([(row, donor) for row, donor in pairs if row.date == date])
                for date in DATES]
    if got != BASELINE or [(n, ev) for n, _, _, ev in observed] != [(6, 1), (72, 8), (45, 0)]:
        raise ValueError(f"Parent reproduction mismatch: {got} {observed}")
    retained = defaultdict(list)
    detailed = []
    spans_with_overlap = Counter()
    for row, donor in pairs:
        intersections = {name: overlap(row.t, donor.t, spans) for name, spans in SUPPORTS.items()}
        wrap = donor.start > row.start or (donor.start == row.start and donor.b_line > row.b_line)
        shared = intersections["footprint"] > 0
        retained["shared" if shared else "disjoint"].append((row, donor))
        spans_with_overlap[(row.date, row.event, wrap, row == donor,
                            *(ticks > 0 for ticks in intersections.values()))] += 1
        p, loss = errors[row.b_line]
        detailed.append({"row": asdict(row), "donor_b_line": donor.b_line,
                         "lag_ticks": donor.t - row.t, "intersections": intersections,
                         "event": row.event, "wrap": wrap, "p": p, "loss": loss})
    split = {}
    for label, subset in retained.items():
        split[label] = {"scores": by_date(subset, errors), "composition": composition(subset)}
        split[label]["contributions"] = {
            date: sum(gain(errors[row.b_line][1]) for row, _ in subset if row.date == date) / n
            for date, (n, *_rest) in zip(DATES, observed)}
    shared, disjoint = split["shared"]["scores"], split["disjoint"]["scores"]
    deltas = {d: gain(shared[d]) - gain(disjoint[d]) for d in DATES if d in shared and d in disjoint}
    blocks = components(groups)
    largest = min(blocks, key=lambda block: (-len(block), block[0].tag, block[0].t))
    removed = {row.b_line for row in largest}
    component_means = {date: overall({i: scores([(row, row) for row in part], errors)
                                      for i, part in enumerate(blocks) if part[0].date == date})
                       for date in DATES}
    rotations, rotation_summary = summarize_rotations(groups, errors)
    if private:
        private.write_text(dumps(detailed, default=str, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"parent": means, "parent_dates": daily, "counts": dict(zip(DATES, observed)),
            "parent_omit_date": {d: overall({k: v for k, v in daily.items() if k != d}) for d in DATES},
            "exclusions": exclusions, "overlap_groups": split, "shared_minus_disjoint": deltas,
            "difference_average": average(deltas.values()) if deltas else None,
            "overlap_counts": dict(spans_with_overlap),
            "singleton_omitted": by_date([(row, donor) for row, donor in pairs if row != donor], errors),
            "component_sizes": {d: sorted(len(b) for b in blocks if b[0].date == d) for d in DATES},
            "equal_components": component_means,
            "omit_largest": {"tag": largest[0].tag, "n": len(largest),
                             "scores": by_date([(r, d) for r, d in pairs if r.b_line not in removed], errors)},
            "rotation_summary": rotation_summary, "rotations": rotations}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retag_csv", type=Path)
    parser.add_argument("s06_dir", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    paths = verify_inputs(args.retag_csv, args.s06_dir)
    result = audit(*cohort(args.retag_csv, paths), args.private_cases)
    print(dumps(as_floats(result), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
