"""T02 #1325. Post hoc checks on timing, independent of the motion score."""

from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import before_final as study  # noqa: E402


def coverage(root):
    """Apply the 2.5 s requirement to WhAM and the anonymous Remote annotations."""
    clips = []
    for manifest in ("lead-runs/clips", "lead-runs/more"):
        for line in (study.HERE / (manifest + ".sha256")).read_text().splitlines():
            h, key = line.split()
            if key.startswith("S07/"):
                clips.append(sf.info(study.source.checked(root / key, h)).duration)
    print("S07", len(clips), max(clips), "at least 2.5 s", sum(x >= 2.5 for x in clips))
    lengths = {}
    sheets = {}
    for line in (study.HERE / "paired-opening.sha256").read_text().splitlines():
        h, key = line.split()
        if key.startswith("Remote/"):
            path = study.source.checked(root / key, h)
            if path.suffix == ".xls":
                ws = xlrd.open_workbook(path).sheet_by_index(0)
                sheets[path.stem] = [
                    [v for v in ws.row_values(k) if v != ""] for k in range(ws.nrows)
                ]
            elif path.suffix == ".WAV":
                lengths[path.stem] = sf.info(path).duration
    assert sheets.keys() == lengths.keys()
    eligible = overlaps = 0
    for name, rows in sheets.items():
        for clicks in rows:
            t = clicks[0]
            assert min(np.diff(clicks)) > 0 and t >= 0 and clicks[-1] < lengths[name]
            if (
                t >= 0.5
                and t + 2 <= lengths[name]
                and 0.65 <= clicks[-1] - t <= 1.5
                and clicks[1] <= t + 0.5
            ):
                eligible += 1
                overlaps += any(t + 0.5 < other[0] < clicks[-1] for other in rows)
    print(
        "S62R sheets, rows, duration/decision, another start",
        len(sheets),
        sum(map(len, sheets.values())),
        eligible,
        overlaps,
    )


def support(samples, mark, delta):
    # 60 kHz PCM. First differences ending in each half-open 8 ms window.
    i = round(mark * 60000 / study.T) + delta * 60
    if i < 3601 or i + 3600 > len(samples):
        return False

    def height(offset):
        j = i + offset * 60
        return np.abs(np.diff(samples[j - 241 : j + 240])).max()

    noise = np.median([height(k * s) for k in range(16, 57, 8) for s in (-1, 1)])
    return (
        np.max(np.abs(samples[i - 241 : i + 240])) < 32767
        and height(0) > 0
        and height(0) >= 3 * noise
    )


def audible(samples, rows, a, b, delta):
    for row, marks in [(a, (a.t, *a.clicks[-2:])), (b, b.clicks[:2])]:
        for x in marks:
            if any(abs(x - y) <= 80000 for r in rows if r is not row for y in r.clicks):
                return False
            if not support(samples, x, delta):
                return False
    return True


def match(series, q, tag):
    if len(q.clicks) < 3:
        return None
    options = [
        r
        for rec, rows in series.items()
        if rec.startswith(tag)
        for r in rows
        if len(q.gaps) == len(r.gaps)
        and all(abs(x - y) <= study.EPS for x, y in zip(q.gaps, r.gaps))
    ]
    if len(options) == 1 and options[0].role == 1 - q.role and not options[0].conflict:
        return options[0]


def margin(a, b):
    return a.clicks[-2] - b.clicks[1]


def other_onsets(root, series, log):
    """Diagnose the +24 ms control on the rest of the May marks. No realignment."""
    windows = [(r["rec"], r["t"]) for r in log if r["run"] == "S04" and r["kind"] == "early"]
    totals = Counter()
    for rec, rows in sorted(series.items()):
        samples, hz = sf.read(root / "S04" / (rec + ".flac"), dtype="int16", always_2d=True)
        assert hz == 60000
        samples = samples[:, 0].astype(np.int32)
        # One onset per row, clear of the early windows and other nearby annotations.
        times = [
            r.t
            for r in rows
            if not any(n == rec and t - study.H <= r.t <= t + 2 * study.T for n, t in windows)
            and not any(abs(x - r.t) <= 840000 for q in rows if q is not r for x in q.clicks)
        ]
        hits = [sum(bool(support(samples, t, d)) for t in times) for d in (-24, 0, 24)]
        totals.update({"onsets": len(times), "minus": hits[0], "marked": hits[1], "plus": hits[2]})
        print("onsets", rec, len(times), *hits)
    print("onset totals", len(series), dict(totals))


def audit(root, log):
    tables, _ = study.source.sources(root)
    for name in ("S19A", "S04", "May-trim"):
        series = study.calls(tables["S19A" if name == "S19A" else "S04"])
        if name == "S04":
            other_onsets(root, series, log)
        stats = {}
        found = set()
        current = None
        for line in log:
            if line["run"] != name or line["kind"] != "early":
                continue
            rec = line["rec"]
            rows = series[rec]
            (a,) = [r for r in rows if r.i == line["i"]]
            b = next(r for r in rows if r.role == 1 and r.t > a.t + study.H)
            assert b.t - a.clicks[-1] == line["margin"]
            found.add((rec, b.t))
            c = stats.setdefault(rec[:5], Counter())
            c["early"] += 1
            c["strict"] += int(margin(a, b) > 0)
            if name == "S19A":
                tags = sorted({n[:6] for n in series if n[:5] == rec[:5] and n[:6] != rec[:6]})
                for tag in tags:
                    x, y = match(series, a, tag), match(series, b, tag)
                    if x and y and x.rec == y.rec and x.t < y.t < x.clicks[-1]:
                        both = min(margin(a, b), margin(x, y)) > 0
                        c["both"] += 1
                        c["strict both"] += int(both)
                        print("paired", rec, a.i, b.i, x.rec, x.i, y.i, "strict", both)
                if rec[:5] not in study.EARLY:
                    print("later", rec, a.i, b.i, -line["margin"] / 10000, margin(a, b) / 10000)
            else:
                if rec != current:
                    samples, hz = sf.read(
                        root / "S04" / (rec + ".flac"), dtype="int16", always_2d=True
                    )
                    samples = samples[:, 0].astype(np.int32)
                    assert hz == 60000
                    current = rec
                for d in (0, -24, 24):
                    ok = audible(samples, rows, a, b, d)
                    c["five" + str(d)] += int(ok)
                    c["robust" + str(d)] += int(ok and margin(a, b) > 80000)
                    if ok and not d and margin(a, b) > 80000:
                        print(
                            "peaks",
                            name,
                            rec,
                            a.i,
                            b.i,
                            -line["margin"] / 10000,
                            margin(a, b) / 10000,
                        )
        for day in sorted(stats):
            print(name, day, dict(stats[day]))
        print(name, "unique", len(found), "totals", dict(sum(stats.values(), Counter())))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    coverage(root)
    with open(sys.argv[2]) as file:
        audit(root, list(map(json.loads, file)))
