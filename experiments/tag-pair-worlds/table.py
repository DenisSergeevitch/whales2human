"""Print the pair-world tables from pairs.txt.

    python3 -I experiments/tag-pair-worlds/table.py

Reads experiments/tag-pair-worlds/pairs.txt and writes
experiments/tag-pair-worlds/tables.md. Standard library only. A second run
writes the same bytes. The program does not read the extract and does not
compute a share, a shift, or a position of a real pair. Arithmetic on the
printed numbers is the inside count, the rank, and which side of 0.5 a
printed value sits on.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "pairs.txt"
DEST = HERE / "tables.md"

READINGS = ("main", "clock=-300", "clock=+300", "sonar")
READING_TITLE = {
    "main": "Main",
    "clock=-300": "Clock −300 s",
    "clock=+300": "Clock +300 s",
    "sonar": "Before the first exposure",
}

# The plan's calls, copied as written. Judged against the printed file.
ENCOUNTER_CALLS = (
    ("sw05_199c", "under 0.5"),
    ("sw17_182a", "under 0.5"),
    ("sw17_186b", "under 0.5"),
    ("sw19_241a", "over 0.5"),
    ("sw19_244a", "under 0.5"),
    ("sw19_253c", "abstain"),
    ("sw19_254a", "under 0.5"),
    ("sw19_259b", "under 0.5"),
)
SUMMARY_CALL = "nearer the clock world"
ABOVE_QUOTE = (
    "Above the whole W0 range: the two ordered pairs "
    "`sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` only."
)
NAMED_ABOVE = ("sw19_241a->sw19_241b", "sw19_241b->sw19_241a")

CENSUS_RE = re.compile(r"^census (\S+=\S+(?: \S+=\S+)*)$")
PAIR_RE = re.compile(
    r"^pair (\S+) (\S+) encounter=(\S+) shared_s=(\S+) "
    r"hunts=(\d+),(\d+) kept=(\d+),(\d+) marks=(.*)$"
)
ORDERED_RE = re.compile(
    r"^ordered (\S+) -> (\S+) kept=(\d+) in_hunt=(\S+) shifts=(\d+) "
    r"shift_mean=(\S+) shift_min=(\S+) shift_max=(\S+) "
    r"shifts_at_or_above=(\S+)$"
)
WORLDS_RE = re.compile(
    r"^worlds (\S+)( prefix)? strangers=(\d+) skip_w0=(\d+) skip_w1=(\d+) "
    r"w0_mean=(\S+) w0_min=(\S+) w0_max=(\S+) w1=(\S+) w1_not_1=(\S+)$"
)
POSITION_RE = re.compile(
    r"^position (\S+) -> (\S+) (undefined|\S+)(?: denominator=(\S+))?$"
)
MEAN_RE = re.compile(r"^encounter (\S+) mean=(\S+)$")
ABSTAIN_RE = re.compile(r"^encounter (\S+) abstain$")
LEAVE_RE = re.compile(r"^leave-out (\S+) median=(\S+)$")
ABOVE_RE = re.compile(r"^above_w0=(\d+)(?: (.*))?$")
RARE_RE = re.compile(r"^shifts_under_5pct=(\d+)(?: (.*))?$")
KEPT_RE = re.compile(r"^encounters_kept=(\d+)$")
PREFIX_RE = re.compile(r"^prefix (\S+) (\S+) shared_s=(\S+) cut=(True|False)$")
NOSUCH_RE = re.compile(r"^no-such-part (\S+) (\S+)$")


def fail(message: str) -> None:
    raise SystemExit(message)


def pair_key(caller: str, listener: str) -> str:
    return f"{caller}->{listener}"


def has_mark(marks: str, name: str) -> bool:
    if marks == "none":
        return False
    for part in marks.split(","):
        if part == name or part.startswith(name + ":"):
            return True
    return False


def recovered_inside(kept: int, share: str) -> int | None:
    """Nearest integer to the printed share times the kept count.

    The file prints the share to six decimals. The product has to sit within
    0.001 of an integer. A half, which would depend on rounding ties, fails.
    """
    if share == "none":
        return None
    value = float(share) * kept
    nearest = int(round(value))
    if abs(value - nearest) > 1e-3:
        fail(
            f"printed share {share} of {kept} is not within 0.001 of an integer count"
        )
    return nearest


def rank_parts(n_ge: int | None, n_shifts: int) -> tuple[int, int] | None:
    """(count at or above + 1, shifts + 1). None when the pair has no shift."""
    if n_ge is None or n_shifts <= 0:
        return None
    return (n_ge + 1, n_shifts + 1)


def rank_cell(n_ge: int | None, n_shifts: int) -> str:
    parts = rank_parts(n_ge, n_shifts)
    if parts is None:
        return "none"
    num, den = parts
    return f"{num}/{den} = {num / den:.6f}"


def plan_under_five(n_ge: int | None, n_shifts: int) -> bool:
    """The plan's count: n_ge / n_shifts < 0.05. No shift is not in the count."""
    if n_ge is None or n_shifts <= 0:
        return False
    return n_ge / n_shifts < 0.05


