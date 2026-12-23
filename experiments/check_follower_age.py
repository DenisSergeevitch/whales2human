"""Streaming check of the T02 open comparison. Uses no follower_age imports."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

TAGS = set("sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b "
           "sw097a sw100b sw103a sw115b sw133b sw134a".split())
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def tally(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Wrong S19A checksum")
    streams = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            if row["Tag"] in TAGS:
                t = round(Decimal(row["TsTo"]) * 1_000_000)
                streams[row["Tag"], row["REC"], row["Bout"]][t].append((i, row["Whale"]))

    scores = Counter()
    for seq in streams.values():
        last, after, prev, pending = {}, {}, None, None
        for t, batch in sorted(seq.items()):
            if len(batch) != 1:
                last, after, prev, pending = {}, {}, None, None
                continue
            line, a = batch[0]
            if prev:
                time, role = prev
                if role != a and 100_000 <= t-time <= 4_000_000:
                    after[role] = (t, a)
                    if pending:
                        f, order, start, distinct = pending
                        scores["cases"] += 1
                        scores["follower"] += int(f == a)
                        scores["order"] += int(order == a)
                        scores["outsider"] += int(a not in last)
                        scores["follower among latest two"] += int(distinct < 2)
                        if f != order:
                            assert distinct >= 2
                            scores["different"] += 1
                            scores["both miss"] += int(a not in (f, order))
                            print("A line", start, "Y line", line, "F, order, Y", f, order, a)
            pending = None
            first = after.pop(a, None)
            others = sorted((u, r) for r, u in last.items() if r != a)
            if first and len(others) >= 2:
                at, f = first
                if last[f] == at:
                    # Without a restart, F's rank is one plus the number
                    # of distinct other roles heard between F and A.
                    distinct = sum(u > at for u, r in others)
                    order = others[-2 if distinct else -1][1]
                    assert (f != order) == (distinct >= 2)
                    pending = (f, order, line, distinct)
            last[a] = t
            prev = (t, a)
    return scores


if __name__ == "__main__":
    print(tally(Path(sys.argv[1])))
