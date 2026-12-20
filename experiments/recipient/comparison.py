"""Rebuild the PR #94 pressure rule. No external code or network access."""
import csv
import hashlib
from decimal import Decimal
from math import ceil

import numpy as np

from forecast import EARLY, EXTRA, SEC as S, checked, compare, opportunities, sensor
from movement import runs
from timing import present


def reference(root, groups, tags, table):
    early = {d[:3] + suffix for d in EARLY for suffix in d[3:]}
    keys, flags = set(), {}
    for tag in sorted(early | set(tags)):
        z, _, step = sensor(root, tag)
        unit = S / step
        visits = runs(z <= 10, ceil(5*unit)).tolist()
        fast = sorted(c.times[4] for c in groups[tag]
                      if len(c.times) >= 5 and c.times[4]-c.times[0] < S//2)
        for n, (_, k) in enumerate(visits):
            lo, hi = k - round(120*unit), k + round(300*unit)
            if lo < 0 or hi >= len(z) or not z[k] > 10 or not np.isfinite(z[lo:hi+1]).all():
                continue
            end = visits[n+1][0] if n+1 < len(visits) else len(z)
            touches = np.flatnonzero(z[k:min(k+round(60*unit)+1, end)] >= 30)
            if not len(touches):
                continue
            i = k + int(touches[0])
            if (z[i:i+round(10*unit)+1] > 20).all() and z[k:min(hi+1, end)].max() >= 100:
                keys.add((tag, k))
                if tag in early:
                    t = k*step
                    flags[tag, k] = present(fast, t-60*S, t), present(fast, t, t+60*S)
    sequence = "".join(f"{tag},{i}\n" for tag, i in sorted(flags))
    digest = hashlib.sha256(sequence.encode()).hexdigest()
    if digest != "6857cc1a3f5546101d7c6aa2c4a805794961960871cf26841a52159741ca1831":
        raise ValueError("Early pressure keys changed")
    audit = dict(early=len(flags), digest=digest, fast=[sum(x) for x in zip(*flags.values())])
    if table:
        with table.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != (
                    "d351e0a23fc39c2761058f2fd000b4d56c92b973af639eeab09df66ce32d279e"):
                raise ValueError("Expected the PR #94 table at bde65b88")
        with table.open(newline="") as f:
            published = {(r["tag"].removeprefix("sw"), int(r["sample"])):
                         (int(r["fast_pre"]), int(r["fast_post"])) for r in csv.DictReader(f)}
        if flags.keys() != published.keys():
            raise ValueError("Early exit list differs from #94")
        wrong = sorted(k for k in flags if flags[k] != published[k])
        if wrong:
            raise ValueError(f"Different fast flags at {wrong}")
        audit["matched_fast_flags"] = 2 * len(published)
    return keys, audit


def clock(root, groups, tags):
    """Transfer only the S14 onset offset on the disputed alternate recorder."""
    alt = groups["133a"]
    with checked(root, EXTRA).open(newline="") as f:
        records = [r for r in csv.DictReader(f) if r["Tag"] == "sw133a"]
    offsets = set()
    for c, r in zip(alt, records, strict=True):
        offsets.add(c.times[0] - int(Decimal(r["TsTo"])*S))
        if c.role != int(r["Whale"]) or len(c.times[:5]) != min(5, int(r["nClicks"])):
            raise ValueError("Different 133a series")
        for i, time in enumerate(c.times[1:5], 1):
            gaps = sum(Decimal(r[f"ICI{j}"]) for j in range(1, i+1))
            if abs(time - c.times[0] - int(gaps*S)) > 50:
                raise ValueError("Different prefix on 133a")
    offset, = offsets
    moved = [c._replace(times=tuple(t-offset for t in c.times)) for c in alt]
    print(f"133a S01 minus S14 on {len(alt)} starts (s) = {offset/S}")
    train, test = [], []
    for i, tag in enumerate(tags):
        if tag != "133a":
            events, _ = opportunities(groups[tag], sensor(root, tag), False)
            (train if i < 7 else test).extend(events)
    print("Alternate excluding 133a")
    compare(train, test, True)
    events, _ = opportunities(moved, sensor(root, "133a"), False)
    print("Alternate shifting only 133a")
    compare(train, test + events, True)
    return moved
