"""Exploratory W04 extension. Compare annotated lengths using only three gaps for R."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
DATES = run_path(str(HERE / "closing.py"))["DATES"]
FILES = {
    "dev": "S01/sperm-whale-dialogues.csv",
    "old": "S01/DominicaCodas.csv",
    "pacific": "S02/pacific_coda_data.csv",
    "galapagos": "S03/codasp.galapagos.20260423.csv",
    "birth": "S05/Haifa_annotations.csv",
}
SPENT = {"2016-04-24", "2016-05-12", "2016-05-13"}
MS = 1_000_000  # Nanoseconds in one millisecond.


class Call(NamedTuple):
    day: str
    clan: str
    row: int  # One-based data row, excluding header.
    gaps: tuple
    recording: str = ""
    kind: str = ""
    overflow: bool = False

    @property
    def long(self):
        return len(self.gaps) >= 6

    @property
    def opening(self):
        return self.gaps[0] + self.gaps[1]  # Twice the mean.

    @property
    def ratio(self):
        return 2 * self.gaps[2] / self.opening

    @property
    def gated(self):
        a, b, c = self.gaps[:3]
        return min(a, b) >= 220 * MS and 15 * MS <= c < 160 * MS


def normalize_day(text):
    return datetime.strptime(text.replace("-", "/"), "%d/%m/%Y").date().isoformat()


def sample(source, row):
    """Select dates before looking at any gaps. Never score F04 dialogue dates."""
    if source == "dev":
        return source, DATES.get(row["REC"][:6])
    if source == "old":
        day = normalize_day(row["Date"])
        if day in SPENT:
            return "F04", None
        if day == "2016-04-12":
            return "apr12", day
        return source, day if "2005" <= day[:4] <= "2012" else None
    if source == "birth":
        return source, "2023-07-08"
    if row["date"] == "1992":  # SH rows lacking a month and day.
        return "partial", None
    return source, date.fromisoformat(row["date"]).isoformat()


def intervals(row):
    gaps = [round(Decimal(v or "0") * 10**9) for k, v in row.items() if k.startswith("ICI")]
    while gaps and gaps[-1] == 0:
        gaps.pop()
    return tuple(gaps)


def overflow(row):
    # Three S05 rows have numeric values beyond ICI39. Do not infer precise lengths.
    return any(k.startswith("Var") and v not in ("", "NaN", "0") for k, v in row.items())


def disputed(calls):
    """Remove both views, even if the local role labels happen to agree."""
    seen = defaultdict(list)
    bad = set()
    for x in calls:
        group = seen[x.day, len(x.gaps)]
        for y in group:
            if x.recording != y.recording and all(
                abs(a - b) < 2 * MS for a, b in zip(x.gaps, y.gaps)
            ):
                bad.update((x.row, y.row))
        group.append(x)
    return bad


def verified(root, name):
    lines = (HERE / "inputs.sha256").read_text(encoding="utf-8").splitlines()
    hashes = {path: digest for digest, path in (line.split(maxsplit=1) for line in lines)}
    path = root / name
    if sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(f"{name} differs from inputs.sha256")
    return path


def load(root):
    groups = defaultdict(list)
    excluded = defaultdict(Counter)
    for source, name in FILES.items():
        path = verified(root, name)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 1):
                key, day = sample(source, r)
                if not day:
                    excluded[source][key if key != source else "outside"] += 1
                    continue
                g = intervals(r)
                if len(g) < 3 or min(g) <= 0:
                    excluded[key]["under4" if len(g) < 3 else "invalid"] += 1
                    continue
                clan = r.get("clan_name", r.get("Clan", "?"))
                rec = r["REC"][:6] if source == "dev" else r.get("Recording", "")
                groups[key].append(Call(day, clan, i, g, rec, r.get("coda_type", ""),
                                        source == "birth" and overflow(r)))
    bad = disputed(groups["dev"])
    groups["dev"] = [x for x in groups["dev"] if x.row not in bad]
    excluded["dev"]["disputed"] = len(bad)
    extra = [x.row for x in groups["birth"] if x.overflow]
    if extra != [1310, 1722, 4263]:
        raise ValueError(f"Unexpected S05 overflow rows {extra}")
    for key, counts in excluded.items():
        print(key, "excluded", " ".join(f"{k}={v}" for k, v in counts.items()))
    print("F04 quarantine", *sorted(SPENT))
    print("S05 overflow rows", *extra)
    return groups


def close(x, y):
    a, b = x.gaps[:2]
    c, d = y.gaps[:2]
    return 20 * max(a, c) <= 23 * min(a, c) and 20 * max(b, d) <= 23 * min(b, d)


def credit(a, b):
    return (a < b) + 0.5 * (a == b)


def compare(x, y):
    # Cross multiplication avoids floating-point ties. Suffixes play no role.
    a, b = x.gaps[2], y.gaps[2]
    return credit(a * y.opening, b * x.opening), credit(a, b), credit(x.opening, y.opening)


class Pair(NamedTuple):
    long: Call
    short: Call
    score: float
    raw: float
    pace: float


def matches(calls):
    groups = defaultdict(lambda: ([], []))
    for x in calls:
        groups[x.day, x.clan][x.long].append(x)
    for short, long in groups.values():
        for x in long:
            for y in short:
                if close(x, y):
                    yield Pair(x, y, *compare(x, y))


def original(calls):
    """Original sharp/mild comparator, with the current input and exclusion choices."""
    mild = defaultdict(list)
    sharp = []
    for x in calls:
        if x.gated:
            if 6 * x.gaps[2] < x.opening:
                sharp.append(x)
            else:
                mild[x.day].append(x)
    hits = n = 0
    expected = 0
    for x in sharp:
        peers = [y for y in mild[x.day] if close(x, y)]
        peers.sort(key=lambda y: sum(log(a / b)**2 for a, b in zip(x.gaps[:2], y.gaps[:2])))
        if peers:
            n += 1
            hits += x.long
            expected += mean(y.long for y in peers[:3])
    return f"{hits}/{n} vs {expected:.2f}"


def by_day(pairs):
    days = defaultdict(list)
    for p in pairs:
        days[p.long.day].append(p)
    return days


def balanced(pairs):
    return mean(mean(p.score for p in group) for group in by_day(pairs).values())


def one_vote(group, side):
    calls = defaultdict(list)
    for p in group:
        calls[p[side].row].append(p.score)
    return mean(mean(scores) for scores in calls.values())


def interval(values):
    if len(values) < 2:
        return "n/a"
    rng = Random(404)
    n = len(values)
    b = sorted(sum(rng.choices(values, k=n)) / n for _ in range(10_000))
    return f"[{b[249]:.5f},{b[9749]:.5f}]"


def describe(label, calls, pairs, daily):
    days = by_day(pairs)
    counts = Counter(x.day for x in calls)
    scores = [mean(p.score for p in g) for g in days.values()]
    raw = [mean(p.raw for p in g) for g in days.values()]
    delta = [a - b for a, b in zip(scores, raw)]
    pace = mean(mean(p.pace for p in g) for g in days.values())
    nl, ns = (len({p[i].row for p in pairs}) for i in (0, 1))
    n = len(scores)
    omit = "n/a"
    if n > 1:
        removed = [(sum(scores) - v) / (n - 1) for v in scores]
        omit = f"[{min(removed):.5f},{max(removed):.5f}]"
    votes = [mean(one_vote(g, i) for g in days.values()) for i in (0, 1)]
    print(f"{label} eligible={len(calls)} long={sum(x.long for x in calls)} "
          f"matched={nl}+{ns} unmatched={len(calls)-nl-ns} days={n}/{len(counts)} "
          f"below={sum(v < .5 for v in scores)} credits={sum(p.score for p in pairs):g}/{len(pairs)} "
          f"ties={sum(p.score == .5 for p in pairs)}")
    print(f"  R={mean(scores):.5f} {interval(scores)} gap3={mean(raw):.5f} pace={pace:.5f} "
          f"delta={mean(delta):.5f} {interval(delta)} omit={omit} votes={votes[0]:.5f}/{votes[1]:.5f}")
    miss = next((p for p in pairs if not p.score), None)
    if miss:
        a, b = miss.long, miss.short
        print(f"  loss {a.day} long/short rows={a.row}/{b.row} R={a.ratio:.5f}/{b.ratio:.5f}")
    if daily:
        for day, total in sorted(counts.items()):
            group = days.get(day, [])
            used = len({x.row for p in group for x in p[:2]})
            print(f"  {day} eligible={total} unmatched={total-used} "
                  f"credits={sum(p.score for p in group):g}/{len(group)} "
                  f"gap3={sum(p.raw for p in group):g}")


def diagnostics(label, calls, pairs):
    gate = [p for p in pairs if p.long.gated and p.short.gated]
    print(f"  both gated={sum(p.score for p in gate):g}/{len(gate)}")
    if label == "REG":
        days = by_day(pairs)
        deficit = mean(sum(.5-p.score for p in g if p.short.kind == "51") / len(g)
                       for g in days.values())
        other = [p for p in pairs if p.short.kind != "51"]
        print(f"  type51 pairs={len(pairs)-len(other)} deficit={deficit:.5f} "
              f"without51={balanced(other):.5f} on {len(by_day(other))} dates")
        for kind in ("71", "81", "92"):
            selected = [p for p in pairs if p.short.kind == "51" and p.long.kind == kind]
            contribution = sum((.5 - p.score) / len(days[p.long.day]) for p in selected)
            print(f"  {kind} vs 51 pairs={len(selected)} deficit={contribution/len(days):.5f}")
    if label == "birth":
        rest = [p for p in pairs if not (p.long.gated and p.short.gated)]
        local = [p for p in pairs if p.long.recording == p.short.recording]
        other = [p for p in pairs if len(p.short.gaps) != 4]
        print(f"  gated R={balanced(gate):.5f} remaining R={balanced(rest):.5f} pairs={len(rest)}")
        print(f"  within-segment={balanced(local):.5f} pairs={len(local)} "
              f"without5={balanced(other):.5f} pairs={len(other)}")
        removed = [balanced(p for p in pairs if rec not in (p.long.recording, p.short.recording))
                   for rec in sorted({x.recording for x in calls})]
        first = {}
        for x in calls:
            first.setdefault(x.gaps, x.row)
        unique = [p for p in pairs if all(first[x.gaps] == x.row for x in p[:2])]
        print(f"  omit-segment=[{min(removed):.5f},{max(removed):.5f}] "
              f"unique-vectors={balanced(unique):.5f}")
    # Retrospective recording-quality sensitivity only. Never use it to choose R.
    suspect = {x.row for x in calls if x.overflow or min(x.gaps) < 15*MS}
    clean = [p for p in pairs if p.long.row not in suspect and p.short.row not in suspect]
    print(f"  omit short gaps/overflow: {len(suspect)} rows removed, R={balanced(clean):.5f}")


def run(root, daily):
    groups = load(root)
    pacific = groups["pacific"]
    groups["REG"] = [x for x in pacific if x.clan == "REG"]
    groups["other"] = [x for x in pacific if x.clan not in ("REG", "#N/A")]
    for label in ("dev", "old", "apr12", "pacific", "REG", "other", "galapagos", "birth"):
        calls = groups[label]
        pairs = list(matches(calls))
        describe(label, calls, pairs, daily)
        if label in ("dev", "birth"):
            print("  W04 sharp/mild", original(calls))
        if label in ("REG", "birth", "dev"):
            diagnostics(label, calls, pairs)


def self_test(root):
    if not __debug__:
        raise RuntimeError("Run the self-test without Python optimization")
    assert normalize_day("12-05-2016") == normalize_day("12/05/2016") == "2016-05-12"
    assert sample("old", {"Date": "12/04/2016"}) == ("apr12", "2016-04-12")
    for day in ("24/04/2016", "12-05-2016", "13/05/2016"):
        assert sample("old", {"Date": day}) == ("F04", None)
    assert sample("pacific", {"date": "1992"}) == ("partial", None)
    assert sample("dev", {"REC": "sw133a"})[1] is None
    x = Call("d", "c", 1, (100*MS, 100*MS, 100*MS), "a")
    y = x._replace(row=2, recording="b")
    assert disputed([x, y]) == {1, 2}
    assert not disputed([x, y._replace(day="e"), y._replace(recording="a")])
    z = y._replace(gaps=(115*MS,)*3)
    assert close(x, z) and compare(x, z)[0] == .5
    assert not close(x, z._replace(gaps=(115*MS, 115*MS+1, 115*MS)))
    long = x._replace(gaps=x.gaps + (30*MS,)*3, kind="changed")
    assert not list(matches([x, z])) and len(list(matches([long, z]))) == 1
    assert long.ratio == x.ratio and compare(long, z) == compare(x, z)
    assert not list(matches([long, z._replace(clan="other")]))
    padded = {"ICI1": "1", "ICI2": "0", "ICI3": "1", "ICI4": "0", "ICI5": ""}
    assert intervals(padded) == (10**9, 0, 10**9)
    assert min(intervals(padded)) == 0
    assert sum(overflow({"Var44": v}) for v in ("0.01", "0.02", "0.03", "NaN")) == 3
    if (root / FILES["birth"]).is_file():
        with verified(root, FILES["birth"]).open(encoding="utf-8-sig", newline="") as f:
            extras = [(i, len(intervals(row))) for i, row in enumerate(csv.DictReader(f), 1)
                      if overflow(row)]
        assert extras == [(1310, 39), (1722, 39), (4263, 39)]
        print("PASS S05 overflow rows 1310 1722 4263")
    else:
        print("SKIP real overflow rows (S05 absent)")
    print("PASS dates, F04 quarantine, duplicate views, exact tie, 1.15 boundary, "
          "suffix invariance, strata, padding and overflow")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs-dir", type=Path, default=Path.home() / "whales2human-inputs")
    parser.add_argument("--by-date", action="store_true", help="also print daily denominators")
    parser.add_argument("--self-test", action="store_true", help="run checks, including S05 if present")
    args = parser.parse_args()
    if args.self_test:
        self_test(args.inputs_dir)
    else:
        run(args.inputs_dir, args.by_date)
