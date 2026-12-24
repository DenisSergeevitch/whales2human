"""Independent recount of the reply-peak holdout (S04 sheets + sw103a). Own parser, brute-force loops.

Usage: python3 -I experiments/reply_peak_check.py "$D" [LO HI] [--first-run] [--skip SHEET ...]
Default window 2.5 3.5 s. Every input is hashed before use, including skipped sheets. Prints observed/expected
for the whole windows and for the parts that lie in only one of them, plus D = O/E(end-only) - O/E(start-only).
--first-run repeats the first scoring, which cut the start window at e + LO instead of e.
"""
import csv
import hashlib
import sys
from pathlib import Path

S19A = "dswp-2014-2016-retagged-maor-2025.csv"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST_SHA = "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"  # SHA-256 of the sorted "digest  name" lines of the 27 S04 sheets


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(root):
    """Hash all 27 sheets and the S19A table against the pinned values. Returns the sheet paths."""
    want = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if name.startswith("S04/") and name.endswith(".xls"):
            want[name] = sha
    lines = "".join(f"{want[n]}  {n}\n" for n in sorted(want))
    if hashlib.sha256(lines.encode()).hexdigest() != MANIFEST_SHA:
        raise SystemExit("inputs.sha256 lists different S04 sheets or digests than this recount expects")
    for name, sha in [*sorted(want.items()), (S19A, S19A_SHA)]:
        if digest(root / name) != sha:
            raise SystemExit(f"SHA-256 mismatch for {name}")
    print(f"inputs: {len(want)} S04 sheets match inputs.sha256 (list digest {MANIFEST_SHA[:16]}), "
          f"{S19A} {S19A_SHA[:16]}")
    return [root / n for n in sorted(want)]


def read(root, skip):
    import xlrd
    recs = {}
    for path in verified(root):
        if path.stem in skip:
            continue
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            t = [x for x in v[4:] if x != ""]
            if v[1] in (0, 1) and len(t) >= 2:
                rows.append((int(v[1]), t[0], t[-1]))
        if {r[0] for r in rows} == {0, 1} and all(sh.row_values(j)[1] in (0, 1) for j in range(1, sh.nrows)):
            recs[path.stem] = rows
    with open(root / S19A, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] == "sw103a":
                n = int(r["nClicks"])
                d = sum(float(r["ICI%d" % k]) for k in range(1, n))
                if d > 0:
                    recs.setdefault(r["REC"], []).append((int(r["Whale"]), float(r["TsTo"]), float(r["TsTo"]) + d))
    return recs


def usable(recs):
    good = {}
    for k, rows in recs.items():
        t0 = min(r[1] for r in rows) - 1
        t1 = max(r[2] for r in rows) + 1
        if len({r[0] for r in rows}) > 1 and t1 - t0 >= 30:
            good[k] = (rows, t0, t1 - t0)
    return good


def median_duration(good):
    durs = sorted(r[2] - r[1] for rows, _, _ in good.values() for r in rows)
    n = len(durs)
    return durs[n // 2] if n % 2 else 0.5 * (durs[n // 2 - 1] + durs[n // 2])


def tally(rows, t0, span, m, lo, hi, first_run=False):
    """[obs, exp] for the end window, start window, end-only part and start-only part."""
    obs, exp = [0] * 4, [0.0] * 4

    def where(t, s, e):
        in_end = e + lo < t <= e + hi
        in_start = s + m + lo < t <= s + m + hi and t > (e + lo if first_run else e)
        return in_end, in_start, in_end and not in_start, in_start and not in_end

    shifts = [5 + k * (span - 10) / 200 for k in range(200)]
    for b in {r[0] for r in rows}:
        bs = [r[1] for r in rows if r[0] == b]
        moved = [t0 + (t - t0 + d) % span for t in bs for d in shifts]
        for a, s, e in rows:
            if a == b:
                continue
            for t in bs:
                for i, x in enumerate(where(t, s, e)):
                    obs[i] += x
            near = [u for u in moved if s + lo < u <= max(s + m, e) + hi]
            for u in near:
                for i, x in enumerate(where(u, s, e)):
                    exp[i] += x / 200
    return obs, exp


def main():
    root, args = Path(sys.argv[1]), sys.argv[2:]
    skip = args[args.index("--skip") + 1:] if "--skip" in args else []
    head = args[:args.index("--skip")] if "--skip" in args else args
    first_run = "--first-run" in head
    pos = [x for x in head if x != "--first-run"]
    lo, hi = (float(pos[0]), float(pos[1])) if len(pos) > 1 else (2.5, 3.5)
    good = usable(read(root, skip))
    m = median_duration(good)
    total, by_day = ([0] * 4, [0.0] * 4), {}
    for name, (rows, t0, span) in good.items():
        got = tally(rows, t0, span, m, lo, hi, first_run)
        day = by_day.setdefault({"sw140": "20180520", "sw143": "20180523"}.get(name[:5], "20160412"),
                                ([0] * 4, [0.0] * 4))
        for acc in (total, day):
            for i in range(4):
                acc[0][i] += got[0][i]
                acc[1][i] += got[1][i]
    o, x = total
    print(f"check: {len(good)} recordings, m = {m:.4f}, window {lo}-{hi} s" + (", first-run cut" if first_run else ""))
    print(f"end {o[0]}/{x[0]:.2f} = {o[0] / x[0]:.3f}, start {o[1]}/{x[1]:.2f} = {o[1] / x[1]:.3f}")
    print(f"end-only {o[2]}/{x[2]:.2f}, start-only {o[3]}/{x[3]:.2f}, D {o[2] / x[2] - o[3] / x[3]:+.3f}")
    for d, (o, x) in sorted(by_day.items()):
        print(f"date {d}: end {o[0]}/{x[0]:.2f} = {o[0] / x[0]:.3f}")


if __name__ == "__main__":
    main()
