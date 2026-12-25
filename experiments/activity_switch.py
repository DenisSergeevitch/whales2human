"""T02 #1225. Predict a switch on a second tag, keeping A's count and state fixed."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import file_digest
import importlib
from itertools import permutations
import json
from math import floor, log
from pathlib import Path
import sys
import warnings

import numpy as np
from openpyxl import load_workbook
import soundfile
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
prior = importlib.import_module("buzz-direction.score")
if not __debug__:
    raise RuntimeError("Run without -O")
EXTRA = ["248a 248b", "250a 250b", "255b 255d", "255c 255d", "254a 255b", "254a 255c", "254a 255d"]
DRAWS = 999


@dataclass
class Trial:
    group: str
    pair: str
    row_a: int
    row_b: int
    a: str
    b: str
    own: tuple
    both: tuple
    y: int

    @property
    def k(self):
        return self.a[1:4].count(self.b[-1])

    @property
    def fresh(self):
        return int(self.a[-2] != self.a[-1])


def select(out, counts, group, pair, ia, ib, a, b, outcome, motion=(), shared=()):
    if b[-1] != b[-2]:
        counts["changing B"] += 1
        return
    if a[-1] == b[-1]:
        counts["same state"] += 1
        return
    k = sum(int(v == b[-1]) for v in a[1:4])
    if k not in (1, 2):
        counts["no order contrast"] += 1
        return
    own = (*b[:4], *motion)
    both = (*own, a[0], k, b[-1] * k, *shared)
    target = outcome()
    if not np.isfinite(target):
        counts["unscored"] += 1
        return

    def flags(v):
        return "".join(str(int(x)) for x in v)

    out.append(
        Trial(group, pair, int(ia), int(ib), flags(a), flags(b), own, both, int(target != b[-1]))
    )
    counts["scored"] += 1


def norway(tags, groups, shift):
    """shift is added to A timestamps in tenths of a second."""
    result = defaultdict(list)
    for group, names in groups.items():
        counts = Counter()
        for u, v in permutations(names, 2):
            a, b = tags[u], tags[v]
            for i, t in enumerate(b.t):
                hb = prior.history(b, i)
                if hb is None or hb[0][0] < 20:
                    counts["B history/depth"] += 1
                    continue
                j = a.before(t, 300 + shift)
                ha = prior.history(a, j + 1)
                if ha is None:
                    counts["A history"] += 1
                    continue
                lag = t - a.t[j] - prior.MIN - shift
                assert 300 <= lag < 900
                shared = (*ha[0], abs(ha[0][0] - hb[0][0]), lag / 10)
                select(
                    result[group],
                    counts,
                    group,
                    u + ">" + v,
                    a.row[j],
                    b.row[i],
                    ha[1],
                    hb[1],
                    lambda: b.mark[i] if b.base[i] else np.nan,
                    hb[0],
                    shared,
                )
        print("screen", group, shift, sum(counts.values()), dict(counts))
    return dict(result)


def score(train, test, rng):
    state = np.array([int(t.b[-1]) for t in test])
    y = np.array([t.y for t in test])
    k = np.array([t.k for t in test])
    x = np.array([t.fresh for t in test])
    old = np.array([int(t.a[1] != t.a[-1]) for t in test])
    own, context = (prior.forecast(train, test, f, "y") for f in ("own", "both"))

    def update(flag):
        return context + log(1.5) * (flag - k / 3)

    def errors(z):
        return (y - prior.logistic(z)) ** 2

    loss = np.stack([errors(z) for z in (own, context, update(x), update(old))])
    # Each series is already in forecast order within its ordered pair.
    cells = defaultdict(list)
    for i, t in enumerate(test):
        cells[t.pair, state[i], k[i]].append(i)
    rotated = np.empty((DRAWS, len(test)))
    movable = 0
    for idx in cells.values():
        n = len(idx)
        movable += n * int(len(set(x[idx])) == 2)
        offsets = rng.integers(n, size=(DRAWS, 1))
        rotated[:, idx] = x[idx][(np.arange(n) - offsets) % n]
    null = (loss[1] - errors(update(rotated))).mean(axis=1)
    return loss, null, movable


def evaluate(label, groups, audit, training=None):
    rng = np.random.default_rng(1209)
    losses, controls, all_rows = [], [], []
    for name, test in sorted(groups.items()):
        train = (
            training
            if training is not None
            else [t for g in groups if g != name for t in groups[g]]
        )
        if not test or len({t.y for t in train}) < 2:
            print(label, name, "unscorable", len(test), len(train))
            continue
        loss, null, movable = score(train, test, rng)
        losses.append(loss.mean(axis=1))
        controls.append(null)
        all_rows.extend(test)
        print(label, name, len(test), sum(t.y for t in test), movable, rounded(losses[-1]))
        if audit:
            for t, errors in zip(test, loss.T):
                print(
                    json.dumps(dict(**vars(t), run=label, loss=errors.tolist()), default=int),
                    file=audit,
                )
    if not losses:
        return
    rates = []
    for b in "01":
        for fresh in (1, 0):
            cell = [t.y for t in all_rows if t.b[-1] == b and t.fresh == fresh]
            rates.append(f"{sum(cell)}/{len(cell)}")
    n = len(losses)
    gains = np.array([z[1] - z[2] for z in losses])
    drop = (gains.sum() - gains) / (n - 1) if n > 1 else [np.nan]
    duplicate = len(all_rows) - len({(t.group, t.pair.split(">")[-1], t.row_b) for t in all_rows})
    print(
        label,
        "pooled switches up fresh/established, down fresh/established",
        *rates,
        "reused B",
        duplicate,
    )
    print(
        label,
        "equal",
        n,
        len(all_rows),
        rounded(np.mean(losses, axis=0)),
        "gain",
        round(float(gains.mean()), 8),
        "wins",
        sum(gains > 0),
        "delete",
        rounded([min(drop), max(drop)]),
        "shifts",
        sum(np.mean(controls, axis=0) >= gains.mean() - 1e-12),
    )


def rounded(values):
    return [round(float(x), 8) for x in values]


def checked(path, digest):
    with path.open("rb") as src:
        assert file_digest(src, "sha256").hexdigest() == digest, path.name
    return path


def sources(root):
    # Read only used entries in existing manifests. No upper-level manifest hash.
    pins = {}
    for file in ("inputs", "may-audio", "sensor-shape", "audience-identity"):
        for line in (HERE / (file + ".sha256")).read_text().splitlines():
            h, key = line.split()
            name = Path(key).name
            if name.startswith(("sw140", "sw143")) and name.endswith((".flac", ".xls")):
                key = "S04/" + name
            elif not (key.startswith("S19A/") or key == "S01/sperm-whale-dialogues.csv"):
                continue
            assert pins.setdefault(key, h) == h
    assert len(pins) == 62
    calls = {name: defaultdict(list) for name in ("S01", "S19A", "S81A", "S04")}
    lengths = {}

    def table(name, rows):
        for r in rows:
            rec = r["REC"]
            if not rec:
                continue
            start = float(r["TsTo"])
            if rec == "sw061b00":
                (part,) = {
                    s[6:9]
                    for s, g in calls["S01"].items()
                    if s.startswith("sw061b") and any(abs(m[0] - start) <= 0.0001 for m in g)
                }
                rec += "-" + part
            role = int(int(r["Whale"]) == 1)
            if name != "S01":
                assert r["Tag"] == rec[:6]
                if r["Focal"] in ("", None):
                    role = -1
                else:
                    assert float(r["Focal"]) == role
            gaps = tuple(float(r.get(f"ICI{i}") or 0) for i in range(1, int(r["nClicks"])))
            if min(gaps, default=0) <= 0 or abs(sum(gaps) - float(r["Duration"])) > 0.0005:
                role = -1
            calls[name][rec].append((start, role, gaps))

    for key, h in sorted(pins.items()):
        p = checked(root / key, h)
        if p.suffix == ".csv":
            with p.open(encoding="utf-8-sig", newline="") as src:
                table(key.split("/")[0], csv.DictReader(src))
        elif p.suffix == ".flac":
            lengths[p.stem] = soundfile.info(p).duration
        else:
            sheet = xlrd.open_workbook(p).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                t = row[4 : 4 + int(row[0])]
                role = int(row[1]) if row[1] != "" else -1
                calls["S04"][p.stem].append((t[0], role, tuple(np.diff(t))))
    book = load_workbook(
        checked(
            root / "S81A" / "Shane_Annotations.xlsx",
            "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d",
        ),
        read_only=True,
        data_only=True,
    )
    values = iter(book["AllCodas"].values)
    header = next(values)
    table("S81A", (dict(zip(header, r)) for r in values))
    book.close()
    assert set(lengths) == set(calls["S04"])
    return calls, lengths


def codas(records, lengths, offset, trim=False):
    by = defaultdict(list)
    for rec, rows in records.items():
        for t, role, gaps in rows:
            if role == 1:
                by[rec[:5], len(gaps)].append((rec, t, gaps))
    disputed = {
        (rec, t)
        for g in by.values()
        for rec, t, x in g
        if any(
            rec[:6] != other[:6] and max(abs(i - j) for i, j in zip(x, y)) <= 0.002 + 1e-12
            for other, _, y in g
        )
    }
    out = defaultdict(list)
    count = Counter()
    for rec, rows in sorted(records.items()):
        if rec in ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26") or (
            trim and rec in ("sw140b_Coda_27", "sw143a_Coda_8")
        ):
            count["omitted marks"] += len(rows)
            continue
        lo = (0 if rec in lengths else min(t for t, _, _ in rows)) + offset
        end = lengths.get(rec, max(t for t, _, _ in rows))
        n = max(0, floor((end - lo) / 3))
        flags = np.zeros((2, n), dtype=int)
        mask = np.zeros(n, dtype=bool)
        for t, role, _ in rows:
            j = floor((t - lo) / 3)
            if 0 <= j < n:
                if role == -1 or (rec, t) in disputed:
                    mask[j] = True
                else:
                    flags[role, j] = 1
        for i in range(6, n):
            count["grid"] += 1
            if mask[i - 6 : i + 1].any():
                count["unclear"] += 1
                continue
            select(
                out[rec[:5]],
                count,
                rec[:5],
                rec,
                i - 2,
                i,
                flags[0, i - 6 : i - 1],
                flags[1, i - 5 : i],
                lambda: flags[1, i],
            )
    print(
        "labels",
        len(records),
        sum(map(len, records.values())),
        "disputed",
        len(disputed),
        dict(count),
    )
    return dict(out)


def clip_screen(root):
    durations = []
    for manifest in ("lead-runs/clips.sha256", "lead-runs/more.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            h, key = line.split()
            if key.startswith("S07/"):
                durations.append(soundfile.info(checked(root / key, h)).duration)
    marks = files = 0
    for line in (HERE / "paired-opening.sha256").read_text().splitlines():
        h, key = line.split()
        if key.startswith("Remote/") and key.endswith(".xls"):
            sheet = xlrd.open_workbook(checked(root / key, h)).sheet_by_index(0)
            for i in range(sheet.nrows):
                times = [t for t in sheet.row_values(i) if t != ""]
                assert min(np.diff(times)) > 0
                marks += 1
            files += 1
    print(
        "S07 clips, longest, >=21 s",
        len(durations),
        round(max(durations), 6),
        sum(s >= 21 for s in durations),
    )
    print("S62R sheets and timestamp-only rows", files, marks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", type=argparse.FileType("x"))
    parser.add_argument(
        "--tags-only", action="store_true", help="Only the two Norwegian minute tables"
    )
    parser.add_argument(
        "--clips", action="store_true", help="Verify duration and role exclusions separately"
    )
    args = parser.parse_args()
    print("Errors in order: B alone, context, fresh, older")
    tags = prior.read(args.root, False)
    for delta in (0, -150, 150):
        early = norway(tags, prior.EARLY, delta)
        late = norway(tags, prior.LATE, delta)
        train = [t for rows in early.values() for t in rows]
        if not delta:
            evaluate("early", early, args.audit)
            original_train = train
        evaluate(f"late{delta}", late, args.audit, train)
    # #401 nonprimary overlaps. Two double deployments have a masked-out tag.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        data = prior.rdata.read_rda(args.root / prior.FILES[1][0])
    table = data["mtab"]
    table["ok"] = data["fitBool_baseline"]
    for names in EXTRA[:2]:
        counts = [int(table.loc[table.ind == "sw19_" + n, "ok"].sum()) for n in names.split()]
        assert min(counts) == 0 and max(counts) > 0
        print("same wearer baseline", names, counts)
    other = norway(tags, {s: s.split() for s in EXTRA[2:]}, 0)
    # Post hoc, never treat these overlapping pairs as independent test groups.
    for name, test in other.items():
        if test:
            loss, _, _ = score(original_train, test, np.random.default_rng(1209))
            print("extra", name, len(test), sum(t.y for t in test), rounded(loss.mean(axis=1)))
    if args.tags_only:
        return
    if args.clips:
        clip_screen(args.root)
    calls, lengths = sources(args.root)
    for name, records in calls.items():
        for phase in (0, 1.5):
            evaluate(f"{name}/{phase}", codas(records, lengths, phase), args.audit)
    evaluate("May-trim", codas(calls["S04"], lengths, 0, True), args.audit)


if __name__ == "__main__":
    main()
