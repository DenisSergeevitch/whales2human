"""Replay T-2936 brackets and compare four imputations of catalogue delay."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from statistics import mean, median
import subprocess

ROOT = "experiments/"
HASHES = {
    "hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "who-clicks/codas-voices.csv": "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc",
}
METHODS = ("line", "midpoint", "nearer", "hold B")
CONTROLS = ("midpoint", "nearer")
JULY_19 = "1706-58"


@dataclass(frozen=True)
class Run:
    index: int
    start: int
    end: int
    pulse: int
    delay: int


@dataclass(frozen=True)
class Case:
    field: str
    limit: int
    query: Run
    a: Run
    b: Run
    c: Run

    @property
    def age(self):
        return self.query.start - self.b.start

    def estimates(self):
        age_c = self.c.start - self.query.start
        lever = Fraction(self.age, self.age + age_c)
        return dict(zip(METHODS, (
            self.b.delay + lever * (self.c.delay - self.b.delay),
            Fraction(self.b.delay + self.c.delay, 2),
            self.b.delay if self.age <= age_c else self.c.delay,
            self.b.delay,
        )))

    def errors(self):
        return {
            method: abs(value - self.query.delay)
            for method, value in self.estimates().items()
        }


def table(base, name):
    blob = subprocess.check_output(["git", "show", f"{base}:{ROOT}{name}"])
    if sha256(blob).hexdigest() != HASHES[name]:
        raise ValueError(f"SHA-256 mismatch for {name}")
    return list(csv.DictReader(blob.decode("utf-8").splitlines()))


def load(base):
    catalogue = table(base, "hawaii-codas.csv")
    encounters = {r["encounter"]: r for r in table(base, "hawaii-codas-encounters.csv")}
    by_encounter = defaultdict(list)
    screen = Counter()
    for pulse in table(base, "who-clicks/codas-voices.csv"):
        index = int(pulse["row"])
        call = catalogue[index]
        if float(call["likely"]) < .5:
            screen["low score"] += 1
        elif {"double", "endfire", "echo"}.intersection(call["flags"].split()):
            screen["flags"] += 1
        elif (float(pulse["quality"]) < 1.2 or
              abs(round(float(pulse["front_ms"]) * 1000)
                  - round(float(pulse["rear_ms"]) * 1000)) > 100):
            screen["pulse"] += 1
        else:
            by_encounter[call["encounter"]].append(Run(
                index, round(float(call["start"]) * 10000),
                round(float(call["end"]) * 10000),
                round(float(pulse["spacing_ms"]) * 1000),
                round(float(call["delay_ms"]) * 1000),
            ))
    return by_encounter, encounters, screen


def brackets(by_encounter, encounters):
    cases = []
    missing = {}
    for encounter, runs in sorted(by_encounter.items()):
        meta = encounters[encounter]
        field = meta["field_encounter"]
        limit = round(abs(float(meta["delay_full_ms"])) * 1000)
        runs.sort(key=lambda run: (run.start, run.index))
        for q in runs:
            pool = [
                r for r in runs if r.index != q.index
                and abs(r.start - q.start) <= 600000 and abs(r.pulse - q.pulse) <= 50
            ]
            b = next((r for r in reversed(pool) if r.end < q.start), None)
            if b is None:
                missing[q.index] = "B"
                continue
            a = next((r for r in reversed(pool) if r.end < b.start
                      and b.start - r.start >= 10000), None)
            if a is None:
                missing[q.index] = "A"
                continue
            c = next((r for r in pool if r.start > q.end), None)
            if c is None:
                missing[q.index] = "C"
                continue
            cases.append(Case(field, limit, q, a, b, c))
    return cases, missing


def by_field(cases):
    fields = defaultdict(list)
    for case in cases:
        fields[case.field].append(case)
    return dict(sorted(fields.items()))


def describe(cases):
    print(f"  queries {len(cases)}")
    for method in METHODS:
        errors = [c.errors()[method] for c in cases]
        limit_excesses = sum(abs(c.estimates()[method]) > c.limit for c in cases)
        print(f"  {method:<8} mean {float(mean(errors)):8.3f} median {float(median(errors)):8.3f}"
              f" hits {sum(e <= 300 for e in errors):2d} over 1000 {sum(e > 1000 for e in errors)}"
              f" outside {limit_excesses}")
    for method in CONTROLS:
        gains = [case.errors()[method] - case.errors()["line"] for case in cases]
        wins, ties, losses = (sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains))
        print(f"  vs {method:<8} wins/ties/losses {wins}/{ties}/{losses}")


def balanced(cases):
    return {
        method: mean(mean(c.errors()[method] - c.errors()["line"] for c in rows)
                     for rows in by_field(cases).values())
        for method in CONTROLS
    }


def describe_balance(label, cases):
    print(label, " ".join(f"{m} {float(g):+.3f}" for m, g in balanced(cases).items()))


def verify_parent(cases, missing, screen):
    observed = (
        len(cases), Counter(missing.values()), screen, missing.get(804),
        sum(c.errors()["line"] <= 300 for c in cases),
        sum(c.errors()["hold B"] <= 300 for c in cases),
    )
    expected = (
        75, Counter({"B": 174, "A": 84, "C": 38}),
        Counter({"low score": 439, "flags": 1, "pulse": 133}), "B", 69, 62,
    )
    if observed != expected:
        raise ValueError(f"T-2936 replay differs: {observed!r}")


def report(cases, missing, screen):
    fields = by_field(cases)
    no_july = [c for c in cases if c.field != JULY_19]
    enough = len(fields) >= 3 and all(
        any(c.estimates()[m] != c.estimates()["line"] for c in no_july)
        for m in CONTROLS
    )
    passes = enough and all(balanced(rows)[m] > 0 for rows in (cases, no_july) for m in CONTROLS)
    verdict = "supported" if passes else "fails" if enough else "unresolved"
    print("T-2936 replay and same-anchor controls. All errors in microseconds.")
    print(f"Screen {dict(sorted(screen.items()))}; clear {len(cases) + len(missing)};"
          f" missing {dict(sorted(Counter(missing.values()).items()))}")
    print(f"Row 804 lacks {missing[804]}.")
    print(f"Distinct B/C pairs {len({(c.b.index, c.c.index) for c in cases})};"
          f" distinct B {len({c.b.index for c in cases})}; distinct C {len({c.c.index for c in cases})}")
    print("Pooled")
    describe(cases)
    for field, rows in fields.items():
        print(field)
        describe(rows)
    for late in (False, True):
        print("B age >5 s" if late else "B age <=5 s")
        describe([c for c in cases if (c.age > 50000) == late])
    print("Equal-field absolute error reductions (positive favors line)")
    describe_balance("All", cases)
    for field in fields:
        describe_balance(f"Without {field}", [c for c in cases if c.field != field])
    describe_balance("Without row 803", [c for c in cases if c.query.index != 803])
    print(f"Verdict: {verdict}")
    print("Q A B C | field | line midpoint nearer hold_B absolute errors")
    for case in cases:
        errors = " ".join(f"{float(e):.3f}" for e in case.errors().values())
        print(f"{case.query.index} {case.a.index} {case.b.index} {case.c.index} | {case.field} | {errors}")


def exact_cases(cases):
    return {
        str(c.query.index): [c.a.index, c.b.index, c.c.index, c.field,
                             *[str(e) for e in c.errors().values()]]
        for c in cases
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("--exact", action="store_true", help="emit exact error fractions for replay")
    args = parser.parse_args()
    by_encounter, encounters, screen = load(args.base)
    cases, missing = brackets(by_encounter, encounters)
    verify_parent(cases, missing, screen)
    if args.exact:
        print(json.dumps(exact_cases(cases), sort_keys=True))
    else:
        report(cases, missing, screen)


if __name__ == "__main__":
    main()
