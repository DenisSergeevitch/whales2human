"""S19A reconstruction. As in #4016, one retained tag per day."""
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations

from geometry import MS2


PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = """sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b
          sw097a sw100b sw103a sw115b sw133a sw134a""".split()
DAYS = {tag: ("090+091" if tag in {"sw090a", "sw091b"} else tag) for tag in TAGS}


@dataclass(frozen=True)
class Call:
    line: int
    block: tuple
    role: tuple
    form: tuple
    times: tuple

    @property
    def duration(self):
        return self.times[-1] - self.times[0]

    @property
    def day(self):
        return DAYS[self.block[0]]


def read(path, field):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S19A SHA256")
    blocks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            block = row["Tag"], row["REC"], row["Bout"]
            if block[0] not in TAGS or not all(block) or not row[field]:
                continue
            if not row["Whale"] or row["Focal"] not in {"0.0", "1.0"}:
                continue
            n = F(row["nClicks"])
            if n.denominator != 1 or not 3 <= n <= 41:
                continue
            gaps = [F(row[f"ICI{k}"] or "0") for k in range(1, 41)]
            used = gaps[:int(n)-1]
            if min(used) < F(15, 1000) or any(gaps[int(n)-1:]):
                continue
            times = [F(row["TsTo"])]
            for gap in used:
                times.append(times[-1] + gap)
            role = int(F(row["Focal"])), F(row["Whale"])
            blocks[block].append(Call(line, block, role, (int(n), row[field]), tuple(times)))
    return blocks


def pairs(group, counts):
    degree = Counter()
    kept = []
    for a, b in combinations(group, 2):
        if min(a.times[-1], b.times[-1]) <= max(a.times[0], b.times[0]):
            continue
        degree.update((a.line, b.line))
        if a.role[0] == b.role[0] or a.role[1] == b.role[1]:
            continue
        counts["before"] += 1
        if any(abs(x-y) <= MS2 for x in a.times for y in b.times):
            counts["duplicate"] += 1
            continue
        kept.append((a, b) if a.role[0] else (b, a))
    templates = Counter((c.role, c.form) for pair in kept for c in pair)
    if max(templates.values(), default=0) < 2:
        counts["no_repeat"] += len(kept)
        kept.clear()
    return kept, degree


def latest(solos, pair, matching):
    cutoff = min(c.times[0] for c in pair)
    return tuple(max((s for s in solos if s.role == c.role and s.times[-1] < cutoff
                      and (not matching or s.form == c.form)),
                     key=lambda s: (s.times[-1], s.line), default=None)
                 for c in pair)


@dataclass(frozen=True)
class Forecast:
    current: tuple
    past: tuple
    isolated: bool
    previous: tuple | None

    @property
    def day(self):
        return self.current[0].day


def forecasts(blocks, matching, prefix_check=None):
    counts = Counter(blocks=len(blocks), rows=sum(map(len, blocks.values())))
    panel = []
    source_rows = set()
    for group in blocks.values():
        kept, degree = pairs(group, counts)
        if not kept:
            continue
        counts["blocks_kept"] += 1
        counts["kept"] += len(kept)
        solos = [s for s in group if not degree[s.line]]
        for pair in kept:
            source_rows.update(c.line for c in pair)
            past = latest(solos, pair, matching)
            if prefix_check:
                prefix_check(group, pair, past, matching)
            if not all(past):
                counts["missing_" + "".join(k for k, c in zip("AB", past) if not c)] += 1
                continue
            isolated = all(degree[c.line] == 1 for c in pair)
            first, second = sorted(past, key=lambda c: c.times[0])
            previous = None
            if second.times[0] - first.times[-1] <= 3:
                older = latest(solos, past, matching)
                if prefix_check:
                    prefix_check(group, past, older, matching)
                if all(older):
                    previous = older
                else:
                    counts["prior_missing"] += 1
            else:
                counts["prior_far"] += 1
            panel.append(Forecast(pair, past, isolated, previous))
    counts["distinct"] = len(source_rows)
    return panel, counts
