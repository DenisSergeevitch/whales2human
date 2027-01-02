"""Third-form forecast on spent S19A annotations. See plan.md."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from math import log
from pathlib import Path
from statistics import mean

import numpy as np

SECOND = 1_000_000
GROUPS = ["106a", "114b 100b 133a 134a", "119b 091b 097a", "061b", "078a 085a 090b", "103a", "115b"]
GROUP = {tag: i for i, tags in enumerate(GROUPS, 1) for tag in tags.split()}


def read(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unrecognized input: {Path(path).name}")
    with open(path, encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def micros(s):
    return round(Decimal(s or "0") * SECOND)


@dataclass(frozen=True)
class Mark:
    line: int
    start: int
    role: int
    form: str
    count: int
    gaps: tuple
    clicks: tuple
    valid: bool

    @property
    def end(self):
        return self.clicks[-1]


def streams(path, field):
    raw = dict(
        enumerate(read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2)
    )
    bounds = {
        r["tag"][-4:]: (micros(r["on_whale_s"]), micros(r["off_whale_s"]))
        for r in read(
            "experiments/behaviour-labels/deployments.csv",
            "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
        )
    }
    bad = set()
    for r in read(
        "tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    ):
        if r["table"] == "S19A":
            i, j = int(r["line"]), int(r["other_line"])
            if raw[i]["Focal"] == raw[j]["Focal"] == "1.0":
                bad.update((i, j))
    result = defaultdict(list)
    for i, r in raw.items():
        tag = r["Tag"][-4:]
        if tag not in GROUP:
            continue
        start = micros(r["TsTo"])
        section = sum(start >= b * SECOND for b in (15000, 24000)) if tag == "061b" else 0
        key = tag, r["REC"], r["Bout"], section
        count = int(r["nClicks"])
        gaps = tuple(micros(r[f"ICI{k}"]) for k in range(1, min(41, count)))
        clicks = tuple(accumulate(gaps, initial=start))
        form = r[field].strip()
        on, off = bounds[tag]
        valid = (
            2 <= count <= 41
            and all(15000 <= g <= 600000 for g in gaps)
            and bool(form)
            and "NOISE" not in form.upper()
            and on <= start <= clicks[-1] <= off
            and i not in bad
        )
        result[key].append(Mark(i, start, int(r["Whale"]), form, count, gaps, clicks, valid))
    for marks in result.values():
        marks.sort(key=lambda m: (m.start, m.line))
    return result


def conflict(m, rows, strict):
    for n in rows:
        if m == n:
            continue
        if strict and n.start <= m.end and m.start <= n.end:
            return True
        if (
            abs(n.start - m.start) <= 2 * SECOND
            and m.count == n.count
            and all(abs(a - b) <= 2000 for a, b in zip(m.gaps, n.gaps))
        ):
            return True
        if (
            n.start <= m.end + 2000
            and m.start <= n.end + 2000
            and any(abs(a - b) <= 2000 for a in m.clicks for b in n.clicks)
        ):
            return True
    return False


def transition(a, b):
    return a.valid and b.valid and a.end < b.start <= a.start + 15 * SECOND


def habit(history, stop):
    total = repeats = 0
    run = 1
    for a, b in pairwise(history):
        if transition(a, b) and b.end < stop:
            total += 1
            if a.form == b.form:
                repeats += 1
                run += 1
                continue
        run = 1
    return (repeats + 1) / (total + 2), log(run)


def issue(rows, i, strict, rejected):
    u, v = rows[i - 1 : i + 1]
    if (
        u.role == v.role
        or not u.valid
        or not v.valid
        or u.end >= v.start
        or v.start - u.start > 10 * SECOND
        or u.form == v.form
    ):
        rejected["adjacent"] += 1
        return
    b = [m for m in rows[:i] if m.role == u.role]
    a = [m for m in rows[:i] if m.role == v.role]
    if len(b) < 2 or not a or not transition(b[-2], u) or not transition(a[-1], v):
        rejected["history"] += 1
        return
    q, w = b[-2], a[-1]
    if q.form != u.form:
        rejected["no run"] += 1
        return
    t = v.end + 600000
    seen = [m for m in rows if m.start < t]
    if any(conflict(m, seen, strict) for m in (q, u, w, v)):
        rejected["conflict"] += 1
        return
    if any(m != v and m.end >= v.start for m in seen):
        rejected["busy"] += 1
        return
    prior = [m.form for m in rows[:i] if m.valid and m.end < v.start]
    recent = [m for m in rows[:i] if m.start >= v.start - 10 * SECOND]
    ha, ra = habit(a, v.start)
    hb, rb = habit(b, v.start)
    known = len(b) >= 3 and transition(b[-3], q)
    switch = v.form != w.form
    features = [prior.count(m.form) / len(prior) for m in (u, v)]
    features.extend([ha, hb, ra, rb, known and b[-3].form != q.form, known])
    features.extend(log((y.start - x.start) / SECOND) for x, y in ((q, u), (w, v), (u, v)))
    for m in (u, v):
        features.extend([(m.end - m.start) / SECOND, mean(m.gaps) / SECOND])
    features.extend(
        [
            len(recent),
            sum(m.role == u.role for m in recent),
            u.role == 1,
            v.role == 1,
            switch,
            switch * ha,
        ]
    )
    return t, (q, u, w, v), features


def outcome(rows, t, u, v, strict):
    x = next((m for m in rows if m.role == u.role and t <= m.start <= t + 10 * SECOND), None)
    if x is None:
        return ("gap" if rows[-1].start >= t + 10 * SECOND else "edge"), 0
    if not x.valid or conflict(x, rows, strict) or (strict and x.start < t + 600000):
        return "unclear", x.line
    return ("keep" if x.form == u.form else "copy" if x.form == v.form else "third"), x.line


@dataclass
class Case:
    tag: str
    cell: tuple
    lines: tuple
    features: list
    label: str


def collect(path, field="guy_coda_type", strict=False):
    data = streams(path, field)
    rejected = Counter()
    cases = []
    for key, rows in data.items():
        for i in range(1, len(rows)):
            issued = issue(rows, i, strict, rejected)
            if issued is None:
                continue
            t, context, features = issued
            q, u, w, v = context
            assert issue([r for r in rows if r.start < t], i, strict, Counter()) == issued
            label, line = outcome(rows, t, u, v, strict)
            cases.append(
                Case(
                    key[0],
                    (*key, u.role, v.role),
                    (q.line, u.line, w.line, v.line, line),
                    features,
                    label,
                )
            )
    print(
        sum(map(len, data.values())),
        "marks",
        len(data),
        "streams",
        dict(rejected),
        len(cases),
        "issues",
    )
    return cases


def fit(x, y, train):
    center = x[train].mean(axis=0)
    scale = x[train].std(axis=0)
    scale[np.ptp(x[train], axis=0) == 0] = 1
    z = (x - center) / scale
    a = z[train]
    intercept = y[train].mean()
    coef = np.linalg.solve(a.T @ a + 10 * np.eye(x.shape[1]), a.T @ (y[train] - intercept))
    return intercept + z @ coef, coef[-1] / scale[-1]


def score(cases, detail=False, any_donor=False):
    if len({GROUP[c.tag] for c in cases}) < 2:
        print("no cross-group fit")
        return
    x = np.array([c.features for c in cases], dtype=float)
    y = np.array([c.label == "third" for c in cases], dtype=float)
    groups = np.array([GROUP[c.tag] for c in cases])
    tags = np.array([c.tag for c in cases])
    errors = np.empty((len(x), 3))
    decoys = np.full(len(x), np.nan)
    cells = defaultdict(list)
    for i, c in enumerate(cases):
        if any_donor or x[i, -2]:
            cells[c.cell].append(i)
    slopes = []
    for group in np.unique(groups):
        test = groups == group
        for model in range(3):
            pred, slope = fit(x[:, : x.shape[1] - 2 + model], y, ~test)
            errors[test, model] = (y[test] - pred[test].clip(0, 1)) ** 2
        slopes.append(f"{group}:{slope:+.5f}")
        for i in np.flatnonzero(test & (x[:, -2] == 1)):
            others = [j for j in cells[cases[i].cell] if j != i]
            delta = x[others, 2] - x[i, 2]
            if np.any(delta):
                shifted = (pred[i] + slope * delta).clip(0, 1)
                decoys[i] = np.mean((y[i] - shifted) ** 2)
    losses = []
    control = []
    for tag in sorted(set(tags)):
        here = tags == tag
        values = errors[here].mean(axis=0)
        losses.append(values)
        movable = here & np.isfinite(decoys)
        if movable.any():
            control.append([errors[movable, -1].mean(), decoys[movable].mean()])
        if detail:
            print(
                tag,
                GROUP[tag],
                here.sum(),
                int(y[here].sum()),
                *[f"{v:.7f}" for v in values],
                f"{values[1] - values[2]:+.7f}",
                movable.sum(),
            )
    print(
        len(y),
        "returns",
        int(sum(y)),
        "thirds across",
        len(set(groups[y == 1])),
        "of",
        len(slopes),
        "groups;",
        len(losses),
        "dates",
    )
    base, switch, surprise = np.mean(losses, axis=0)
    print(
        f"base {base:.8f} switch {switch:.8f} surprise {surprise:.8f} gain {switch - surprise:+.8f}"
    )
    print("interaction", *slopes)
    print(
        "movable",
        int(np.isfinite(decoys).sum()),
        "on",
        len(control),
        "dates",
        "actual vs reassigned",
        *(f"{v:.8f}" for v in np.mean(control, axis=0)) if control else ("NA",),
    )


def report(cases):
    print("tag   S   keep copy third unclear gap edge")
    for tag in [*GROUP, "all"]:
        for s in (0, 1):
            counts = Counter(
                c.label for c in cases if (tag == "all" or tag == c.tag) and c.features[-2] == s
            )
            print(tag, s, *(counts[k] for k in ["keep", "copy", "third", "unclear", "gap", "edge"]))


def main(path):
    for mode in ("original", "tree", "strict"):
        print(mode)
        cases = collect(
            path, "decision_tree_coda_type" if mode == "tree" else "guy_coda_type", mode == "strict"
        )
        report(cases)
        usable = [c for c in cases if c.label in ("keep", "copy", "third")]
        assert len({c.lines[-1] for c in usable}) == len(usable)
        print("tag group n third base switch surprise gain movable")
        score(usable, True)
        if mode == "original":
            for g in sorted(set(GROUP.values())):
                print("remove", g)
                score([c for c in usable if GROUP[c.tag] != g])
            print("exclude copies")
            score([c for c in usable if c.label != "copy"])
            print("post hoc: allow repeat donors")
            score(usable, any_donor=True)
            for c in cases:
                print("case", *c.lines, int(c.features[-2]), c.label)


if __name__ == "__main__":
    main(sys.argv[1])
