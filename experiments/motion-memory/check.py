"""T-2877. Recount derived decisions, with one recording date omitted at a time."""

import csv
from pathlib import Path
from statistics import mean

root = Path(__file__).parent
with (root / "curves.csv").open() as stream:
    curves = list(csv.DictReader(stream))
with (root / "margins.csv").open() as stream:
    rows = list(csv.DictReader(stream))

dates = sorted({r["date"] for r in curves})
for start in (None, "30", "60", "90"):
    pool = [r for r in curves if start is None or r["start"] == start]
    print(
        "Cosines",
        start or "pooled",
        len(pool),
        *[
            round(mean(float(r[k]) for r in pool), 5)
            for k in ("mean", "persistence", "acoustic", "movement")
        ],
    )
daily = [
    mean(
        float(r["movement"]) - float(r["acoustic"]) for r in curves if r["date"] == day
    )
    for day in dates
]
print("Dates with higher cosine", sum(v > 0 for v in daily), "of", len(dates))

for flag in (None, "updated", "fitted", "observed"):
    group = [r for r in rows if flag is None or int(r[flag])]
    misses = [
        sum(float(r[k]) < 0 for r in group)
        for k in ("short", "static", "acoustic", "movement")
    ]
    print(flag or "all", len(group), misses)
    if flag == "observed":
        assert misses == [2, 3, 2, 2]

changes = []
for r in rows:
    a, b = float(r["acoustic"]), float(r["movement"])
    assert a and b
    if a * b < 0:
        changes.append(r["date"])
    if int(r["observed"]):
        print(r["date"], "late", r["updated"], "acoustic", a, "motion", b)
days = sorted({r["date"] for r in rows})
counts = [sum(d != day for d in changes) for day in days]
updated = [r for r in rows if int(r["updated"])]
print(
    "Changed",
    len(changes),
    "of",
    len(updated),
    "updated axes in",
    len(rows),
    "comparisons across",
    len(days),
    "dates",
)
print("Changes dropping one date", min(counts), max(counts))
assert len(rows) == 1209 and len(curves) == 1249 and not changes

with (root / "files.csv").open() as stream:
    manifest = {r["file"]: r for r in csv.DictReader(stream)}
assert len(manifest) == 119
assert all(len(bytes.fromhex(r["sha256"])) == 32 for r in manifest.values())
assert all(r["file_a"] in manifest and r["file_b"] in manifest for r in curves)
assert len({r["pair"] for r in rows}) == 724
assert len(updated) == 144 and len({r["pair"] for r in updated}) == 141
assert sum(int(r["observed"]) for r in updated) == 4
assert sum(r["date"] == "2023-12-07" for r in rows) == 566
assert sum(int(r["unresolved"]) for r in rows) == 174
assert len({(r["pair"], r["axis"]) for r in rows}) == len(rows)
for r in rows:
    assert r["file"] in manifest and r["file"].startswith(r["date"])
    assert r["pair"] == ":".join([r["file"], r["i"], r["j"]])
    if not int(r["updated"]):
        assert len({r[k] for k in ("short", "static", "acoustic", "movement")}) == 1
with (root / "windows.csv").open() as stream:
    windows = list(csv.DictReader(stream))
with (root / "crossings.csv").open() as stream:
    clicks = list(csv.DictReader(stream))
fitted = {(r["pair"], r["axis"]): r for r in rows if int(r["fitted"])}
assert len(fitted) == 12 and len(windows) == 36
assert len(clicks) == 1030
for c in clicks:
    e = fitted[c["pair"], c["axis"]]
    assert c["file"] in manifest and c["array"] == e["array"]
    if c["phase"] == "track":
        assert c["train"] == e[["i", "j"][int(c["branch"])]]
        assert c["file"] == e["file"]
    else:
        dt = (
            int(c["epoch"]) - int(e["epoch"]) + float(c["offset_s"]) - float(e["mid_s"])
        )
        assert 0 <= dt - int(c["phase"]) < 30
for key, e in fitted.items():
    samples = [r for r in clicks if (r["pair"], r["axis"]) == key]
    assert {r["branch"] for r in samples if r["phase"] == "track"} == {"0", "1"}
    bins = [r for r in windows if (r["pair"], r["axis"]) == key]
    assert sorted(int(b["start_s"]) for b in bins) == [30, 60, 90]
    assert max(int(b["applied"]) for b in bins) == int(e["updated"])
    for b in bins:
        late = [r for r in samples if r["phase"] == b["start_s"]]
        assert len({r["branch"] for r in late}) == int(b["accepted"])
        assert len(late) >= 4 * int(b["accepted"])
print("724 pairs, 141 updated pairs, 12 fitted comparisons, 36 late windows checked")
