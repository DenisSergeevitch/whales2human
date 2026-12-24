"""T02, #1209. Within-path timing and a separate within-coda annotation check."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import file_digest
from itertools import pairwise, product
import json
from math import log
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from openpyxl import load_workbook
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, correlate, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paired_snr as snr  # noqa: E402

LIMIT = log(1.25)
OMIT = {"sw140b_Coda_" + k for k in ("19", "21", "26")}


def check(root, manifests, select):
    files = {}
    for manifest in manifests:
        for line in (HERE / manifest).read_text().splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            digest, key = line.split()
            if select(key):
                path = root / Path(key).name
                assert files.setdefault(path, digest) == digest
    for path, digest in files.items():
        with path.open("rb") as src:
            if file_digest(src, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected version of {path.name}")
    return sorted(files)


@dataclass(frozen=True)
class Mark:
    section: str
    line: int
    role: str
    start: float
    end: float
    gaps: tuple

    @property
    def key(self):
        return f"{self.section}.{self.line}"

    @property
    def valid(self):
        return (
            min(self.gaps, default=0) > 0
            and abs(sum(self.gaps) - (self.end - self.start)) <= 0.0005
        )


def sheets(files, may):
    marks, paths = defaultdict(list), {}
    for p in files:
        if p.suffix != ".xls":
            paths[p.stem] = p
            continue
        sheet = xlrd.open_workbook(p).sheet_by_index(0)
        for i in range(int(may), sheet.nrows):
            row = sheet.row_values(i)
            role = "?" if not may or row[1] == "" else str(int(row[1]))
            t = row[4 : 4 + int(row[0])] if may else [x for x in row if x != ""]
            marks[p.stem].append(
                Mark(p.stem, i + 1, role, t[0], t[-1], tuple(b - a for a, b in pairwise(t)))
            )
    assert marks.keys() == paths.keys()
    for k, path in paths.items():
        info = sf.info(path)
        assert info.samplerate == (60000 if may else 96000)
        assert all(m.valid and 0 <= m.start < m.end < info.duration for m in marks[k])
    return marks, paths


def annotation_rows(path):
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as src:
            yield from enumerate(csv.DictReader(src), 2)
        return
    with path.open("rb") as src:
        assert file_digest(src, "sha256").hexdigest() == (
            "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
        )
    book = load_workbook(path, read_only=True, data_only=True)
    records = iter(book["AllCodas"].values)
    header = next(records)
    for i, record in enumerate(records, 2):
        row = dict(zip(header, record))
        if row["REC"]:
            yield i, row
    book.close()


def read_tables(dialogues, retagged, workbook):
    result = {}
    # Use the S01 crosswalk of #1028 only for the collapsed sw061b00 section.
    for source, path in [("S01", dialogues), ("S19A", retagged), ("S81A", workbook)]:
        rows = []
        for i, r in annotation_rows(path):
            start, rec = float(r["TsTo"]), r["REC"]
            if rec == "sw061b00":
                (part,) = {
                    z.section[6:9]
                    for z in result["S01"]
                    if z.section.startswith("sw061b") and abs(z.start - start) <= 0.0001
                }
                rec += "-" + part
            role = str(int(int(r["Whale"]) == 1))
            if source != "S01":
                assert rec.startswith(r["Tag"])
                if r["Focal"] in ("", None):
                    role = "?"
                else:
                    assert int(role) == float(r["Focal"])
            gaps = tuple(float(r.get(f"ICI{k}") or 0) for k in range(1, int(r["nClicks"])))
            rows.append(Mark(rec, i, role, start, start + float(r["Duration"]), gaps))
        result[source] = rows
    return result


def disputed(rows):
    by = defaultdict(list)
    for m in rows:
        if m.role == "1" and m.valid:
            by[m.section[:5], len(m.gaps)].append(m)
    return {
        m
        for g in by.values()
        for m in g
        if any(
            m.section[:6] != n.section[:6]
            and max(abs(a - b) for a, b in zip(m.gaps, n.gaps)) <= 0.002 + 1e-12
            for n in g
        )
    }


@dataclass(frozen=True)
class Transition:
    first: Mark
    last: Mark
    cue: str

    @property
    def pause(self):
        return self.last.start - self.first.end

    @property
    def before(self):
        return median(self.first.gaps)

    @property
    def delta(self):
        return log(median(self.last.gaps) / self.before)


def transitions(rows, mask):
    sections = defaultdict(list)
    for m in rows:
        sections[m.section].append(m)
    counts, eligible = Counter(), []
    for group in sections.values():
        group.sort(key=lambda m: (m.start, m.line))
        for a, b in pairwise(m for m in group if m.role == "1"):
            mid = [m for m in group if m not in (a, b) and m.end >= a.start and m.start <= b.end]
            if a in mask or b in mask:
                counts["disputed"] += 1
            elif not a.valid or not b.valid or len(a.gaps) < 3 or len(a.gaps) != len(b.gaps):
                counts["own_shape"] += 1
            elif not 0 <= b.start - a.end <= 10:
                counts["pause"] += 1
            elif any(
                not m.valid or m.role != "0" or m.start <= a.end or m.end >= b.start for m in mid
            ):
                counts["overlap_or_unclear"] += 1
            elif len(mid) > 1:
                counts["multiple"] += 1
            else:
                counts["one" if mid else "none"] += 1
                eligible.append(Transition(a, b, mid[0].key if mid else ""))
    return counts, eligible


def metrics(pairs):
    """Absolute log changes, their difference, then signed difference."""
    case = mean(abs(a) for a, b in pairs)
    control = mean(abs(b) for a, b in pairs)
    return case, control, case - control, mean(a - b for a, b in pairs)


def rounded(values):
    return [round(float(x), 6) for x in values]


def phrases(name, rows, audit, masked=True):
    mask = disputed(rows) if masked else set()
    counts, pool = transitions([m for m in rows if m.section not in OMIT], mask)
    controls = defaultdict(list)
    for t in pool:
        if not t.cue:
            controls[t.first.section, len(t.first.gaps)].append(t)
    used, days = set(), defaultdict(list)
    balance = []
    for t in pool:
        if not t.cue:
            continue
        options = [
            (abs(t.pause - c.pause), abs(log(t.before / c.before)), c.first.start, i, c)
            for i, c in enumerate(controls[t.first.section, len(t.first.gaps)])
            if not {t.first, t.last} & {c.first, c.last}
        ]
        matches = [z for z in options if z[0] <= 2 and z[1] <= LIMIT]
        c = min(matches)[-1] if matches else None
        if c:
            days[t.first.section[:5]].append((t.delta, c.delta))
            used.add(c)
            balance.append([t.pause, c.pause, t.before, c.before])
        if audit:

            def detail(x):
                return [x.first.key, x.last.key, x.pause, x.before, median(x.last.gaps)]

            print(
                json.dumps(
                    dict(
                        source=name,
                        masked=masked,
                        cue=t.cue,
                        case=detail(t),
                        control=detail(c) if c else None,
                    )
                ),
                file=audit,
            )
    print(
        name,
        "masked" if masked else "all credits",
        len(rows),
        "invalid",
        sum(not r.valid for r in rows),
        "masked_rows",
        len(mask),
        dict(counts),
        "unique_controls",
        len(used),
    )
    stats = []
    for d, pairs in sorted(days.items()):
        stats.append(metrics(pairs))
        print(d, len(pairs), rounded(stats[-1]))
    if stats:
        print(
            "case/control pauses then prior gaps, seconds per match",
            rounded(np.mean(balance, axis=0)),
        )
        print(
            "matched",
            sum(map(len, days.values())),
            len(days),
            "days",
            np.round(np.mean(stats, axis=0), 6).tolist(),
        )
    if len(days) > 1:
        v = [x[2] for x in stats]
        drop = [(sum(v) - x) / (len(v) - 1) for x in v]
        flips = sum(
            sum(x * s for x, s in zip(v, signs)) >= sum(v) - 1e-12
            for signs in product([-1, 1], repeat=len(v))
        )
        print(
            "delete",
            round(min(drop), 6),
            round(max(drop), 6),
            "one-sided flips",
            flips,
            2 ** len(v),
        )


def sources(root):
    (d,) = check(root / "S01", ["inputs.sha256"], lambda k: k == "S01/sperm-whale-dialogues.csv")
    (r,) = check(root / "S19A", ["audience-identity.sha256"], lambda k: k.startswith("S19A/"))
    may = check(
        root / "S04",
        ["inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"],
        lambda k: Path(k).name.startswith(("sw140", "sw143")) and k.endswith((".flac", ".xls")),
    )
    remote = check(root / "Remote", ["paired-opening.sha256"], lambda k: k.startswith("Remote/"))
    clips = check(
        root / "S07",
        ["lead-runs/clips.sha256", "lead-runs/more.sha256"],
        lambda k: k.startswith("S07/"),
    )
    assert (len(may), len(remote), len(clips)) == (60, 66, 1501)
    durations = [sf.info(p).duration for p in clips]
    print(
        "S07",
        len(clips),
        "longest",
        round(max(durations), 6),
        "at least 6 s",
        sum(t >= 6 for t in durations),
    )
    tables = read_tables(d, r, root / "S81A" / "Shane_Annotations.xlsx")
    audio = {"S04": sheets(may, True), "S62R": sheets(remote, False)}
    tables["S04"] = [m for group in audio["S04"][0].values() for m in group]
    for name, (marks, paths) in audio.items():
        print(
            name,
            len(paths),
            "files",
            round(sum(sf.info(p).duration for p in paths.values()), 3),
            "seconds",
            sum(map(len, marks.values())),
            "marks",
        )
    return tables, audio


def clip(path, marks, cue, offset, paired):
    """Detect peaks inside the window. Keep extra samples for waveform matching."""
    info = sf.info(path)
    f = info.samplerate
    a, b = (round((t + offset) * f) for t in (cue.start, cue.end))
    lo, hi = a - (2 if paired else 3) * f, b + 3 * f
    if lo < 0 or hi >= info.frames:
        return "edge"
    if any((offset or m != cue) and m.end * f >= lo and m.start * f <= hi for m in marks):
        return "other_mark"
    pad = round(0.04 * f)
    raw, _ = sf.read(
        path, start=max(0, lo - pad), stop=min(info.frames, hi + pad + 1), always_2d=True
    )
    x = np.pad(raw[:, 0], (max(0, pad - lo), max(0, hi + pad + 1 - info.frames)))
    a, b = a - lo + pad, b - lo + pad
    x = sosfiltfilt(butter(3, [2500, 20000], fs=f, btype="bandpass", output="sos"), x)
    e = uniform_filter1d(x * x, round(0.0002 * f))
    floor = np.median(e[a - round(1.02 * f) : a - round(0.02 * f)])
    peaks = find_peaks(e[pad:-pad], height=64 * floor, distance=round(0.012 * f))[0] + pad
    pre = peaks[peaks < a - round((0.01 if paired else 0.3) * f)]
    post = peaks[peaks >= b + round(0.3 * f)]
    return x, f, b, pre, post


def scores(template, segments):
    """Normalized correlation with every equal-length slice of each row."""
    size = len(template)
    dot = correlate(segments, template[None, :], mode="valid", method="fft")
    power = np.pad(np.cumsum(segments**2, axis=1), ((0, 0), (1, 0)))
    return dot / np.sqrt(
        np.maximum((power[:, size:] - power[:, :-size]) * np.sum(template**2), 1e-30)
    )


def pace(times, f):
    return float(np.median(np.diff(times)) / f) if len(times) >= 4 else None


def single(data, threshold):
    x, f, _, pre, post = data
    if not 4 <= len(pre) <= 80:
        return {"status": "peak_count"}
    h = round(0.003 * f)
    pre_windows = x[pre[:, None] + np.arange(-2 * h, 2 * h)]

    def keep(i, windows):
        return np.max(abs(scores(x[i - h : i + h], windows)), axis=1) >= threshold

    matches = [keep(i, pre_windows) for i in pre]
    k = int(np.argmax([m.sum() for m in matches]))
    left = pre[matches[k]]
    before = pace(left, f)
    if before is None or not 0.30 <= before <= 0.60:
        return {"status": "no_prior"}
    right = post[keep(pre[k], x[post[:, None] + np.arange(-2 * h, 2 * h)])] if len(post) else post
    return dict(
        status="both" if len(right) >= 4 else "lost",
        before=before,
        after=pace(right, f),
        peaks=[len(left), len(right)],
    )


def paired(first, second, threshold, shift):
    xa, f, a, *aa = first
    xb, g, b, *bb = second
    assert f == g == 60000
    phases = []
    for u, v in zip(aa, bb):
        u, v = u - a, v - b
        path = []
        if len(u) and len(v):
            d = abs(u[:, None] + shift * f - v)
            for i, j in enumerate(d.argmin(axis=1)):
                if d[i, j] > 600 or d[:, j].argmin() != i:
                    continue
                ta, tb = u[i] + a, u[i] + b + shift * f
                r = scores(xa[ta - 300 : ta + 300], xb[None, tb - 900 : tb + 900])[0]
                k = int(np.argmax(abs(r)))
                path.append((int(u[i]), int(v[j]), k - 600, float(abs(r[k]))))
        phases.append(path)
    ref = [lag for _, _, lag, r in phases[0] if r >= 0.50]
    if not ref:
        return {"status": "no_lag"}
    target = median(ref)
    left, right = [
        [p for p in phase if p[3] >= threshold and abs(p[2] - target) <= 90] for phase in phases
    ]
    return dict(
        status="no_prior" if len(left) < 4 else "lost" if len(right) < 4 else "both",
        before=pace([p[0] for p in left], f),
        after=pace([p[0] for p in right], f),
        b_gaps=[pace([p[1] for p in phase], f) for phase in (left, right)],
        peaks=[len(left), len(right)],
        lag_ms=target / 60,
        tracks=[left, right],
    )


def record(audio, cues, audit, threshold, shift=0):
    marks, paths = audio

    def measure(offset):
        parts = [clip(paths[m.section], marks[m.section], m, offset, len(cues) == 2) for m in cues]
        for data in parts:
            if isinstance(data, str):
                return {"status": data}
        return paired(*parts, threshold, shift) if len(parts) == 2 else single(parts[0], threshold)

    result = measure(0) if len(cues[0].gaps) >= 3 else {"status": "short"}
    if result.get("before"):
        for t in (-8, 8, -16, 16):
            c = measure(t)
            if c.get("before") and abs(log(c["before"] / result["before"])) <= LIMIT:
                result.update(offset=t, control=c)
                break
    if audit:
        print(
            json.dumps(
                dict(
                    keys=[q.key for q in cues],
                    role="".join(q.role for q in cues),
                    threshold=threshold,
                    shift=shift,
                    **result,
                )
            ),
            file=audit,
        )
    return result


def summarize(label, results):
    both = [r for r in results if r.get("after")]
    matched = [r for r in both if r.get("control", {}).get("after")]

    def delta(r):
        return log(r["after"] / r["before"])

    print(
        label,
        len(results),
        dict(Counter(r["status"] for r in results)),
        "controls",
        sum("control" in r for r in both),
        "scored",
        len(matched),
        rounded(metrics([(delta(r), delta(r["control"])) for r in matched])) if matched else "-",
    )
    for r in matched:
        if "tracks" in r:
            print(
                "  paired ms",
                [[round(t[k] * 1000, 3) for k in ("before", "after")] for t in (r, r["control"])],
            )


def waveforms(root, audio, audit):
    rows, _, sizes = snr.read(root / "S04")
    links, edges, unique = snr.align(rows)
    print(
        "S04 cross-tag",
        len(rows),
        edges,
        unique,
        len(links),
        dict(Counter(a.focal + b.focal for a, b in links)),
    )
    marks = audio["S04"][0]

    def get(row):
        return marks["sw140" + row.rec[0] + "_Coda_" + row.rec[1:]][row.row - 2]

    targets = [
        (get(a), get(b)) for a, b in links if snr.assess(rows, sizes, links, a, b)["external"]
    ]
    for threshold, shift in [(0.4, 0), (0.5, 0), (0.4, -1), (0.4, 1)]:
        summarize(
            f"paired {threshold} {shift}",
            [record(audio["S04"], q, audit, threshold, shift) for q in targets],
        )
    # Post hoc coverage check. One or both sheets credit the local focal role.
    # Do not pool these with the two putative outside codas.
    for roles in ("01", "10", "11"):
        others = [(get(a), get(b)) for a, b in links if a.focal + b.focal == roles]
        summarize(f"other roles {roles}", [record(audio["S04"], q, audit, 0.4) for q in others])
    for name, (groups, _) in audio.items():
        for level in (0.45, 0.55):
            by = defaultdict(list)
            for section, group in groups.items():
                day = "overlap" if section in OMIT else section[:5] if name == "S04" else "remote"
                for m in group:
                    by[day, m.role].append(record(audio[name], [m], audit, level))
            for (day, role), rs in sorted(by.items()):
                summarize(f"{day} {role} {level}", rs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", type=argparse.FileType("x"), help="Private JSONL, new file only")
    args = parser.parse_args()
    tables, audio = sources(args.root)
    print("Scores: absolute logs for cue and control, excess, signed difference")
    for name, rows in tables.items():
        for masked in (True, False):
            phrases(name, rows, args.audit, masked)
    # Post hoc, remove the two assignment caveats in #33.
    uncertain = {"sw140b_Coda_27", "sw143a_Coda_8"}
    phrases("S04-trim", [m for m in tables["S04"] if m.section not in uncertain], args.audit)
    waveforms(args.root, audio, args.audit)


if __name__ == "__main__":
    main()
