"""Recount stereo lag errors without audio, or export the derived tables from D."""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
RUNS = ("pascal", "cces", "repeat")
TRIALS = ("stereo-new.csv", "stereo-reused.csv")
DATES = "stereo-dates.csv"
US = 1e6 / 96000


def roster(run):
    pins = "shared-repeat.sha256" if run == "repeat" else "shared-drift.sha256"
    files = {}
    for i, line in enumerate((HERE / pins).read_text().splitlines(), 1):
        survey, _, name, *_ = line.split()
        if survey == ("cces" if run == "repeat" else run):
            key = Path(name).stem
            d = datetime.strptime(key.split(".")[-1], "%y%m%d%H%M%S") if "." in key else (
                datetime.strptime(key[-15:], "%Y%m%d_%H%M%S"))
            files[key] = (i, d.date().isoformat())
    return files


def export(folder, which):
    out = csv.writer(sys.stdout, lineterminator="\n")
    if which == "dates":
        out.writerow("panel shape utc files scored unknown gain_sum radius base change opposite hold b_median b_change simple".split())
    elif which in ("new", "reused"):
        out.writerow("panel row a4 b4 hit status shape a12 a23 a34 b12 b23 b34 simple actual".split())
    else:
        raise ValueError(which)
    for run in RUNS:
        if which == "new" and run != "cces" or which == "reused" and run != "repeat":
            continue
        files = roster(run)
        active = None
        for line in (folder / (run + ".log")).read_text().splitlines():
            p = line.split()
            if which == "dates" and p[0] == "date":
                values = [f"{float(v):.7f}" for v in p[6:]]
                out.writerow([run, int(p[1] == "True"), *p[2:6], *values, *([""] * (9-len(values)))])
            if which == "dates" or p[0] != "trial" or p[11] == "underway":
                continue
            import numpy as np
            if p[1] != active:
                active = p[1]
                with np.load(folder / (active + ".npz")) as cache:
                    pulses = cache["pulses"]
            a, b = [list(map(int, p[i:i+4])) for i in (2, 6)]
            scale = median(np.diff(pulses[b, 0])) * US
            rates = [scale * (pulses[j, 1]-pulses[i, 1]) / (pulses[j, 0]-pulses[i, 0])
                     for h in (a, b) for i, j in zip(h, h[1:])]
            simple = US * (pulses[a[-1], 1]-pulses[a[-2], 1]) / 4
            actual = "" if p[17] == "None" else f"{float(p[17]):.7f}"
            out.writerow([run, files[active][0], a[-1], b[-1], *p[10:13],
                          *(f"{v:.7f}" for v in rates), f"{simple:.7f}", actual])


def recount():
    for line in (HERE / "stereo-review.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    days = {(run, i): day for run in RUNS for i, day in roster(run).values()}
    counts = Counter((run, d) for (run, _), d in days.items())
    seen, groups = set(), defaultdict(list)
    for table in TRIALS:
        with (HERE / table).open() as stream:
            rows = list(csv.reader(stream))[1:]
        for run, row, a, b, hit, state, flag, *v in rows:
            assert run == ("cces" if table == TRIALS[0] else "repeat")
            key = run, row, b
            assert key not in seen and (state == "scored") == bool(v[-1])
            seen.add(key)
            x, y, z, u, w, t, simple = map(float, v[:-1])
            base = median((x, y, u, w, t))
            step = (z - (x+y)/2)/4
            own = (t - (u+w)/2)/4
            pred = [base, base+step, base-step, 0, median((u,w,t)), base+own, simple]
            losses = [abs(float(v[-1])-p) for p in pred] if v[-1] else None
            for strict in range(1+int(flag)):
                groups[run, strict, days[run, int(row)]].append((losses, abs(step)))
    expected = {(run, s, d) for run, d in counts for s in (0, 1)}
    by_panel = defaultdict(list)
    with (HERE / DATES).open() as stream:
        for run, flag, d, files, n, unknown, gain, radius, *mae in list(csv.reader(stream))[1:]:
            key = run, int(flag), d
            expected.remove(key)
            trials = groups[key]
            errors = [e for e, _ in trials if e is not None]
            assert (counts[run, d], len(errors), len(trials)-len(errors)) == tuple(map(int, (files, n, unknown)))
            assert abs(sum(s for e, s in trials if e is None)-float(radius)) < .001
            assert abs(sum(e[0]-e[1] for e in errors)-float(gain)) < .001
            if errors:
                avg = list(map(mean, zip(*errors)))
                assert len(mae) == 7 and all(abs(x-float(y)) < 1e-6 for x, y in zip(avg, mae))
                by_panel[run, flag].append((len(errors), avg))
            else:
                assert not any(mae)
    assert not expected
    print("panel shape scores dates Base Change Opposite Hold Bmedian Bchange Simple (us)")
    for run in RUNS:
        for flag in ("0", "1"):
            rows = by_panel[run, flag]
            print(run, flag, sum(n for n, _ in rows), len(rows),
                  *(round(mean(c), 6) for c in zip(*(e for _, e in rows))))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        recount()
    else:
        export(Path(sys.argv[1]), sys.argv[2])
