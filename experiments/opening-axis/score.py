"""Two opening gaps. Python 3.12+, stdlib. Use gate before score. All times in us."""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from itertools import combinations, pairwise
from pathlib import Path
from statistics import fmean, pstdev

PLAN = "c694d3531e9a1a77fb6732e6dfc000704ead6db246bcb17cdf82636ae7c73f83"
DATA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FLAGS = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
DEV = ["sw106b", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
SPENT = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a"]
US = 1_000_000


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def checked(path: str, digest: str) -> str:
    raw = Path(path).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"Wrong SHA256: {path}")
    return raw.decode("utf-8-sig")


def micros(value: str) -> int:
    return round(Decimal(value or "0") * US)


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    bout: str
    role: int
    t: int
    g: int
    h: int

    def good(self) -> bool:
        return 20_000 <= min(self.g, self.h) and max(self.g, self.h) <= US

    def third(self) -> int:
        return self.t + self.g + self.h

    def ticks(self) -> tuple[int, int, int]:
        return self.t, self.t + self.g, self.third()

    def shape(self) -> list[float]:
        u, v = math.log(self.g / 200_000), math.log(self.h / 200_000)
        return [(u + v) / 2, (u - v) / 2, abs(u - v) / 2]


def axis(i: Call, j: Call) -> float:
    return math.tanh(math.log(j.g / i.g) / 0.08) * math.tanh(math.log(j.h / i.h) / 0.08)


def change(i: Call, j: Call) -> list[float]:
    m, r, _ = i.shape()
    n, s, _ = j.shape()
    return [n - m, s - r, abs(n - m), abs(s - r), axis(i, j)]


@dataclass(frozen=True)
class ForecastInput:
    tag: str
    line: int
    five: tuple[Call, ...]  # b0,b1,a0,a1,a2
    own: list[float]
    rival: list[float]
    x: float
    z: float

    def conflict(self) -> bool:
        return self.x * self.z < 0 and min(abs(self.x), abs(self.z)) >= 0.15

    def cue(self) -> str:
        return "scale" if self.x > 0 else "balance" if self.x < 0 else "tie"


def prepare(
    section: list[Call], tag: str, line: int, role: int, t: int
) -> ForecastInput | str:
    window = [c for c in section if t - 20 * US <= c.t < t]
    own = [c for c in window if c.role == role]
    other = [c for c in window if c.role != role]
    if len(own) < 2 or not other:
        return "short_B_or_no_A"
    b0, b1 = own[-2:]
    a2 = other[-1]
    if t - a2.t > 5 * US or a2.t <= b1.t:
        return "not_intervening_or_old"
    aa = [c for c in other if c.role == a2.role]
    if len(aa) < 3:
        return "short_A"
    a0, a1 = aa[-3:-1]
    five = (b0, b1, a0, a1, a2)
    counts = Counter(c.t for c in section if c.t <= t)
    if counts[t] != 1 or any(counts[c.t] != 1 for c in five):
        return "tied"
    if any(not c.good() for c in five):
        return "invalid_prior"
    if any(c.third() >= t - 100_000 for c in five):
        return "late"
    if b0.third() >= b1.t or a0.third() >= a1.t or a1.third() >= a2.t:
        return "same_role_overlap"
    lags = [t - b1.t, b1.t - b0.t, t - a2.t, a2.t - a1.t, a1.t - a0.t]
    valid = [c for c in own if c.good() and c.third() < t - 100_000]
    h = b0.shape() + b1.shape() + change(b0, b1) + [lag / US for lag in lags]
    h.extend(
        [
            len(window),
            len(own),
            len({c.role for c in window}),
            int(role == 1),
            int(a2.role == 1),
        ]
    )
    h.extend(fmean(col) for col in zip(*(c.shape() for c in valid), strict=True))
    h.append(fmean(axis(i, j) for i, j in pairwise(valid)))
    dm, dr = change(a1, a2)[:2]
    r = h + a0.shape() + a1.shape() + a2.shape() + [dm, dr, math.hypot(dm, dr)]
    r += change(b1, a2) + change(a0, a1)
    require(
        len(h) == 25 and len(r) == 47 and line not in {c.line for c in five}, "features"
    )
    return ForecastInput(tag, line, five, h, r, axis(a1, a2), axis(a0, a1))


