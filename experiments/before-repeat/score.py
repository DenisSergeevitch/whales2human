"""Audit participation between A starts. Python 3.11+, no downloads."""

import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "who-next"))
import choose as parent

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
UNCERTAIN = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}
CREDITS = {"B": 1, "C": 0, "BC": F(1, 2), "CB": F(1, 2), "none": F(1, 2)}


def endpoint(rows, i, q):
    a, b, c = q.roles
    seen = []
    for m in rows[i + 1 :]:
        if m.t > q.a.t + 8_000_000:
            break
        seen.append(m)
        if m.role == a:
            break
    if not seen or seen[-1].role != a:
        return "open", "-"
    end = seen[-1].i
    through = [r for r in rows[i + 1 :] if r.t <= seen[-1].t]
    if len({r.t for r in through}) != len(through):
        return "tie", end
    if seen[0].t - q.a.end < 100_000:
        return "early", end
    order = dict.fromkeys(r.role for r in seen[:-1])
    if order.keys() - {b, c}:
        return "outside", end
    return "".join("B" if r == b else "C" for r in order) or "none", end


@dataclass(frozen=True)
class Trial:
    group: str
    q: parent.Issue
    signs: tuple
    result: str

    def gain(self, y):
        p, u = self.q.probs()[3:5]
        return (p - y) ** 2 - (u - y) ** 2

    def bounds(self, free):
        if not free:
            return (self.gain(CREDITS[self.result]),) * 2
        return sorted([self.gain(0), self.gain(1)])

    def metrics(self):
        y = CREDITS[self.result]
        recency, _, _, base, cue, reverse, rotation = parent.losses(
            self.q, y, self.signs
        )
        joint = self.result in ("BC", "CB")
        first = int(self.result == "BC") if joint else y
        return (
            base,
            cue,
            base - cue,
            reverse,
            rotation,
            recency,
            (F(1, 2) - y) ** 2,
            self.gain(first),
            *self.bounds(joint),
        )


def recount(path):
    cases, funnel = parent.panel(path)
    for tag in parent.TAGS:
        print(tag, dict(funnel[tag]))
    parent.report("original", cases)
    assert len(cases) == 307 and sum(bool(c.loss) for c in cases) == 182
    strict, literal = [], []
    print("REC A B C history updated vote next closing literal strict")
    for rec, rows in parent.sections(path):
        issues, _ = parent.decisions(rows)
        group = {
            "090a": "090+091",
            "091b": "090+091",
            "133b": "133+134",
            "134a": "133+134",
        }.get(rec[2:6], rec[2:6])
        for i, q in issues:
            prefix = rows[: i + 1]
            assert parent.issue(prefix, i) == replace(q, spaced=False)
            rival = replace(q.marks[1], t=q.a.end, i=-1)
            assert parent.issue(prefix + [rival], i) == "busy"
            signs = tuple(x.a.sign for _, x in issues if x.roles == q.roles)
            result, end = endpoint(rows, i, q)
            trial = Trial(group, q, signs, result)
            literal.append(trial)
            strict.append(replace(trial, result="scope") if rec in UNCERTAIN else trial)
            print(
                rec,
                *(m.i for m in q.marks),
                *q.probs()[3:5],
                q.vote,
                parent.outcome(q, rows, i),
                end,
                result,
                strict[-1].result,
            )
    return strict, literal


def average(rows, function):
    groups = defaultdict(list)
    for trial in rows:
        groups[trial.group].append(function(trial))
    return parent.mean_groups(groups)


def report(label, trials):
    closed = [t for t in trials if t.result in CREDITS]
    updated = [t for t in closed if t.q.vote]
    bounds = average(trials, lambda t: t.bounds(t.result not in CREDITS))
    values = average(closed, Trial.metrics)
    print(
        label,
        len(trials),
        len(closed),
        len({t.group for t in closed}),
        len(updated),
        len({t.group for t in updated}),
        *(f"{float(v):.7f}" for v in bounds + values),
    )
    return (
        values,
        len(closed),
        len({t.group for t in closed}),
        len(updated),
        len({t.group for t in updated}),
    )


def main(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("wrong dialogue table")
    trials, literal = recount(path)
    groups = sorted({t.group for t in trials})
    for key in ["all", *groups]:
        for vote in (1, -1, 0):
            print(
                key,
                vote,
                dict(
                    Counter(
                        t.result
                        for t in trials
                        if key in ("all", t.group) and t.q.vote == vote
                    )
                ),
            )
    print(
        "panel issues closed groups updates groups allLow allHigh history cue gain "
        "reverse rotation recent neutral firstGain jointLow jointHigh"
    )
    scores, n, g, u, ug = report("primary", trials)
    for group in groups:
        report(group, [t for t in trials if t.group == group])
    omitted = [report("-" + g, [t for t in trials if t.group != g])[0] for g in groups]
    report("literal", literal)
    report(
        "clean",
        [t for t in trials if not {52, 129}.intersection(m.i for m in t.q.marks)],
    )
    report("spaced", [t for t in trials if t.q.spaced])
    if n < 40 or g < 4 or u < 15 or ug < 3:
        print("INCONCLUSIVE")
    elif (
        scores[2] < F(1, 200)
        or scores[1] >= min(scores[3:7])
        or min(s[2] for s in omitted) <= 0
    ):
        print("FAIL")
    else:
        print("Exploratory pass")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
