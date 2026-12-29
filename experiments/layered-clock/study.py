"""Frozen study. Only aggregate results leave this process."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from layer import Model, bound, veto


PINS = {
    "reading.py": "4d5bac5a8f5a4780899f9c15019288d15c66c27e5980607117cc35e0119954f3",
    "directions.py": "07aa715a760df6d9dfc4981370cb3e64ae5a5b26d7cf71ef984c00aafa555611",
}
CHECKS = {
    "primary": Model(),
    "wide": Model(position=5000, pick=3000),
    "spread": Model(u=1400, w=1550),
    "delay": Model(late_us=25000),
    "earlier": Model(earlier_us=250000),
    "body": Model(ear_mm=20000, horizon_us=15000),
    "reassign": Model(sorted_marks=True),
    "surface": Model(sorted_marks=True, surface=True),
}
ALL = (0, 1, 2, 3)


@dataclass
class Record:
    day: str
    group: tuple
    keys: frozenset
    positions: list
    motion: list
    times: list
    feasible: object
    strict: bool
    parent: bool

    def score(self, model=CHECKS["primary"], receivers=ALL):
        return bound(self.positions, self.motion, self.times, model, receivers)


def load(parent, data, repo=HERE.parents[1]):
    for name, pin in PINS.items():
        if sha256((parent / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != pin:
            raise ValueError("Unexpected parent version")
    sys.path.insert(0, str(parent.resolve()))
    from directions import SETTINGS, evaluate
    from reading import records

    rows = []
    for p, pos, shift, times, fit, _ in records(repo, data):
        result, common = evaluate(pos, shift, times, SETTINGS["direct"])
        strict = common and fit is not None
        primary = strict and result[0].startswith("direction")
        keys = frozenset((p.group[0], i) for i in p.lines)
        group = (p.group, tuple(sorted(p.tracks)))
        rows.append(Record(p.group[2], group, keys, pos, shift, times, fit, strict, primary))
    counts = [
        len(rows),
        sum(r.feasible is not None for r in rows),
        sum(r.strict for r in rows),
        sum(r.parent for r in rows),
        sum(bool(r.feasible and any(r.feasible)) for r in rows),
    ]
    if counts != [336, 267, 158, 47, 48]:
        raise ValueError(f"Check coverage, version or solver: {counts}")
    return rows


def describe(rows, indices):
    group = Counter(rows[i].group for i in indices)
    day = Counter(rows[i].day for i in indices)
    dates = sorted({row.day for row in rows})
    return dict(
        n=len(indices),
        days=len(day),
        groups=len(group),
        largest=max(group.values(), default=0),
        by_date=[day[key] for key in dates],
        without_largest_date=len(indices) - max(day.values(), default=0),
    )


def admissible(row, flags, sorted_marks=False, changed=False):
    if row.feasible is None:
        return
    if "inconsistent" in flags:
        # Sorting across mixed orders changes the mapping of the observed rows.
        if sorted_marks and changed and not any(row.feasible):
            return
        raise ValueError("Lost an explicit two-point example")
    for i, valid in enumerate(row.feasible):
        if valid and flags[0 if sorted_marks else i] not in ("skip", "open"):
            raise ValueError("Rejected an explicit possible reply")


def study(rows):
    dates = sorted({row.day for row in rows})
    fits = {i for i, r in enumerate(rows) if r.feasible is not None}
    common = {i for i, r in enumerate(rows) if r.strict}
    parent = {i for i, r in enumerate(rows) if r.parent}
    clean = set()
    seen = set()
    for i, r in enumerate(rows):
        if r.keys.isdisjoint(seen):
            seen.update(r.keys)
            clean.add(i)
    assert len(clean) == 316 and len(parent & clean) == 45
    result = dict(
        dates=dates,
        sample=describe(rows, set(range(len(rows)))),
        fits=describe(rows, fits),
        common=describe(rows, common),
        parent=describe(rows, parent),
        controls=48,
    )
    primary = set()
    for name, model in CHECKS.items():
        hits = set()
        skipped = incompatible = 0
        for i in sorted(fits):
            f = rows[i].score(model)
            changed = False
            if model.sorted_marks:
                from layer import measurements

                v = rows[i]
                _, _, _, keep = measurements(model, v.positions, v.motion, v.times, ALL)
                changed = len({v.times[1][j] > v.times[0][j] for j in keep}) == 2
            admissible(rows[i], f, model.sorted_marks, changed)
            incompatible += int("inconsistent" in f)
            skipped += int("skip" in f)
            if veto(f):
                hits.add(i)
        if name == "primary":
            primary = hits
        result[name] = dict(
            parent=describe(rows, hits & parent),
            strict=len(hits & common),
            extra=len((hits & common) - parent),
            fits=len(hits),
            skip=skipped,
            incompatible=incompatible,
            non_reused=describe(rows, hits & parent & clean),
            retained=len(hits & parent & primary),
        )
        print(
            name,
            "parent",
            len(parent & hits),
            "common",
            len(common & hits),
            "fit",
            len(fits & hits),
            flush=True,
        )
    survive = parent & primary
    omitted = []
    for drop in ALL:
        keep = tuple(j for j in ALL if j != drop)
        hit = set()
        for i in sorted(parent):
            f = rows[i].score(receivers=keep)
            admissible(rows[i], f)
            if veto(f):
                hit.add(i)
        survive = survive & hit
        omitted.append(len(hit))
    result["omit_one_receiver"] = omitted
    result["all_omissions"] = describe(rows, survive)
    result["forecast_met"] = result["primary"]["parent"]["days"] >= 2
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("Use python3 -ISB study.py PARENT TRACKS EXTERNAL_OUTPUT")
    parent, data, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose an output outside the checkout")
    table = study(load(parent, data))
    export = json.dumps(table, indent=2, sort_keys=True) + "\n"
    with out.open("x") as f:
        f.write(export)
    print("Met" if table["forecast_met"] else "Failed", table["primary"]["parent"])
