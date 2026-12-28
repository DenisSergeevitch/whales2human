"""Run from repository root. CLI inputs are T-3198 rows and T-3425 clock output."""
import csv
import hashlib
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path


def verify(text, digest):
    if hashlib.sha256(text.strip().encode()).hexdigest() != digest:
        raise ValueError("unexpected input or ordering")


def stamp(s):
    return datetime.strptime(s, "%Y%m%dT%H%M%SZ")


def table(path):
    return csv.DictReader(Path(path).read_text(encoding="utf-8-sig").splitlines())


def main(reserve, clock):
    # No fields beyond the two recording identifiers enter this join.
    manifest = [(r["recorder"], r["recording"]) for r in table(reserve)]
    verify("recorder,recording\n" + "\n".join(",".join(x) for x in manifest),
           "22794d44e29e5982da123198563199ff3aa774485624bf9ca370e9b63800f0f1")
    tags = [s.split()[0] for s in Path(clock).read_text().splitlines()[:8]]
    verify("\n".join(tags), "9c5152b1ec2ca8eb63b8053d02d9af302584b62c41f4747ff1e64fe054b75ddb")
    panel = Path("experiments/two-track-minutes/audit/windows.csv")
    reg = Path("tools/encounters.csv")
    verify(panel.read_text(), "7f82bb2a76a9a65d4149f77336d9cbbc710579f9b71e5a42c1069cfdb81e9e6d")
    verify(reg.read_text(), "23da94bcf124fda5aedbe1bd404e20342b6bc0ca9ccfc379017b33cce890475f")
    days = [r["date"] for r in table(reg)]
    views = [(date.fromisoformat(r["date"]), *v.split(":"))
             for r in table(reg) for v in r["views"].split()]
    print("register views distinct-labels dates", len(views),
          len({t for d, s, t in views}), len(set(days)), dict(Counter(r["state"] for r in table(reg))))
    other = {(d, t) for d, s, t in views if s in {"S01", "S06"}}
    retag = {(d, t) for d, s, t in views if s == "S19A"}
    for delta in [0, 365]:
        test = {(d + timedelta(days=delta), t) for d, t in retag}
        print("S19A shift, matching tags, matching dates", delta, len(test & other),
              len({d for d, t in test} & {d for d, t in other}), "of", len(test), len({d for d, t in test}))
    groups = [("241a 241b", 2), ("244a 245a", 3), ("255b 255c", 2), ("259a 259b", 2)]
    print("Norway overlapping tags, groups, date ceiling", len(set(tags).intersection(
        " ".join(key for key, count in groups).split())), sum(set(key.split()) <= set(tags)
        for key, count in groups), sum(count for key, count in groups))
    windows = []
    for r in table(panel):
        a, b = stamp(r["A"]), stamp(r["B"])
        t = datetime.fromisoformat(r["start_utc"].replace("Z", "+00:00"))
        assert r["day"] == t.strftime("%Y%m%d")
        days = {a.date(), b.date(), t.date(), (t + timedelta(seconds=59)).date()}
        windows.append(((a, b), t, days))
    pairs = {w[0] for w in windows}
    print("BLE rows distinct-pair-starts pairs dates", len(windows),
          len({(p, t) for p, t, ds in windows}), len(pairs), len({t.date() for p, t, ds in windows}))
    print("A files, B files, A self-join hits", len({a for a, b in pairs}), len({b for a, b in pairs}),
          sum(p[0] in {a for a, b in pairs} for p, t, ds in windows))
    print("reservation manifest rows files dates", len(manifest), len(set(manifest)),
          len({stamp(s).date() for name, s in manifest}))
    for delta in [0, 365]:
        keys = {(name[-3:], stamp(s) + timedelta(days=delta)) for name, s in manifest if name.startswith("BLE")}
        dates = {t.date() for name, t in keys}
        near = {d + timedelta(days=j) for d in dates for j in (-1, 0, 1)}
        by_day = {}
        for (a, b), t, ds in windows:
            counts = by_day.setdefault(t.date(), [0, 0, 0, 0])
            for i, yes in enumerate([True, ("384", a) in keys or ("705", b) in keys,
                                     bool(ds & dates), bool(ds & near)]):
                counts[i] += int(yes)
        if not delta:
            print("UTC day rows file date +/-1 day")
            for d, row in sorted(by_day.items()):
                print(d, *row)
        files = {p for p in pairs if ("384", p[0]) in keys or ("705", p[1]) in keys}
        print("shift", delta, "rows all/file/date/buffer", *map(sum, zip(*by_day.values())))
        print("shift", delta, "pairs file/date/buffer", len(files),
              *(len({p for p, t, ds in windows if ds & mask}) for mask in (dates, near)))


if __name__ == "__main__":
    main(*sys.argv[1:])
