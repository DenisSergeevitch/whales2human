"""T02. A local-sounding cue and B's next rhythm. See local-echo-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
from typing import NamedTuple

S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091b 097a 100b 115b 133b 134a".split()
REF = {"EC1": "DRTV", "EC2": "KP"}


def center(vectors):
    return tuple(map(mean, zip(*vectors, strict=True)))


def distance(x, y):
    return sum((a-b)**2 for a, b in zip(x, y, strict=True))


def table(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file)
    with file.open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def shape(g):
    if len(g) >= 4 and min(g[:4]) > 0:
        return tuple(a/sum(g[:4]) for a in g[:4])


def reference(file):
    units = defaultdict(lambda: defaultdict(list))
    for _, r in table(file, S01):
        if r["Unit"] not in set(REF[r["Clan"]]) or int(r["nClicks"]) < 5:
            continue
        v = shape([float(r[f"ICI{i}"]) for i in range(1, 5)])
        if v:
            units[r["Unit"]][r["Date"]].append(v)
    print("reference calls", {u: sum(map(len, d.values())) for u, d in units.items()})
    profiles = {u: center(center(g) for g in dates.values()) for u, dates in units.items()}
    return {k: center(profiles[u] for u in us) for k, us in REF.items()}


class Call(NamedTuple):
    row: int
    start: float
    n: int
    g: tuple
    flag: str
    tag: str


def recordings(file):
    clips, index = defaultdict(list), defaultdict(list)
    for i, r in table(file, S19A):
        tag = r["Tag"][2:]
        assert r["Unit"] not in set("DRTVKP")
        n = int(r["nClicks"])
        g = tuple(float(r[f"ICI{k}"]) for k in range(1, min(41, n)))
        x = Call(i, float(r["TsTo"]), n, g, r["Focal"], tag)
        index[tag[:3], n].append(x)
        if tag in EARLY+LATER+["103a"]:
            clips[tag, r["REC"]].append(x)
    bad = {x.row for group in index.values() for x in group
           if x.n > 41 or any(x.tag != y.tag and
               all(abs(a-b) <= .002 for a, b in zip(x.g, y.g)) for y in group)}
    print("rows selected, disputed or incomplete all tags",
          sum(map(len, clips.values())), len(bad))
    return clips, bad


def trials(ref, clips, bad):
    counts = Counter()
    for (tag, rec), rows in sorted(clips.items()):
        if any(x.flag not in ("0.0", "1.0") for x in rows):
            counts["unknown clips"] += 1
            counts["unknown clip rows"] += len(rows)
            continue
        wearers = sorted((x for x in rows if x.flag == "1.0"), key=lambda x: (x.start, x.row))
        for before, target in zip(wearers, wearers[1:]):
            counts["adjacent"] += 1
            candidates = [x for x in rows if x.flag == "0.0" and
                          before.start+sum(before.g) < x.start < target.start
                          and x.start-before.start <= 30]
            if not candidates:
                counts["no cue"] += 1
                continue
            cue = min(candidates, key=lambda x: (x.start, x.row))
            ids = before.row, cue.row, target.row
            if not bad.isdisjoint(ids):
                counts["disputed"] += 1
                continue
            old, sound, true = map(shape, (before.g, cue.g, target.g))
            if None in (old, sound, true):
                counts["short"] += 1
                continue
            lag = target.start-cue.start-sum(cue.g[:4])
            if not .15 <= lag <= 6:
                counts["outside"] += 1
                continue
            local, other = ("EC2", "EC1") if tag == "103a" else ("EC1", "EC2")
            familiar = distance(sound, ref[local]) < distance(sound, ref[other])
            copy = center((old, sound))
            predictions = (copy if familiar else old, old, copy, old if familiar else copy)
            losses = tuple(distance(p, true) for p in predictions)
            counts["scored"] += 1
            print("case", tag, *ids, int(familiar), *losses)
            yield tag, cue.start, ids, familiar, losses
    print("filter", dict(counts))


def score(rows, tags, name, disjoint=False, reverse=False):
    used, days = set(), defaultdict(list)
    n = local = 0
    for tag, _, keys, sound, losses in sorted(rows, reverse=reverse):
        if tag not in tags or (disjoint and not used.isdisjoint(keys)):
            continue
        used.update(keys)
        days[tag].append(losses)
        n += 1
        local += sound
    if not days:
        print(name, "no trials")
        return
    if name == "EC1":
        for tag, data in days.items():
            print("day", tag, len(data), *center(data))
    values = center(center(data) for data in days.values())
    print(name, n, local, len(days), *values, "fraction saved",
          *[1-values[0]/r if r else None for r in values[1:]])
    return max(days, key=lambda k: (len(days[k]), k))


def run(dc, retag):
    cases = list(trials(reference(dc), *recordings(retag)))
    tags = EARLY+LATER
    top = score(cases, tags, "EC1")
    score(cases, EARLY, "early")
    score(cases, LATER, "later")
    score(cases, ["103a"], "EC2")
    score(cases, tags, "disjoint", True)
    score(cases, [k for k in tags if k != top], f"omit {top}")
    # Post hoc influence diagnostics, not alternative decision rules.
    score(cases, tags, "diagnostic reverse disjoint", True, True)
    score(cases, [k for k in tags if k != "091b"], "diagnostic omit 091b disjoint", True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
