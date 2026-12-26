"""Inventory only. No estimate of whether the listed focal return has five clicks."""
from __future__ import annotations
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import datetime as dt
from fractions import Fraction as F
import hashlib
import math
from pathlib import Path
import runpy

EXP = Path(__file__).resolve().parents[1]
S19 = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
D19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# SHA-256 of sorted (digest, path) pairs for the 27 S04 workbooks in inputs.sha256.
MAY_PIN = "31d2cf60bea1a9126b5db85d24fadb79bc371c70f48be9350a849ca5fc216f8a"
PINS = {
    "s04_biff.py": "0ed9c3354d0ddb6d7359bc5d4e776a798de44ea8281caf084a098401e3d459b0",
    "join-opening-match.sha256": "a3c9e34a1534e9b3d8a006b299b2efbd8fab8668a9368a34766619b46b19c68c",
}
PAIR = ("2015-03-31", "2015-04-01")


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, digest):
    ensure(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Input mismatch {path.name}")
    return path


def number(s):
    try:
        return F(s)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError):
        return None


@dataclass(frozen=True)
class Mark:
    day: str
    view: str
    rec: str
    bout: str
    idx: int
    role: int | None
    start: F | None
    end: F | None
    alt_end: F | None
    clicks: int
    preferred: bool


def dominica(root):
    with checked(root/S19, D19).open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    ensure(len(rows) == 3933, "S19A row count")
    tags = defaultdict(Counter)
    for r in rows:
        d = dt.date(int(r["Date"][-4:]), 1, 1) + dt.timedelta(days=int(r["Tag"][2:5])-1)
        r["day"] = d.isoformat()
        if r["Tag"] not in ("sw106a", "sw133b"):
            tags[r["day"]][r["Tag"]] += 1
    chosen = {d: min(c, key=lambda t: (-c[t], t)) for d, c in tags.items()}
    for i, r in enumerate(rows):
        s, v, role = (number(r[k]) for k in ("TsTo", "Duration", "Focal"))
        n = int(r["nClicks"])
        end = s+v if s is not None and v is not None and v > 0 else None
        gaps = [number(r[f"ICI{j}"]) for j in range(1,n)] if 2 <= n <= 41 else []
        alt = s+sum(gaps) if s is not None and gaps and all(x and x>0 for x in gaps) else None
        yield Mark(r["day"], r["Tag"], r["REC"], r["Bout"], i,
                   int(role) if role in (0,1) else None, s, end, alt, n,
                   chosen.get(r["day"]) == r["Tag"])


def manifest(name):
    path = EXP / name
    if name != "inputs.sha256":
        checked(path, PINS[name])
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        digest, filename = line.split(maxsplit=1)
        if filename.startswith("S04/") and filename.endswith(".xls"):
            rows.append((digest, filename))
    if name == "inputs.sha256":
        # Hash before conversion to a dict so duplicates cannot hide changed rows.
        payload = "".join(f"{h}  {f}\n" for h, f in sorted(rows)).encode()
        ensure(hashlib.sha256(payload).hexdigest() == MAY_PIN, "Input mismatch S04 in inputs.sha256")
    return {f: h for h, f in rows}


def may(root):
    normal = manifest("inputs.sha256")
    files = manifest("join-opening-match.sha256")
    ensure(len(normal) == 27 and len(files) == 30 and normal.items() <= files.items(), "Sheet set")
    reader = runpy.run_path(str(checked(EXP/"s04_biff.py", PINS["s04_biff.py"])))
    for name, digest in sorted(files.items()):
        path = checked(root/name, digest)
        cells = reader["read_first_sheet"](path)
        rows = defaultdict(dict)
        for (i,j), v in cells.items():
            if i: rows[i][j] = v
        tag = path.stem.split("_")[0]
        day = {"sw140a":"2018-05-20", "sw140b":"2018-05-20", "sw143a":"2018-05-23"}[tag]
        indices = range(1, 1+max(rows))
        roles = [rows[i].get(1) for i in indices]
        use = name in normal and all(f in (0,1) for f in roles)
        for i, f in zip(indices,roles):
            times = [F(v) for j,v in rows[i].items() if j >= 4 and isinstance(v,(int,float))
                     and math.isfinite(v)]
            t = min(times, default=None)
            end = max(times) if len(set(times))>1 else None
            yield Mark(day, path.stem, path.stem, "", i, int(f) if f in (0,1) else None,
                       t, end, end, len(times), use)


def streams(rows, mode):
    result = defaultdict(list)
    for x in rows:
        if mode not in ("wide", "pooled", "unlabelled") and not x.preferred:
            continue
        rec = "" if mode in ("pooled", "unlabelled") else x.rec
        result[x.day, x.view, rec, x.bout if mode == "bout" else ""].append(x)
    return result


def inventory(group, mode):
    wide = mode in ("wide", "pooled", "unlabelled")
    ends = []
    returns = []
    for x in group:
        if x.start is None:
            continue
        end = x.alt_end if mode in ("gaps", "bout") else x.end
        unassigned = mode == "unlabelled" or (x.role is None and wide)
        if x.role == 1 or unassigned:
            returns.append(x.start)
        if end is None or not (x.role == 0 or unassigned) or (not wide and x.clicks < 3):
            continue
        ends.append((end, x.idx, x))
    if mode in ("donor","near"):
        prev = defaultdict(list)
        for t, _, x in sorted(ends, key=lambda e:e[0]):
            prev[x.bout, x.clicks].append(t)
        def eligible(x):
            import bisect
            ts = prev[x.bout, x.clicks]
            j = bisect.bisect_left(ts,x.start)-1
            return j >= 0 and (mode == "donor" or ts[j] >= x.start-60)
        ends = [item for item in ends if eligible(item[2])]
    return sorted(ends, key=lambda r:(r[0], r[1])), sorted(returns)


def count(group, mode):
    cues, starts = inventory(group, mode)
    n = Counter(rows=len(group), cues=len(cues), onsets=len(starts),
                windows=0, responding=0, oracle=0, eligible_with_onset=0)
    last = opt_last = None
    for t, _, _ in cues:
        s = t+1
        j = bisect_right(starts, s)
        yes = j < len(starts) and starts[j] <= s+10
        n["eligible_with_onset"] += int(yes)
        if last is None or s >= last:
            last = s+10
            n["windows"] += 1
            n["responding"] += int(yes)
        if yes and (opt_last is None or s >= opt_last):
            opt_last = s+10
            n["oracle"] += 1
    ensure(n["responding"] <= n["oracle"] <= min(n["windows"],n["onsets"]), "Packing")
    return n


MODES = ("primary", "gaps", "bout", "donor", "near", "wide", "pooled", "unlabelled")


def totals(rows):
    answer = {}
    for mode in MODES:
        days = defaultdict(Counter)
        for (day,*_),group in sorted(streams(rows,mode).items()):
            days[day].update(count(group,mode))
        total = Counter()
        blocks = defaultdict(Counter)
        for day, n in days.items():
            total.update(n)
            blocks["+".join(PAIR) if day in PAIR else day].update(n)
        biggest = min(blocks, key=lambda key:(-blocks[key]["oracle"],key))
        answer[mode] = dict(days=dict(days), total=dict(total), largest=biggest,
                            without_largest={k:v-blocks[biggest][k] for k,v in total.items()})
    return answer
