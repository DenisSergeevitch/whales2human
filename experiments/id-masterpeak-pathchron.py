"""Audit per-tag time splits independently of clock estimation. Python 3."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations, groupby, product
from pathlib import Path

getcontext().prec = 60
PAIRS = list(combinations(("sw078a", "sw078b", "sw078c"), 2))
PAIRS.extend((x+"a", x+"b") for x in ("sw090", "sw091", "sw119", "sw133"))
STATES = ("train", "trim", "test")


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def clicks(row):
    n = int(row["nClicks"])
    gaps = tuple(D(row.get(f"ICI{k}") or "NaN") for k in range(1, n))
    if n > 0 and all(g.is_finite() and g > 0 for g in gaps):
        return gaps


def split(rows, ids):
    recs = defaultdict(list)
    for i in ids:
        recs[rows[i]["REC"]].append(i)
    assert all(recs)
    t = {i: D(rows[i]["TsTo"]) for i in ids}
    end = {i: t[i] + D(rows[i]["Duration"]) for i in ids}
    assert all(t[i].is_finite() and end[i].is_finite() and end[i] >= t[i] for i in ids)
    gaps = {i: clicks(rows[i]) for i in ids}
    actual = {i: t[i] + sum(gaps[i]) for i in ids if gaps[i] is not None}
    err = {i: abs(actual[i]-end[i]) for i in actual}
    lo = {r: min(t[i] for i in rr) for r, rr in recs.items()}
    hi = {r: max(end[i] for i in rr) for r, rr in recs.items()}
    order = sorted(recs, key=lambda r: (lo[r], r))
    train = {i for r in order[:len(order)//2] for i in recs[r]}
    later = set(ids) - train
    bound = max((end[i] for i in train), default=D("-Infinity"))
    state = {i: "train" if i in train else "trim" if t[i] <= bound else "test" for i in ids}
    runs = Counter(k for k, _ in groupby(rows[i]["REC"] for i in ids))
    metrics = dict(rows=len(ids), recs=len(recs), train_recs=len(order)//2,
                   duplicate_rows=len(ids)-len({tuple(rows[i].values()) for i in ids}),
                   repeated_starts=len(ids)-len(set(t.values())),
                   repeated_trains=len(actual)-len({(t[i], gaps[i]) for i in actual}),
                   backwards=sum(t[i] > t[j] for i, j in zip(ids, ids[1:])),
                   disjoint_runs=sum(n > 1 for n in runs.values()),
                   overlapping_rec_pairs=sum(hi[x] >= lo[y] for x, y in combinations(order, 2)),
                   missing_ici_end=len(ids)-len(actual), max_error_s=max(err.values(), default="NA"),
                   above_ms=sum(v > D(".001") for v in err.values()),
                   boundary_s=bound if train else "NA", ici_shift_s="NA", reclassified="NA")
    if train and train <= actual.keys():
        alt = max(actual[i] for i in train)
        metrics.update(ici_shift_s=alt-bound,
                       reclassified=sum((t[i] > bound) != (t[i] > alt) for i in later))
    for label in STATES:
        metrics[label] = sum(v == label for v in state.values())
    return metrics, state


def audit(root):
    rows = dict(enumerate(read(root/"S19A/retagged.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2))
    tags = sorted(set(x for pair in PAIRS for x in pair))
    ids = {tag: [i for i in rows if rows[i]["Tag"] == tag] for tag in tags}
    date, stats, state = {}, {}, {}
    for tag in tags:
        raw, = {rows[i]["Date"] for i in ids[tag]}
        date[tag] = datetime.strptime(raw.replace("מרץ","03").replace("מאי","05"), "%d-%m-%Y").date().isoformat()
        stats[tag], part = split(rows, ids[tag])
        state.update(part)

    links = defaultdict(list)
    for r in read(root/"coda-pairs-62225543.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if r["table"] == "S19A":
            a, b = int(r["line"]), int(r["other_line"])
            pair = rows[a]["Tag"], rows[b]["Tag"]
            assert pair == (r["tag"], r["other_tag"]) and date[pair[0]] == date[pair[1]]
            links[pair].append((a, b))
    assert set(links) == set(PAIRS)
    listed = [link for group in links.values() for link in group]
    assert len(set(listed)) == len(listed) == 461
    rec = {i: (rows[i]["Tag"], rows[i]["REC"]) for i in state}
    blocked = {rec[j] for a, b in listed for i, j in ((a, b), (b, a))
               if state[i] == "train" and state[j] != "train"}
    for tag in tags:
        test = [i for i in ids[tag] if state[i] == "test"]
        strict = [i for i in test if rec[i] not in blocked]
        yield dict(unit="tag", date=date[tag], tag=tag, **stats[tag],
                   test_recs=len({rec[i] for i in test}), kept_rows=len(strict),
                   kept_recs=len({rec[i] for i in strict}))
    total = 0
    for pair in PAIRS:
        group = links[pair]
        freq = Counter(i for link in group for i in link)
        unique = [(a, b) for a, b in group if freq[a] == freq[b] == 1]
        total += len(unique)
        for label, src in (("listed", group), ("unique", unique)):
            counts = Counter((state[a], state[b]) for a, b in src)
            kept = sum(state[a] == state[b] == "test" and rec[a] not in blocked and rec[b] not in blocked
                       for a, b in src)
            yield dict(unit=label, date=date[pair[0]], tag="-".join(pair), links=len(src),
                       **{f"{a}_{b}": counts[a, b] for a, b in product(STATES, repeat=2)}, kept_links=kept)
    assert total == 455


if __name__ == "__main__":
    data = list(audit(Path(sys.argv[1])))
    fields = list(dict.fromkeys(k for row in data for k in row))
    with Path(__file__).with_suffix(".csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