def rank_under_five(n_ge: int | None, n_shifts: int) -> bool:
    """The same count plus one, over the shifts plus one, under 0.05."""
    parts = rank_parts(n_ge, n_shifts)
    if parts is None:
        return False
    num, den = parts
    return num / den < 0.05


def five_cell(n_ge: int | None, n_shifts: int) -> tuple[str, str]:
    if n_ge is None or n_shifts <= 0:
        return ("no shift", "no shift")
    plan = "yes" if plan_under_five(n_ge, n_shifts) else "no"
    ranked = "yes" if rank_under_five(n_ge, n_shifts) else "no"
    return (plan, ranked)


def side_of(token: str) -> str | None:
    """under, over, or equal. None when the position is undefined or absent."""
    if token in (None, "undefined", "none"):
        return None
    value = float(token)
    if value < 0.5:
        return "under"
    if value > 0.5:
        return "over"
    return "equal"


def side_counts(named: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Group encounter names by the side of 0.5 their printed mean sits on."""
    groups = {"under": [], "over": [], "equal": []}
    for name, token in named:
        kind = side_of(token)
        if kind is None:
            fail(f"missing encounter mean {name}")
        groups[kind].append(name)
    return groups


def crosses(left: str, right: str) -> bool:
    """True when two defined positions sit on different sides of 0.5."""
    a, b = side_of(left), side_of(right)
    if a is None or b is None:
        return False
    return a != b


@dataclass
class CensusPair:
    a: str
    b: str
    encounter: str
    shared_s: str
    hunts_a: str
    hunts_b: str
    kept_a: str
    kept_b: str
    marks: str

    def key(self) -> frozenset[str]:
        return frozenset((self.a, self.b))


@dataclass
class Worlds:
    name: str
    prefix: bool
    strangers: str
    skip_w0: str
    skip_w1: str
    w0_mean: str
    w0_min: str
    w0_max: str
    w1: str
    w1_not_1: str


@dataclass
class Ordered:
    caller: str
    listener: str
    kept: int
    share: str
    shifts: int
    shift_mean: str
    shift_min: str
    shift_max: str
    n_ge: str
    position: str = ""
    denominator: str = ""
    worlds: Worlds | None = None

    def n_ge_int(self) -> int | None:
        if self.n_ge == "none":
            return None
        return int(self.n_ge)

    def key(self) -> str:
        return pair_key(self.caller, self.listener)


@dataclass
class Note:
    kind: str
    a: str
    b: str
    shared_s: str = ""
    cut: str = ""


@dataclass
class Reading:
    name: str
    ordered: list[Ordered] = field(default_factory=list)
    notes: list[Note] = field(default_factory=list)
    abstain: list[str] = field(default_factory=list)
    means: list[tuple[str, str]] = field(default_factory=list)
    median: str = ""
    leave: list[tuple[str, str]] = field(default_factory=list)
    label: str = ""
    above: list[str] = field(default_factory=list)
    rare: list[str] = field(default_factory=list)
    encounters_kept: int = -1

    def mean_map(self) -> dict[str, str]:
        return dict(self.means)

    def by_key(self) -> dict[str, Ordered]:
        return {row.key(): row for row in self.ordered}


@dataclass
class Document:
    census: list[tuple[str, str]]
    pairs: list[CensusPair]
    readings: dict[str, Reading]
    t5655: list[str]

    def census_pair(self, caller: str, listener: str) -> CensusPair:
        key = frozenset((caller, listener))
        for pair in self.pairs:
            if pair.key() == key:
                return pair
        fail(f"missing pair {caller} -> {listener}")
        raise AssertionError


def parse_census(line: str) -> list[tuple[str, str]]:
    match = CENSUS_RE.match(line)
    if not match:
        fail("missing census")
    items = []
    for part in match.group(1).split(" "):
        key, value = part.split("=", 1)
        items.append((key, value))
    if not items:
        fail("missing census")
    return items


def parse_pair(line: str) -> CensusPair:
    match = PAIR_RE.match(line)
    if not match:
        fail(f"missing pair line {line}")
    a, b, enc, shared, ha, hb, ka, kb, marks = match.groups()
    return CensusPair(a, b, enc, shared, ha, hb, ka, kb, marks)


def parse_ordered(line: str) -> Ordered:
    match = ORDERED_RE.match(line)
    if not match:
        fail(f"missing pair line {line}")
    caller, listener, kept, share, shifts, mean, lo, hi, n_ge = match.groups()
    return Ordered(
        caller, listener, int(kept), share, int(shifts), mean, lo, hi, n_ge,
    )


def parse_worlds(line: str) -> Worlds:
    match = WORLDS_RE.match(line)
    if not match:
        fail(f"missing worlds line {line}")
    name, prefix, n, s0, s1, mean, lo, hi, w1, not1 = match.groups()
    return Worlds(
        name, prefix is not None, n, s0, s1, mean, lo, hi, w1, not1,
    )


def _names(rest: str | None, count: int, label: str) -> list[str]:
    if count == 0:
        if rest:
            fail(f"{label} says 0 and also lists {rest}")
        return []
    if not rest:
        fail(f"missing {label} names")
    names = rest.split(" ")
    if len(names) != count:
        fail(f"{label} says {count} and lists {len(names)}")
    return names


def parse_summary(lines: list[str], i: int) -> tuple[int, dict]:
    means = []
    while i < len(lines) and lines[i].startswith("encounter ") and " mean=" in lines[i]:
        match = MEAN_RE.match(lines[i])
        if not match:
            fail(f"missing encounter line {lines[i]}")
        means.append((match.group(1), match.group(2)))
        i += 1
    if i >= len(lines) or not lines[i].startswith("median="):
        fail("missing median")
    median = lines[i].split("=", 1)[1]
    i += 1
    leave = []
    while i < len(lines) and lines[i].startswith("leave-out "):
        match = LEAVE_RE.match(lines[i])
        if not match:
            fail(f"missing leave-out line {lines[i]}")
        leave.append((match.group(1), match.group(2)))
        i += 1
    if i >= len(lines) or not lines[i].startswith("reading="):
        fail("missing reading")
    label = lines[i].split("=", 1)[1]
    i += 1
    if i >= len(lines):
        fail("missing above_w0")
    above_m = ABOVE_RE.match(lines[i])
    if not above_m:
        fail("missing above_w0")
    above = _names(above_m.group(2), int(above_m.group(1)), "above_w0")
    i += 1
    if i >= len(lines):
        fail("missing shifts_under_5pct")
    rare_m = RARE_RE.match(lines[i])
    if not rare_m:
        fail("missing shifts_under_5pct")
    rare = _names(rare_m.group(2), int(rare_m.group(1)), "shifts_under_5pct")
    i += 1
    if i >= len(lines):
        fail("missing encounters_kept")
    kept_m = KEPT_RE.match(lines[i])
    if not kept_m:
        fail("missing encounters_kept")
    kept = int(kept_m.group(1))
    if kept != len(means):
        fail(
            f"missing encounter: encounters_kept={kept} and {len(means)} means are printed"
        )
    mean_names = [name for name, _token in means]
    if sorted(name for name, _token in leave) != sorted(mean_names):
        fail("missing encounter in the leave-one-out lines")
    i += 1
    return i, {
        "means": means,
        "median": median,
        "leave": leave,
        "label": label,
        "above": above,
        "rare": rare,
        "encounters_kept": kept,
    }


def _attach(reading: Reading, listener_worlds: dict[str, Worlds], require_worlds: bool) -> None:
    seen = set()
    for row in reading.ordered:
        if row.key() in seen:
            fail(f"duplicate pair {row.key()}")
        seen.add(row.key())
        if not row.position:
            fail(f"missing pair {row.key()} position")
        if not require_worlds:
            continue
        if row.worlds is None:
            if row.listener not in listener_worlds:
                fail(f"missing pair {row.key()} worlds")
            row.worlds = listener_worlds[row.listener]


def parse_body(lines: list[str], i: int, name: str, stop: str | None) -> tuple[int, Reading]:
    reading = Reading(name)
    listener_worlds: dict[str, Worlds] = {}
    positions: dict[str, tuple[str, str]] = {}
    summary_header = "summary" if name == "main" else f"{name} summary"
    while i < len(lines) and lines[i] != stop and lines[i] != summary_header:
        line = lines[i]
        if line == "":
            i += 1
            continue
        if line.startswith("ordered "):
            reading.ordered.append(parse_ordered(line))
        elif line.startswith("worlds "):
            worlds = parse_worlds(line)
            if worlds.prefix:
                if not reading.ordered or reading.ordered[-1].worlds is not None:
                    fail(f"missing pair for worlds {worlds.name}")
                if reading.ordered[-1].listener != worlds.name:
                    fail(
                        f"missing pair {reading.ordered[-1].key()} worlds, "
                        f"got {worlds.name}"
                    )
                reading.ordered[-1].worlds = worlds
            else:
                if worlds.name in listener_worlds:
                    fail(f"missing pair worlds {worlds.name} is printed twice")
                listener_worlds[worlds.name] = worlds
        elif line.startswith("position "):
            match = POSITION_RE.match(line)
            if not match:
                fail(f"missing pair line {line}")
            caller, listener, pos, den = match.groups()
            key = pair_key(caller, listener)
            if key in positions:
                fail(f"missing pair {key} position is printed twice")
            positions[key] = (pos, den or "")
        elif line.startswith("encounter ") and line.endswith(" abstain"):
            match = ABSTAIN_RE.match(line)
            if not match:
                fail(f"missing encounter line {line}")
            reading.abstain.append(match.group(1))
        elif line.startswith("prefix "):
            match = PREFIX_RE.match(line)
            if not match:
                fail(f"missing pair line {line}")
            a, b, shared, cut = match.groups()
            reading.notes.append(Note("prefix", a, b, shared, cut))
        elif line.startswith("no-such-part "):
            match = NOSUCH_RE.match(line)
            if not match:
                fail(f"missing pair line {line}")
            reading.notes.append(Note("no-such-part", match.group(1), match.group(2)))
        else:
            fail(f"missing pair or reading, unexpected line: {line}")
        i += 1
    if i >= len(lines) or lines[i] != summary_header:
        fail(f"missing reading {name}")
    i += 1
    i, summary = parse_summary(lines, i)
    for key, value in summary.items():
        setattr(reading, key, value)
    for row in reading.ordered:
        if row.key() not in positions:
            fail(f"missing pair {row.key()} position")
        row.position, row.denominator = positions[row.key()]
    extra = set(positions) - {row.key() for row in reading.ordered}
    if extra:
        fail(f"missing pair {sorted(extra)[0]}")
    # Clock readings do not print worlds. They use the main reading's worlds.
    _attach(reading, listener_worlds, require_worlds=name in ("main", "sonar"))
    return i, reading


def parse(text: str) -> Document:
    lines = text.splitlines()
    if not lines:
        fail("missing reading main")
    census = parse_census(lines[0])
    pairs: list[CensusPair] = []
    i = 1
    while i < len(lines) and lines[i].startswith("pair "):
        pairs.append(parse_pair(lines[i]))
        i += 1
    if not pairs:
        fail("missing pair")
    while i < len(lines) and lines[i] == "":
        i += 1
    readings: dict[str, Reading] = {}
    i, main = parse_body(lines, i, "main", "clock=-300")
    readings["main"] = main
    block: list[str] = []
    while i < len(lines) and lines[i] != "clock=-300":
        if lines[i] != "":
            block.append(lines[i])
        i += 1
    if not any(line.startswith("T-5655") for line in block):
        fail("missing reading T-5655")
    if not any(line.startswith("encounters_with_a_kept_pair=") for line in block):
        fail("missing encounters_with_a_kept_pair")
    for name, stop in (
        ("clock=-300", "clock=+300"),
        ("clock=+300", "sonar"),
        ("sonar", None),
    ):
        while i < len(lines) and lines[i] == "":
            i += 1
        if i >= len(lines) or lines[i] != name:
            fail(f"missing reading {name}")
        i += 1
        i, readings[name] = parse_body(lines, i, name, stop)
    while i < len(lines) and lines[i] == "":
        i += 1
    if i < len(lines):
        fail(f"unexpected line: {lines[i]}")
    doc = Document(census, pairs, readings, block)
    validate(doc)
    return doc


def absent_sonar(reading: Reading, a: str, b: str) -> bool:
    key = frozenset((a, b))
    for note in reading.notes:
        if note.kind == "no-such-part" and frozenset((note.a, note.b)) == key:
            return True
    return False


def enters(row: Ordered, marks: str, reading: str, sonar_absent: bool) -> bool:
    """The plan's rule for an ordered pair entering an encounter mean."""
    if has_mark(marks, "one-whale"):
        return False
    if reading == "sonar":
        if sonar_absent:
            return False
    elif has_mark(marks, "too-short"):
        return False
    if row.kept < 20:
        return False
    if row.position == "undefined":
        return False
    return True


def _world_max(doc: Document, reading: Reading, row: Ordered) -> str:
    if reading.name == "sonar":
        if row.worlds is None:
            fail(f"missing pair {row.key()} worlds")
        return row.worlds.w0_max
    main_row = doc.readings["main"].by_key().get(row.key())
    if main_row is None or main_row.worlds is None:
        fail(f"missing pair {row.key()} worlds")
    # The clock readings do not recompute the worlds. The listener is the same.
    if reading.name == "main":
        return row.worlds.w0_max
    return main_row.worlds.w0_max


def validate(doc: Document) -> None:
    for name in READINGS:
        if name not in doc.readings:
            fail(f"missing reading {name}")
    encounters = []
    seen_pairs = set()
    for pair in doc.pairs:
        if pair.encounter not in encounters:
            encounters.append(pair.encounter)
        if pair.key() in seen_pairs:
            fail(f"missing pair {pair.a} {pair.b} is printed twice")
        seen_pairs.add(pair.key())
    main = doc.readings["main"]
    for pair in doc.pairs:
        for caller, listener in ((pair.a, pair.b), (pair.b, pair.a)):
            if pair_key(caller, listener) not in main.by_key():
                fail(f"missing pair {caller} -> {listener}")
    printed = set(main.mean_map()) | set(main.abstain)
    for name in encounters:
        if name not in printed:
            fail(f"missing encounter {name}")
    unknown = printed - set(encounters)
    if unknown:
        fail(f"missing encounter {sorted(unknown)[0]}")
    both = set(main.mean_map()) & set(main.abstain)
    if both:
        fail(f"missing encounter {sorted(both)[0]} is both a mean and an abstain")
    for reading in doc.readings.values():
        _validate_reading(doc, reading, encounters)


def _validate_reading(doc: Document, reading: Reading, encounters: list[str]) -> None:
    entering: dict[str, list[Ordered]] = {}
    above = []
    rare = []
    for pair in doc.pairs:
        sonar_absent = reading.name == "sonar" and absent_sonar(reading, pair.a, pair.b)
        directions = (pair_key(pair.a, pair.b), pair_key(pair.b, pair.a))
        present = [key for key in directions if key in reading.by_key()]
        if reading.name == "sonar":
            if sonar_absent and present:
                fail(f"missing pair {pair.a} {pair.b} is both absent and printed")
            if not sonar_absent and len(present) != 2:
                fail(f"missing pair {pair.a} {pair.b}")
            noted = any(
                frozenset((note.a, note.b)) == pair.key() for note in reading.notes
            )
            if not noted:
                fail(f"missing pair {pair.a} {pair.b} sonar note")
        elif len(present) != 2:
            fail(f"missing pair {directions[0] if directions[0] not in present else directions[1]}")
        for key in present:
            row = reading.by_key()[key]
            if enters(row, pair.marks, reading.name, sonar_absent):
                entering.setdefault(pair.encounter, []).append(row)
                if float(row.share) > float(_world_max(doc, reading, row)):
                    above.append(key)
                if plan_under_five(row.n_ge_int(), row.shifts):
                    rare.append(key)
    if set(entering) != set(reading.mean_map()):
        missing = set(entering) - set(reading.mean_map())
        extra = set(reading.mean_map()) - set(entering)
        name = sorted(missing or extra)[0]
        fail(f"missing encounter {name}")
    for name in reading.abstain:
        if name not in encounters:
            fail(f"missing encounter {name}")
        if name in entering:
            fail(f"missing encounter {name} abstains and also has a kept pair")
    if reading.name == "main":
        for name in encounters:
            if name not in entering and name not in reading.abstain:
                fail(f"missing encounter {name}")
    if set(reading.above) != set(above):
        fail(
            f"missing pair in {reading.name} above_w0: "
            f"printed {reading.above}, from the rows {above}"
        )
    if set(reading.rare) != set(rare):
        fail(
            f"missing pair in {reading.name} shifts_under_5pct: "
            f"printed {reading.rare}, from the rows {rare}"
        )


def judge(status: dict[str, str | None], reading: str, above: list[str],
          facts: dict[str, tuple[str, str]]) -> list[dict[str, str]]:
    """Right, wrong, or cannot be told, for each call in the plan.

    status maps an encounter to its printed mean, or None when it abstains.
    A missing encounter fails. facts maps 'a->b' to (share, w0 maximum).
    """
    rows = []
    for name, call in ENCOUNTER_CALLS:
        if name not in status:
            fail(f"missing encounter {name}")
        rows.append(_judge_encounter(name, call, status[name]))
    if reading.casefold() == SUMMARY_CALL.casefold():
        verdict = "right"
    else:
        verdict = "wrong"
    rows.append({
        "quote": SUMMARY_CALL,
        "verdict": verdict,
        "numbers": f'printed reading "{reading}"',
    })
    rows.append(_judge_above(above, facts))
    return rows


def _judge_encounter(name: str, call: str, mean: str | None) -> dict[str, str]:
    quote = f"`{name}`: {call}"
    if call == "abstain":
        if mean is None:
            return {"quote": quote, "verdict": "right", "numbers": "abstain"}
        return {
            "quote": quote,
            "verdict": "wrong",
            "numbers": f"mean {mean}, so the encounter has a kept pair",
        }
    if mean is None:
        return {
            "quote": quote,
            "verdict": "cannot be told",
            "numbers": "abstain, so there is no mean to place on a side of 0.5",
        }
    kind = side_of(mean)
    if kind == "equal":
        return {
            "quote": quote,
            "verdict": "cannot be told",
            "numbers": f"mean {mean} is 0.5",
        }
    wanted = "under" if call == "under 0.5" else "over"
    if call not in ("under 0.5", "over 0.5"):
        fail(f"unknown call {call}")
    if kind == wanted:
        verdict = "right"
    else:
        verdict = "wrong"
    return {
        "quote": quote,
        "verdict": verdict,
        "numbers": f"mean {mean} is {kind} 0.5",
    }


def _judge_above(above: list[str], facts: dict[str, tuple[str, str]]) -> dict[str, str]:
    have = set(above)
    named = set(NAMED_ABOVE)
    for key in sorted(have | named):
        if key not in facts:
            fail(f"missing pair {key}")
    verdict = "right" if have == named else "wrong"
    bits = []
    if above:
        bits.append("printed above the maximum: " + ", ".join(above))
    else:
        bits.append("printed above the maximum: none")
    for key in NAMED_ABOVE:
        share, limit = facts[key]
        relation = "above" if float(share) > float(limit) else "not above"
        shown = key.replace("->", " -> ")
        bits.append(f"{shown} share {share}, W0 maximum {limit}, {relation}")
    extra = sorted(have - named)
    if extra:
        bits.append("not named, and above: " + ", ".join(extra))
    return {"quote": ABOVE_QUOTE, "verdict": verdict, "numbers": "; ".join(bits)}


def _cell(value: object) -> str:
    text = str(value)
    if "|" in text or "\n" in text:
        fail(f"table cell contains a bar or a break: {text!r}")
    return text


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = [
        "| " + " | ".join(_cell(cell) for cell in row) + " |"
        for row in rows
    ]
    return "\n".join([head, sep, *body])


def position_cell(row: Ordered) -> str:
    if row.position == "undefined":
        den = row.denominator or "none"
        return f"undefined, denominator {den}"
    return row.position


def side_sentence(reading: Reading) -> str:
    groups = side_counts(reading.means)
    n = len(reading.means)
    under, over, equal = groups["under"], groups["over"], groups["equal"]
    text = (
        f"Of the {n} encounters with a mean in this reading, "
        f"{len(under)} are under 0.5, {len(over)} are over 0.5, "
        f"and {len(equal)} are equal to 0.5."
    )
    if over:
        text += " Over 0.5: " + ", ".join(f"`{name}`" for name in over) + "."
    if equal:
        text += " Equal to 0.5: " + ", ".join(f"`{name}`" for name in equal) + "."
    return text


def _facts(doc: Document) -> dict[str, tuple[str, str]]:
    facts = {}
    for row in doc.readings["main"].ordered:
        if row.worlds is None:
            fail(f"missing pair {row.key()} worlds")
        facts[row.key()] = (row.share, row.worlds.w0_max)
    return facts


def _status(reading: Reading) -> dict[str, str | None]:
    status: dict[str, str | None] = {name: token for name, token in reading.means}
    for name in reading.abstain:
        status[name] = None
    return status


def render(doc: Document) -> str:
    parts = [
        "# Tables",
        "",
        "Printed by `table.py` from `pairs.txt`. The program reads no other file. "
        "A second run writes the same bytes.",
        "",
        "Inside is the nearest integer to the printed share times the kept count. "
        "Rank is the number of shifts at or above the real share, plus one, over "
        "the number of shifts plus one. Plan under 5% is the plan's count, "
        "shifts at or above divided by the number of shifts, strictly under 0.05. "
        "Rank under 5% applies that cut to the rank instead. A pair with no shift "
        "is in neither count.",
        "",
        "A pair is in the mean when it is not marked one-whale, it is not "
        "too-short (on the sonar reading, not named no-such-part), the reading "
        "keeps at least 20 of the caller's buzzes, and the position is defined.",
        "",
        _census(doc),
        _means_section(doc),
        _listener_section(doc),
        _pairs_section(doc),
        _position_section(doc),
        _summary_section(doc),
        _below_section(doc),
        _cross_section(doc),
        _sonar_section(doc),
        _prediction_section(doc),
        _t5655_section(doc),
    ]
    return "\n".join(parts).rstrip() + "\n"


def _census(doc: Document) -> str:
    keys = [key for key, _value in doc.census]
    values = [value for _key, value in doc.census]
    pair_rows = []
    for pair in doc.pairs:
        pair_rows.append([
            f"{pair.a} {pair.b}",
            pair.encounter,
            pair.shared_s,
            f"{pair.hunts_a}, {pair.hunts_b}",
            f"{pair.kept_a}, {pair.kept_b}",
            pair.marks,
        ])
    return "\n".join([
        "## Census",
        "",
        md_table(keys, [values]),
        "",
        "## Overlapping pairs",
        "",
        md_table(
            ["Pair", "Encounter", "Shared s", "Hunts", "Kept buzzes", "Marks"],
            pair_rows,
        ),
        "",
    ])


def _means_section(doc: Document) -> str:
    names = []
    for pair in doc.pairs:
        if pair.encounter not in names:
            names.append(pair.encounter)
    rows = []
    for name in names:
        row = [name]
        for reading_name in READINGS:
            reading = doc.readings[reading_name]
            if name in reading.mean_map():
                token = reading.mean_map()[name]
                row.append(f"{token} ({side_of(token)})")
            elif name in reading.abstain:
                row.append("abstain")
            elif reading_name != "main" and name in doc.readings["main"].abstain:
                row.append("not in this summary")
            else:
                fail(f"missing encounter {name}")
        rows.append(row)
    blocks = [
        "## Encounter means",
        "",
        md_table(["Encounter", *[READING_TITLE[n] for n in READINGS]], rows),
        "",
    ]
    for reading_name in READINGS:
        reading = doc.readings[reading_name]
        blocks.append(f"{READING_TITLE[reading_name]}. {side_sentence(reading)}")
        blocks.append("")
    return "\n".join(blocks)


def _listener_section(doc: Document) -> str:
    rows = []
    seen = set()
    for row in doc.readings["main"].ordered:
        worlds = row.worlds
        if worlds is None:
            fail(f"missing pair {row.key()} worlds")
        if worlds.name in seen:
            continue
        seen.add(worlds.name)
        rows.append([
            worlds.name, worlds.strangers, worlds.skip_w0, worlds.skip_w1,
            worlds.w0_mean, worlds.w0_min, worlds.w0_max, worlds.w1,
            worlds.w1_not_1,
        ])
    return "\n".join([
        "## Listener worlds, main reading",
        "",
        "One row per listener. The clock readings use these same worlds. "
        "The sonar reading prints its own, on the shorter interval.",
        "",
        md_table(
            ["Listener", "Strangers", "Skip W0", "Skip W1", "W0 mean",
             "W0 minimum", "W0 maximum", "W1", "W1 not 1"],
            rows,
        ),
        "",
    ])


def _pair_rows(doc: Document, encounter: str) -> list[list[object]]:
    main = doc.readings["main"]
    rows = []
    for row in main.ordered:
        pair = doc.census_pair(row.caller, row.listener)
        if pair.encounter != encounter:
            continue
        worlds = row.worlds
        if worlds is None:
            fail(f"missing pair {row.key()} worlds")
        inside = recovered_inside(row.kept, row.share)
        plan, ranked = five_cell(row.n_ge_int(), row.shifts)
        in_mean = enters(row, pair.marks, "main", False)
        rows.append([
            row.caller,
            row.listener,
            row.kept,
            "none" if inside is None else inside,
            row.share,
            worlds.w0_mean,
            worlds.w0_min,
            worlds.w0_max,
            worlds.w1,
            row.shifts,
            row.shift_mean,
            row.shift_min,
            row.shift_max,
            row.n_ge,
            rank_cell(row.n_ge_int(), row.shifts),
            plan,
            ranked,
            position_cell(row),
            "yes" if in_mean else "no",
            pair.marks,
        ])
    if not rows:
        fail(f"missing encounter {encounter}")
    return rows


PAIR_HEADERS = [
    "Caller", "Listener", "Kept", "Inside", "Share", "W0 mean", "W0 minimum",
    "W0 maximum", "W1", "Shifts", "Shift mean", "Shift minimum", "Shift maximum",
    "At or above", "Rank", "Plan under 5%", "Rank under 5%", "Position",
    "In the mean", "Marks",
]


def _pairs_section(doc: Document) -> str:
    names = []
    for pair in doc.pairs:
        if pair.encounter not in names:
            names.append(pair.encounter)
    blocks = ["## Ordered pairs, main reading", ""]
    for name in names:
        reading = doc.readings["main"]
        if name in reading.mean_map():
            shown = f"mean {reading.mean_map()[name]}"
        elif name in reading.abstain:
            shown = "abstain"
        else:
            fail(f"missing encounter {name}")
        blocks.append(f"### {name}")
        blocks.append("")
        blocks.append(shown)
        blocks.append("")
        blocks.append(md_table(PAIR_HEADERS, _pair_rows(doc, name)))
        blocks.append("")
    return "\n".join(blocks)


def _lookup_position(reading: Reading, caller: str, listener: str, sonar_absent: bool) -> str:
    if reading.name == "sonar" and sonar_absent:
        return "no such part"
    row = reading.by_key().get(pair_key(caller, listener))
    if row is None:
        fail(f"missing pair {caller} -> {listener}")
    return position_cell(row)


def _position_section(doc: Document) -> str:
    rows = []
    for pair in doc.pairs:
        for caller, listener in ((pair.a, pair.b), (pair.b, pair.a)):
            absent = absent_sonar(doc.readings["sonar"], pair.a, pair.b)
            rows.append([
                pair.encounter,
                f"{caller} -> {listener}",
                *[
                    _lookup_position(doc.readings[name], caller, listener, absent)
                    for name in READINGS
                ],
            ])
    return "\n".join([
        "## Position in the four readings",
        "",
        md_table(
            ["Encounter", "Ordered pair", *[READING_TITLE[n] for n in READINGS]],
            rows,
        ),
        "",
    ])


def _summary_section(doc: Document) -> str:
    summary_rows = []
    leave_rows = []
    count_rows = []
    for name in READINGS:
        reading = doc.readings[name]
        summary_rows.append([
            READING_TITLE[name], reading.encounters_kept, reading.median, reading.label,
        ])
        for enc, med in reading.leave:
            leave_rows.append([READING_TITLE[name], enc, med])
        above = ", ".join(reading.above) if reading.above else "none"
        rare = ", ".join(reading.rare) if reading.rare else "none"
        count_rows.append([
            READING_TITLE[name], len(reading.above), above, len(reading.rare), rare,
        ])
    return "\n".join([
        "## Summaries",
        "",
        md_table(
            ["Reading", "Encounters kept", "Median", "Reading the rule gives"],
            summary_rows,
        ),
        "",
        "## Leave-one-out medians",
        "",
        md_table(["Reading", "Encounter left out", "Median of the rest"], leave_rows),
        "",
        "## Counts beside the summary",
        "",
        md_table(
            ["Reading", "Above the W0 maximum", "Pairs",
             "Shifts under 5% by the plan", "Pairs"],
            count_rows,
        ),
        "",
    ])


def _below_section(doc: Document) -> str:
    rows = []
    for row in doc.readings["main"].ordered:
        if row.position == "undefined":
            continue
        if float(row.position) < 0:
            pair = doc.census_pair(row.caller, row.listener)
            in_mean = enters(row, pair.marks, "main", False)
            rows.append([
                f"{row.caller} -> {row.listener}",
                row.position,
                "yes" if in_mean else "no",
            ])
    return "\n".join([
        "## Positions below 0, main reading",
        "",
        f"{len(rows)} ordered pairs have a negative position.",
        "",
        md_table(["Ordered pair", "Position", "In the mean"], rows),
        "",
    ])


def _cross_section(doc: Document) -> str:
    blocks = [
        "## Ordered pairs that change side of 0.5",
        "",
        "A change is counted only when both readings give a defined position "
        "and the two positions sit on different sides of 0.5. No such part, "
        "and an undefined position, are not a change.",
        "",
    ]
    main = doc.readings["main"]
    for name in READINGS:
        if name == "main":
            continue
        other = doc.readings[name]
        rows = []
        for row in main.ordered:
            left = row.position
            partner = other.by_key().get(row.key())
            if partner is None:
                continue
            right = partner.position
            if crosses(left, right):
                rows.append([
                    f"{row.caller} -> {row.listener}",
                    f"{side_of(left)} {left}",
                    f"{side_of(right)} {right}",
                ])
        blocks.append(
            f"{READING_TITLE[name]}: {len(rows)} ordered pairs change side of 0.5 "
            f"from the main reading."
        )
        blocks.append("")
        if rows:
            blocks.append(md_table(
                ["Ordered pair", "Main", READING_TITLE[name]],
                rows,
            ))
            blocks.append("")
    return "\n".join(blocks)


def _sonar_section(doc: Document) -> str:
    rows = []
    for note in doc.readings["sonar"].notes:
        if note.kind == "no-such-part":
            rows.append([f"{note.a} {note.b}", "no such part", "", ""])
        else:
            rows.append([f"{note.a} {note.b}", note.shared_s, note.cut, "prefix"])
    return "\n".join([
        "## Sonar prefix",
        "",
        md_table(["Pair", "Shared s before the cut", "Cut binds", "What was printed"], rows),
        "",
    ])


def _prediction_section(doc: Document) -> str:
    found = judge(
        _status(doc.readings["main"]),
        doc.readings["main"].label,
        doc.readings["main"].above,
        _facts(doc),
    )
    rows = [[row["quote"], row["verdict"], row["numbers"]] for row in found]
    return "\n".join([
        "## Predictions",
        "",
        "The first column names the encounter and gives the plan's call for it "
        "from the plan's table; the last row is the plan's sentence. Right means the printed "
        "file matches that call. Wrong means it falls on the other side, a "
        "called abstention has a kept pair, the printed reading is not the one "
        "named, or the pairs above the W0 maximum are not the two named pairs. "
        "Cannot be told means the mean is 0.5, or a called side has no mean.",
        "",
        md_table(["Plan's call", "Verdict", "Numbers"], rows),
        "",
    ])


def _t5655_section(doc: Document) -> str:
    body = "\n".join(doc.t5655)
    return "\n".join([
        "## T-5655",
        "",
        "Printed as in `pairs.txt`.",
        "",
        "```",
        body,
        "```",
        "",
    ])


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    doc = parse(text)
    DEST.write_bytes(render(doc).encode("utf-8"))


if __name__ == "__main__":
    sys.exit(main())