def load() -> list[Call]:
    rows = csv.DictReader(io.StringIO(checked("retag.csv", DATA)))
    result = [
        Call(
            i,
            r["Tag"],
            r["REC"],
            r["Bout"],
            int(r["Whale"]),
            micros(r["TsTo"]),
            micros(r["ICI1"]),
            micros(r["ICI2"]),
        )
        for i, r in enumerate(rows, 2)
    ]
    require(
        len(result) == 3933 and all(c.role > 0 and c.bout and c.rec for c in result),
        "input",
    )
    require(len({t[2:5] for t in DEV + SPENT}) == 14, "date overlap")
    return result


def build(
    calls: list[Call], tags: Sequence[str]
) -> tuple[list[ForecastInput], dict[str, Counter[str]]]:
    sections = defaultdict(list)
    counts: dict[str, Counter[str]] = {tag: Counter() for tag in tags}
    for c in calls:
        if c.tag in counts:
            sections[c.tag, c.rec, c.bout].append(c)
    inputs: list[ForecastInput] = []
    for seq in sections.values():
        seq.sort(key=lambda c: (c.t, c.line))
        for c in seq:
            args = c.tag, c.line, c.role, c.t
            ticket = prepare(seq, *args)
            # Truncate all later starts and erase every current/future gap.
            mask = [u if u.t < c.t else replace(u, g=0, h=0) for u in seq if u.t <= c.t]
            require(
                prepare(mask, *args) == ticket,
                "future marks affected eligibility/features",
            )
            if isinstance(ticket, str):
                counts[c.tag][ticket] += 1
            else:
                inputs.append(ticket)
                counts[c.tag]["issued"] += 1
    require(len({p.line for p in inputs}) == len(inputs), "duplicate target")
    require(
        sum(s.total() for s in counts.values()) == sum(c.tag in tags for c in calls),
        "denominator",
    )
    return inputs, counts


def support(inputs: list[ForecastInput]) -> dict[str, object]:
    n = Counter(p.tag for p in inputs)
    k = Counter(p.tag for p in inputs if p.conflict())
    return {
        "n": n.total(),
        "by_tag": n,
        "conflicts": k.total(),
        "conflict_tags": k,
        "eligible": n.total() >= 150
        and sum(v >= 10 for v in n.values()) >= 4
        and k.total() >= 30
        and len(k) >= 3,
    }


def serialize(data: object) -> str:
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


@dataclass(frozen=True)
class Example:
    q: ForecastInput
    y: float
    problems: tuple[str, ...]


def artifacts(q: ForecastInput, target: Call, flags: set[int]) -> tuple[str, ...]:
    six = (*q.five, target)
    reasons = []
    if any(c.line in flags for c in six):
        reasons.append("listed_4592")
    if any(c.third() >= target.t - 300_000 for c in q.five):
        reasons.append("short_buffer")
    if any(
        abs(u - v) <= 2000
        for i, j in combinations(six, 2)
        for u in i.ticks()
        for v in j.ticks()
    ):
        reasons.append("close_clicks")
    if any(
        abs(i.t - j.t) <= US and max(abs(i.g - j.g), abs(i.h - j.h)) <= 2000
        for i, j in combinations(six, 2)
    ):
        reasons.append("possible_copy")
    return tuple(reasons)


def label(
    inputs: list[ForecastInput], calls: list[Call], flags: set[int]
) -> tuple[list[Example], dict[str, Counter[str]]]:
    examples = []
    flow: dict[str, Counter[str]] = defaultdict(Counter)
    for q in inputs:
        c = calls[q.line - 2]
        require(
            c.line == q.line and c.tag == q.tag and c.role == q.five[1].role,
            "target join",
        )
        flow[c.tag]["issued_" + q.cue()] += 1
        if not c.good():
            flow[c.tag]["lost_" + q.cue()] += 1
            continue
        reasons = artifacts(q, c, flags)
        flow[c.tag].update(reasons)
        flow[c.tag]["any_flag" if reasons else "clean"] += 1
        examples.append(Example(q, (1 + axis(q.five[1], c)) / 2, reasons))
    return examples, dict(flow)


