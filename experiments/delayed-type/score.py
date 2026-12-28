"""Earlier vs latest exact form. Input and conflict checks adapted from #3684."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

SECOND = 1_000_000
GROUPS = ["106a", "114b 100b 133a 134a", "119b 091b 097a 078a 085a 090b", "061b", "103a", "115b"]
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


def conflict(m, rows):
    for n in rows:
        if m == n:
            continue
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


def shape(m):
    return m.form, m.count


def distribution(marks):
    counts = Counter(map(shape, marks))
    return {f: n / len(marks) for f, n in counts.items()}


def forecasts(seen, q, u, w, v):
    freq = distribution([m for m in seen if m.valid and m.end < v.start])
    memory = distribution([q, u, u])
    base = {f: (freq[f] + memory.get(f, 0)) / 2 for f in freq}

    def update(*marks):
        result = {f: 0.9 * p for f, p in base.items()}
        for f, p in distribution(marks).items():
            result[f] = result.get(f, 0) + 0.1 * p
        return result

    return freq, memory, base, update(v), update(w, v), update(w)


def isolated(m, rows):
    return all(n == m or n.end < m.start or n.start > m.end + 600000 for n in rows)


def issue(rows, i):
    u, v = rows[i - 1 : i + 1]
    if (
        u.role == v.role
        or not u.valid
        or not v.valid
        or u.end >= v.start
        or v.start - u.start > 10 * SECOND
    ):
        return "adjacent"
    q = next((m for m in reversed(rows[: i - 1]) if m.role == u.role), None)
    w = next((m for m in reversed(rows[: i - 1]) if m.role == v.role), None)
    if (
        not q
        or not w
        or any(
            not a.valid or a.end >= b.start or b.start - a.start > 15 * SECOND
            for a, b in ((q, u), (w, v))
        )
    ):
        return "history"
    if w.form == v.form:
        return "repeat"
    t = v.end + 600000
    seen = [m for m in rows if m.start < t]
    if any(n != v and n.end >= v.start for n in seen):
        return "busy"
    history = q, u, w, v
    if any(conflict(m, seen) for m in history):
        return "conflict"
    return t, history, forecasts(seen, *history), all(isolated(m, seen) for m in history)


def loss(p, y):
    return 1 - 2 * p.get(y, 0) + sum(a * a for a in p.values())


@dataclass
class Case:
    tag: str
    hits: str
    losses: list
    bounds: list
    panels: list


def collect(path, field):
    cases = []
    rejected, flow = Counter(), Counter()
    for (tag, *_), rows in streams(path, field).items():
        for i in range(1, len(rows)):
            result = issue(rows, i)
            if isinstance(result, str):
                rejected[result] += 1
                continue
            t, history, probs, clear = result
            q, u, w, v = history
            past = [m for m in rows if m.start < t]
            at_t = replace(u, line=-1, start=t, clicks=tuple(c - u.start + t for c in u.clicks))
            assert issue(past, i) == issue(past + [at_t], i) == result
            parent = q.form == u.form != v.form
            x = next(
                (m for m in rows if t <= m.start <= t + 10 * SECOND and m.role == u.role), None
            )
            if x is None:
                status = "gap" if rows[-1].start >= t + 10 * SECOND else "edge"
            elif not x.valid or conflict(x, rows):
                status = "unclear"
            else:
                status = "scored"
            flow["parent" if parent else "other", status] += 1
            hits = "-"
            if status == "scored":
                y = shape(x)
                mode = min(probs[0], key=lambda f: (-probs[0][f], f))
                hits = (
                    "".join(
                        k for k, f in zip("WVUF", [shape(w), shape(v), shape(u), mode]) if y == f
                    )
                    or "-"
                )
                alternatives = {y} | {shape(m) for m in history if m.count == x.count + 1}
                bounds = []
                for p in probs[:-1]:
                    gains = [loss(p, a) - loss(probs[-1], a) for a in alternatives]
                    bounds.append((min(gains), max(gains)))
                panels = {
                    "parent": parent,
                    "no061": tag != "061b",
                    "neither-date": tag not in ("061b", "103a"),
                    "novel": not {w.form, v.form} & {q.form, u.form},
                    "same-count": w.count == v.count,
                    "ordered": w.end < u.start,
                    "isolated": clear and x.start >= t + 600000 and isolated(x, rows),
                }
                cases.append(
                    Case(
                        tag,
                        hits,
                        [loss(p, y) for p in probs],
                        bounds,
                        [name for name, ok in panels.items() if ok],
                    )
                )
            print(tag, *(m.line for m in history), x.line if x else 0, int(parent), status, hits)
    print("first exclusions", sorted(rejected.items()))
    print("follow-up", sorted(flow.items()))
    return cases


def balanced(cases, value):
    by_tag = defaultdict(list)
    for c in cases:
        by_tag[c.tag].append(value(c))
    return mean(mean(v) for v in by_tag.values())


def show(name, cases):
    if not cases:
        print(name, 0)
        return
    hits = [sum(k in c.hits for c in cases) for k in "WVUF"]
    losses = [balanced(cases, lambda c, i=i: c.losses[i]) for i in range(6)]
    print(
        name,
        len(cases),
        len({c.tag for c in cases}),
        len({GROUP[c.tag] for c in cases}),
        *hits,
        *(f"{v:.6f}" for v in losses),
    )


def main(path):
    print("tag Q U W V X parent disposition hits")
    cases = collect(path, "guy_coda_type")
    print("panel N dates groups hits(W V U mode) losses(F M H latest split older)")
    show("primary", cases)
    for tag in GROUP:
        show(tag, [c for c in cases if c.tag == tag])
    for key in ("parent", "no061", "neither-date", "novel", "same-count", "ordered", "isolated"):
        show(key, [c for c in cases if key in c.panels])
    for k in "WV":
        print(k, "hit groups", sorted({GROUP[c.tag] for c in cases if k in c.hits}))
    for i, rival in enumerate(["F", "M", "H", "latest", "split"]):
        deletes = [
            balanced(
                [c for c in cases if GROUP[c.tag] != g], lambda c, i=i: c.losses[i] - c.losses[-1]
            )
            for g in sorted({GROUP[c.tag] for c in cases})
        ]
        bounds = [balanced(cases, lambda c, i=i, j=j: c.bounds[i][j]) for j in (0, 1)]
        print(
            rival, "delete", *(f"{d:.6f}" for d in deletes), "clip", *(f"{b:.6f}" for b in bounds)
        )
    print("decision tree")
    show("tree", collect(path, "decision_tree_coda_type"))


if __name__ == "__main__":
    main(sys.argv[1])
