"""Mix full rows on earlier, unaltered hunting sound. All times below are samples."""
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import read, sample, turn
from audio import get, span
from detector import FS, detect


def pcm(data):
    b = np.frombuffer(data, "u1").reshape(-1, 4, 3).astype("i4")
    v = b[..., 0] | (b[..., 1] << 8) | (b[..., 2] << 16)
    return ((v ^ 8388608) - 8388608).T.astype("f4", order="C") / np.float32(8388608)


def events(d, row, end):
    t, az, snr, low = d
    a = row["a"] * FS
    choices = []
    for g in range(-180, 180, 4):
        dist = abs(turn(g - row["caller"]))
        if dist > 4:
            continue
        ix = np.flatnonzero(abs(turn(az - g)) < 6)
        if not len(ix):
            continue
        keep = []
        groups = np.split(ix, 1 + np.flatnonzero(np.diff(t[ix]) > 11200))
        for j, q in enumerate(groups):
            if j and t[q[0]] - t[groups[j-1][-1]] <= 40000:
                continue
            if j+1 < len(groups) and t[groups[j+1][0]] - t[q[-1]] <= 40000:
                continue
            top = q[np.argmax(snr[q])]
            if t[q[-1]] - t[q[0]] < 9600 and low[top] > 0.55 and abs(turn(az[top]-g)) < 4:
                keep.append((t[q[0]], t[top]))
        series = []
        for start, peak in keep:
            if not series and abs(start - a) > 160:
                continue
            if start > end * FS + 160 or (series and start - series[-1][0] > 20*FS):
                break
            series.append((start, peak))
        if len(series) >= 3 and 56000 < series[1][0] - series[0][0] <= 20*FS:
            choices.append((-len(series), dist, g, np.array(series)))
    return min(choices, key=lambda c: c[:3])[2:] if choices else (None, None)


def sector(d, angle):
    return d[0][abs(turn(d[1] - angle)) < 6]


def window(t, a2):
    start = a2 + 43200
    return t[(t > start) & (t <= start + 20 * FS)]


def before(t, a1):
    return int(np.sum((t >= a1 - 40 * FS) & (t < a1 - 20 * FS)))


def near(t, other, width=16):
    return (abs(t[:, None] - other) <= width).any(axis=1)


def load(folder, row, end):
    x = pcm(get(folder, row))
    base, _ = span(row)
    d, _ = detect(x)
    d = d[0] + base * FS, *d[1:]
    g, series = events(d, row, end)
    t = sector(d, row["sector"])
    earlier = []
    for shift in (0, 80):
        i = int(row["a"] // 5) * 5 - shift
        bins = np.histogram(t[t < (i-20) * FS], np.arange(i-40, i-19, 5) * FS)[0]
        earlier.append(int(np.minimum(bins, 35).sum()))
    origin = (base + 43) * FS
    ticks = t[(t >= origin) & (t < origin + 47*FS)] - origin
    info = dict(**row, checked=earlier[0], checked_early=earlier[1], grid=g,
                series="", pre="", post="", field=" ".join(map(str, ticks)))
    if series is not None:
        info.update(series=" ".join(f"{s}/{p}" for s, p in series),
                    pre=before(t, series[0, 0]), post=len(window(t, series[1, 0])))
    return info


def mix(x, y, centres, source, ms):
    h = ms * 8
    ramp = (1 - np.cos(np.linspace(0, np.pi, 80))) / 2
    taper = np.ones(2*h, "f4")
    taper[:80], taper[-80:] = ramp, ramp[::-1]
    out = x.copy()
    for c, s in zip(centres, source):
        out[:, c-h:c+h] += y[:, s-h:s+h] * taper
    return out


def evaluate(dry, auto, fixed, centres, h):
    gone = ~near(dry, auto)
    hold = ~near(dry, fixed)
    far = ~near(dry, centres, 4000)
    rescued = dry[gone & far & ~hold]
    affected = set((centres - h) // FS) | set((centres + h - 1) // FS)
    return dict(clean=len(dry), lost=gone.sum(), new=(~near(auto, dry)).sum(),
                fixed_lost=hold.sum(), fixed_new=(~near(fixed, dry)).sum(),
                far=far.sum(), far_lost=(gone & far).sum(), far_fixed=(hold & far).sum(),
                rescued=len(rescued), outside=sum(v // FS not in affected for v in rescued),
                samples=" ".join(map(str, rescued)))


def run_host(args):
    folder, hosts, hi = args
    host = hosts[hi]
    angle = host["sector"]
    # Both the full slice and replay segment start on an integer second.
    x = pcm(get(folder, host))
    big, _ = detect(x)
    earlier = sector(big, angle) - 43 * FS
    raw = x[:, 43*FS:90*FS].copy()
    clean, nf = detect(raw)
    base = sector(clean, angle)
    rows = []
    for j, donor in enumerate(hosts):
        if j == hi or not donor["series"] or abs(turn(donor["caller"] - angle)) <= 21:
            continue
        series = np.array([list(map(int, q.split("/"))) for q in donor["series"].split()])
        a1, a2 = series[:2, 0]
        peaks = series[series[:, 0] <= a2 + 371200, 1]
        begin = span(donor)[0] + 120
        buf = get(folder, donor)
        y = pcm(buf[120*FS*12:])
        for phase in range(8):
            offset = 2 * FS + phase * 2000 - a1
            centres = peaks + offset
            b = window(base, a2 + offset)
            assert np.array_equal(b, window(earlier, a2 + offset))
            for ms in (90, 400):
                for kind, delay in (("slow", 0), ("prior", 2 * FS)):
                    z = mix(raw, y, centres, peaks - begin * FS - delay, ms)
                    normal, _ = detect(z)
                    frozen, _ = detect(z, nf)
                    values = evaluate(b, window(sector(normal, angle), a2 + offset),
                                      window(sector(frozen, angle), a2 + offset), centres, ms*8)
                    hits = near(centres, sector(normal, donor["grid"])).sum()
                    rows.append(dict(host=host["week"], donor=donor["week"], phase=phase,
                                     ms=ms, kind=kind, cuts=len(peaks), hits=hits,
                                     pre=before(earlier, a1 + offset), **values))
    print("week", host["week"], len(rows), "comparisons", flush=True)
    return rows


def write(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(folder, out, workers):
    from concurrent.futures import ProcessPoolExecutor
    out.mkdir(exist_ok=True, parents=True)
    end = {r["recording"]: float(r["end"]) for r in read("2022-bouts")}
    hosts = [load(folder, row, end[row["recording"]]) for row in sample()]
    write(out / "dates.csv", hosts)
    with ProcessPoolExecutor(workers) as pool:
        batches = pool.map(run_host, [(folder, hosts, i) for i in range(len(hosts))])
        write(out / "trials.csv", [r for batch in batches for r in batch])


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