def clip(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    require(math.isfinite(v), "nonfinite")
    return max(lo, min(hi, v))


def solve(gram: list[list[float]], rhs: list[float]) -> list[float]:
    # Cholesky on regularized Gram matrix (unpenalized intercept).
    n = len(rhs)
    low = [[0.0] * n for _ in rhs]
    for i in range(n):
        for j in range(i + 1):
            value = gram[i][j] - math.sumprod(low[i][:j], low[j][:j])
            low[i][j] = math.sqrt(value) if i == j else value / low[j][j]
    beta = [0.0] * n
    for i in range(n):
        beta[i] = (rhs[i] - math.sumprod(low[i][:i], beta[:i])) / low[i][i]
    for i in reversed(range(n)):
        beta[i] = (beta[i] - sum(low[j][i] * beta[j] for j in range(i + 1, n))) / low[
            i
        ][i]
    require(
        max(abs(math.sumprod(row, beta) - b) for row, b in zip(gram, rhs, strict=True))
        < 1e-8,
        "normal equations",
    )
    return beta


@dataclass(frozen=True)
class Model:
    mean_sd: list[tuple[float, float]]
    beta: list[float]

    def transform(self, values: list[float]) -> list[float]:
        return [1.0] + [
            clip((x - m) / s, -4, 4) if s else 0.0
            for x, (m, s) in zip(values, self.mean_sd, strict=True)
        ]

    def predict(self, values: list[float], lo: float = 0.0) -> float:
        return clip(math.sumprod(self.transform(values), self.beta), lo)


def fit(rows: list[list[float]], target: list[float]) -> Model:
    stats = [(fmean(col), pstdev(col)) for col in zip(*rows, strict=True)]
    spec = Model(stats, [])
    cols = list(zip(*(spec.transform(row) for row in rows), strict=True))
    gram = [
        [math.sumprod(a, b) + (30 if i == j and i else 0) for j, b in enumerate(cols)]
        for i, a in enumerate(cols)
    ]
    beta = solve(gram, [math.sumprod(a, target) for a in cols])
    return Model(stats, beta)


@dataclass(frozen=True)
class Scored:
    e: Example
    predictions: dict[str, float]


def apply(q: ForecastInput, own: Model, rival: Model, cue: Model) -> dict[str, float]:
    h = own.predict(q.own)
    r = rival.predict(q.rival)
    xhat = cue.predict(q.rival, -1.0)
    shift = 0.08 * (q.x - xhat)
    return {
        "H": h,
        "R": r,
        "C": clip(r + shift),
        "mirror": clip(r - shift),
        "L": clip(r + 0.08 * (q.z - xhat)),
    }


def fold(train: list[Example], test: list[Example]) -> list[Scored]:
    train_days = {e.q.tag for e in train}
    require(
        bool(train)
        and train_days <= set(DEV)
        and train_days.isdisjoint(e.q.tag for e in test),
        "date leak",
    )
    y = [e.y for e in train]
    r = [e.q.rival for e in train]
    models = fit([e.q.own for e in train], y), fit(r, y), fit(r, [e.q.x for e in train])
    return [Scored(e, apply(e.q, *models)) for e in test]


def cross(data: list[Example]) -> list[Scored]:
    out = []
    for tag in DEV:
        test = [e for e in data if e.q.tag == tag]
        if test:
            out.extend(fold([e for e in data if e.q.tag != tag], test))
    require(len(out) == len(data), "missing held-out rows")
    return out


def means(rows: list[Scored]) -> dict[str, float]:
    scores = {
        k: fmean((s.predictions[k] - s.e.y) ** 2 for s in rows)
        for k in rows[0].predictions
    }

    def ceiling(s: Scored) -> float:
        r, c = s.predictions["R"], s.predictions["C"]
        return max((r - y) ** 2 - (c - y) ** 2 for y in (0, 1))

    scores["bound_R"] = fmean(ceiling(s) for s in rows)
    scores["step_sq"] = fmean(
        (s.predictions["C"] - s.predictions["R"]) ** 2 for s in rows
    )
    scores["twice_alignment"] = fmean(
        2 * (s.predictions["C"] - s.predictions["R"]) * (s.e.y - s.predictions["R"])
        for s in rows
    )
    scores["constant_half"] = fmean((s.e.y - 0.5) ** 2 for s in rows)
    for k in ("H", "R", "mirror", "L"):
        scores["gain_" + k] = scores[k] - scores["C"]
    require(
        abs(scores["twice_alignment"] - scores["step_sq"] - scores["gain_R"]) < 1e-12,
        "loss identity",
    )
    require(scores["gain_R"] <= scores["bound_R"] + 1e-12, "bound")
    return scores


@dataclass(frozen=True)
class Table:
    n: int
    by_tag: dict[str, int]
    dates: dict[str, dict[str, float]]
    pooled: dict[str, float]
    macro: dict[str, float]

    def passes_control(self) -> bool:
        return self.n >= 30 and len(self.dates) >= 3 and self.macro["gain_R"] > 0


def table(rows: list[Scored]) -> Table:
    if not rows:
        return Table(0, {}, {}, {}, {})
    n = Counter(s.e.q.tag for s in rows)
    dates = {tag: means([s for s in rows if s.e.q.tag == tag]) for tag in n}
    pooled = means(rows)
    macro = {k: fmean(d[k] for d in dates.values()) for k in pooled}
    return Table(len(rows), dict(n), dates, pooled, macro)


def evaluate(calls: list[Call], inputs: list[ForecastInput]) -> dict[str, object]:
    flags = {
        int(r["line"]) for r in csv.DictReader(io.StringIO(checked("rows.csv", FLAGS)))
    }
    require(
        len(flags) == 76 and min(flags) >= 2 and max(flags) <= len(calls) + 1,
        "flag rows",
    )
    data, flow = label(inputs, calls, flags)
    post = support([e.q for e in data])
    output: dict[str, object] = {
        "plan": PLAN,
        "data": DATA,
        "flags": FLAGS,
        "post": post,
        "flow": flow,
    }
    if not post["eligible"]:
        return output
    scored = cross(data)
    main_table = table(scored)
    conflicts = table([s for s in scored if s.e.q.conflict()])
    strict = table([s for s in scored if not s.e.problems])
    omissions = {t: table(cross([e for e in data if e.q.tag != t])).macro for t in DEV}
    extra, starts = build(calls, SPENT)
    transfer, extra_flow = label(extra, calls, flags)
    secondary = table(fold(data, transfer))
    m = main_table.macro
    tests = {
        "H": m["gain_H"] >= 0.001,
        "R": m["gain_R"] >= 0.001,
        "mirror": m["gain_mirror"] > 0,
        "L": m["gain_L"] > 0,
        "conflict_R": conflicts.macro["gain_R"] > 0,
        "conflict_L": conflicts.macro["gain_L"] > 0,
        "omit": all(d["gain_R"] > 0 for d in omissions.values()),
        "strict": strict.passes_control(),
        "secondary": secondary.passes_control(),
    }
    output.update(
        main=asdict(main_table),
        conflicts=asdict(conflicts),
        strict=asdict(strict),
        omissions=omissions,
        secondary_starts=starts,
        secondary_flow=extra_flow,
        secondary=asdict(secondary),
        tests=tests,
        passed=all(tests.values()),
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["gate", "score"])
    stage = parser.parse_args().stage
    checked("plan.md", PLAN)
    calls = load()
    inputs, counts = build(calls, DEV)
    gate = support(inputs)
    gate_file = Path("gate.json")
    frozen = serialize({"plan": PLAN, "source": DATA, "flow": counts, "gate": gate})
    if stage == "gate":
        gate_file.write_text(frozen)
        print(serialize(gate))
        return
    require(
        gate_file.read_text() == frozen and gate["eligible"] is True, "gate not met"
    )
    output = evaluate(calls, inputs)
    Path("raw.json").write_text(serialize(output))
    print(serialize(output["post"]))


if __name__ == "__main__":
    main()
