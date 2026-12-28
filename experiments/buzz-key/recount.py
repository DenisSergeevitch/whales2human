"""Pure Python recount from pinned primitive columns, with no study imports."""
import argparse
import csv
import gzip
import hashlib
import math
import re
import struct
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path


def read(path, digest, start, n):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Unexpected input digest")
    with gzip.open(path) as f:
        f.seek(start)
        return f.read(n)


def column(data, pos, size):
    for _ in range(size):
        code, n = struct.unpack_from(">Ii", data, pos)
        assert code & 255 == 9 and -1 <= n < 65536
        yield data[pos+8:pos+8+max(0, n)]
        pos += 8 + max(0, n)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("supplement", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("Keep assertions enabled")
    b = read(args.supplement, "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
             0, 2693248)
    names = [s.decode() for s in re.findall(rb"sw19_\d{3}[abdc]", b[212724:213047])]
    assert len(set(names)) == len(names) == 17
    records = zip(struct.unpack_from(">17710i", b, 141854),
                  struct.unpack_from(">17710d", b, 64), struct.unpack_from(">17710d", b, 779807))
    rows, start, ticks = {}, defaultdict(list), defaultdict(list)
    for i, (code, stamp, y) in enumerate(records, 1):
        k = names[code - 1]
        start[k].append(round(1000 * stamp))
        ticks[k].append(i)
        rows[i] = k, round(1000 * stamp), str(int(y)) if math.isfinite(y) else ""
    assert all(t == sorted(set(t)) for t in start.values())

    off = 527381899
    a = read(args.archive, "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
             off, 534988669 - off)
    names = [s.decode() for s in re.findall(rb"sw\d{2}_\d{3}[abcd]", a[16 + 53567 * 4:527596981 - off])]
    assert len(names) == len(set(names)) == 44
    tag_ids = struct.unpack_from(">53567i", a, 16)
    times = struct.unpack_from(">53567d", a, 528025533 - off)
    labels = column(a, 528882697 - off, len(times))
    previous = column(a, 531754608 - off, len(times))
    links, covered, by_tag = {}, set(), defaultdict(list)
    nonrepeat = Counter()
    for i, (code, stamp, label, prev) in enumerate(zip(tag_ids, times, labels, previous), 1):
        k = names[code - 1]
        if math.isfinite(stamp):
            covered.add(k)
        if label != b"BUZZ" or not k.startswith("sw19_"):
            continue
        row = 0
        if math.isfinite(stamp):
            u = round(1000 * stamp)
            by_tag[k].append(u)
            j = bisect_right(start[k], u) - 1
            if j >= 0 and u < start[k][j] + 60000:
                row = ticks[k][j]
        links[i] = row
        if prev != b"BUZZ":
            nonrepeat[row] += 1
    with (args.output / "events.csv").open(encoding="utf-8") as f:
        physical = list(csv.DictReader(f))
        assert len(physical) == len(links)
        assert {int(r["event_row"]): int(r["minute_row"]) for r in physical} == links

    bins = Counter(links.values())
    added, on = {}, set()
    with Path(__file__).with_name("reference.csv").open(encoding="utf-8") as f:
        for entry in csv.DictReader(f):
            for i in range(int(entry["first_row"]), int(entry["last_row"]) + 1):
                assert rows[i][0] == entry["deployment"] and i not in on
                on.add(i)
                n = int(entry["add_starts_per_row"])
                if n:
                    added[i] = n
    totals = Counter()
    for v in by_tag.values():
        v.sort()
    with (args.output / "minutes.csv").open(encoding="utf-8") as f:
        minutes = list(csv.DictReader(f))
        assert [int(r["minute_row"]) for r in minutes] == list(rows)
        for i, r in enumerate(minutes, 1):
            k, t, y = rows[i]
            assert k == r["ind"] and t == round(float(r["datetime"]) * 1000)
            assert (not r["BUZZ_pres"] and not y) or int(float(r["BUZZ_pres"])) == int(y)
            assert (r["drawn"] == "True") == (i in on)
            assert int(r["add"]) == added.get(i, 0)
            assert (r["supported"] == "True") == (k in covered)
            if k not in covered:
                assert int(r["count"]) == -1
                continue
            assert bins[i] == int(r["count"])
            for name, lo, hi in [("definite", 1000, 59000), ("possible", -1000, 61000),
                                 ("early", 1000, 61000), ("late", -1000, 59000),
                                 ("prior", 60000, 120000), ("next", -60000, 0)]:
                v = by_tag[k]
                assert int(r[name]) == bisect_left(v, t + hi) - bisect_left(v, t + lo)
            if not y:
                continue
            seen = bins[i] > 0
            totals["checked"] += 1
            totals["original_errors"] += (seen != bool(int(y)))
            totals["repaired_errors"] += (seen != (y == "1" or i in added))
            totals["nonrepeat_errors"] += (bool(nonrepeat[i]) != (y == "1" or i in added))
            if i in added:
                totals["nonrepeat_same_count"] += nonrepeat[i] == added[i]
                totals["additions"] += 1
                totals["supported"] += seen
                totals["same_count"] += bins[i] == added[i]
            if i not in on and k[5:] in ("241b", "243a", "244a", "245a", "255d", "259b"):
                totals["previously_unchecked"] += 1
                totals["unchecked_errors"] += (seen != bool(int(y)))
    print("Verified", len(links), "event links and", len(rows), "minute rows")
    print(dict(totals))


if __name__ == "__main__":
    main()
