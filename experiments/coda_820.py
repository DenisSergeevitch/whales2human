"""T-820 on the two reused S04 launch dates."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def files(root, directory):
    launch = {Path(s).stem for s in (directory/"launch-files.txt").read_text().splitlines()
              if s.startswith("S04/")}
    pins = {}
    for source in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory/source).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    assert len(launch) == 27
    for name in sorted(launch):
        for ext in (".xls", ".flac"):
            path = root/(name+ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong S04 version for "+path.name)
        x, rate = sf.read(root/(name+".flac"), dtype="int16")
        assert rate == 60000 and x.ndim == 1
        s = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        rows = {}
        for i in range(1, s.nrows):
            r = s.row_values(i)
            marks = [round(v*rate) for v in r[4:] if v != ""]
            if marks:
                assert len(marks) == r[0] and np.all(np.diff(marks) > 0)
                rows[i+1] = marks
        assert name.startswith(("sw140", "sw143"))
        yield 20 if name.startswith("sw140") else 23, name, x.astype(float), rows


def peak(x, mark):
    w = x[mark-120:mark+121]
    return int(mark-120+np.argmax(abs(w-w.mean())))


def fmt(v):
    return " ".join(f"{x:.7f}" for x in v)


def orient(v):
    return (np.sign(v)+1)/2


def side_tests(x, z):
    def ratio(v):
        power = abs(np.fft.rfft((v-v.mean())*np.hanning(len(v)), 600))**2
        return max(power[80:160].sum(), 1e-12)/max(power[20:80].sum(), 1e-12)

    early, late = x[z-360:z-30], x[z+31:z+361]
    return orient(late.var()-early.var()), orient(ratio(early)-ratio(late))


def features(x, t):
    z = peak(x, t)
    core = x[z-30:z+31]
    core = core-core.mean()
    norm = np.linalg.norm(core)
    if not norm:
        return
    core *= (-1 if core[30] < 0 else 1)/norm
    early, late = core[:30], core[31:]
    energy = orient(late@late - early@early)
    variance = orient(late.var()-early.var())
    clicks = side_tests(x, z)
    background = side_tests(x, peak(x, t-1080))
    clean = (max(abs(x[t-180:t+181])) < .999*32768 and
             abs(x[z]-x[t-120:t+121].mean()) >= 5*x[t-1200:t-300].std())
    return core, energy, variance, clicks, background, clean


def extract(root, directory):
    data, flow = {}, defaultdict(Counter)
    for day, name, x, rows in files(root, directory):
        complete = np.array(sum(rows.values(), []))
        records = {}
        ctr = flow[day]
        ctr["rows"] += len(rows)
        for r, times in rows.items():
            if len(times) < 4:
                continue
            ctr["long_rows"] += 1
            ctr["positions"] += len(times)
            for i, t in enumerate(times, 1):
                if not 1920 <= t < len(x)-1920 or (abs(complete-t) <= 1800).sum() != 1:
                    ctr["edge_or_nearby"] += 1
                    continue
                v = features(x, t)
                if v is not None:
                    records[r, i] = v
                    ctr["eligible"] += 1
                    ctr["strict"] += int(v[-1])
        data[day, name] = records
    print("flow", dict(flow))
    return data


def pooled(records):
    rows = defaultdict(list)
    for (r, i), v in records.items():
        rows[r].append(v)
    return np.mean([np.mean(a, axis=0) for a in rows.values()], axis=0)


def score(data, strict):
    stored = {}
    for key, records in data.items():
        live = {k:v for k, v in records.items() if not strict or v[-1]}
        if live:
            stored[key] = live
    donors = {name: pooled({k:v[0] for k, v in live.items()})
              for (day, name), live in stored.items() if day == 20}
    results, misses = defaultdict(dict), {}
    for (day, name), live in stored.items():
        proto = np.mean([x for k, x in donors.items() if k != name], axis=0)
        values = {}
        pairs = []
        for (r, i), (core, energy, var, click, bg, clean) in live.items():
            direction = orient(core@proto-core[::-1]@proto)
            values[r, i] = (click[0], bg[0], click[1], bg[1], direction, energy, var)
            for h, v in enumerate((click[0], click[1], direction), 1):
                if v == 0:
                    misses.setdefault((day, h), (name, r, i))
            if (r, i+1) in live:
                second = live[r, i+1][3][0]
                pairs.append((click[0], second))
                if abs(click[0]-second) == 1:
                    misses.setdefault((day, 4), (name, r, i+1))
        result = pooled(values)
        for h, v in enumerate((result[:2], result[2:4], result[4:]), 1):
            results[day, h][name] = (len(values), v)
        if len(pairs) >= 2:
            # +/-1 answers, zero for ties. Every other second answer occurs once.
            a, b = 2*np.array(pairs).T-1
            matched = .5+.5*(a*b).mean()
            constant = .5+.5*b.mean()
            cycle = .5+.5*np.mean(a*(b.sum()-b)/(len(b)-1))
            results[day, 4][name] = (len(pairs), np.array([matched, constant, cycle]))
    for (day, h), group in sorted(results.items()):
        count = sum(n for n, v in group.values())
        a = np.array([v for _, v in group.values()])
        m = a.mean(axis=0)
        drop = (a.sum(axis=0)-a)/(len(a)-1)
        controls = 2 if h == 4 else 1
        gains = drop[:, :1]-drop[:, 1:1+controls]
        passed = (len(a) >= 4 and count >= 40 and m[0] >= (.75, .60, .65, .70)[h-1]
                  and m[0]-max(m[1:1+controls]) >= (.10 if h == 1 else .05))
        print("strict", strict, day, h, count, len(a), fmt(m), "passed", bool(passed))
        print("omit file accuracy", fmt([drop[:, 0].min(), drop[:, 0].max()]),
              "gains", fmt(gains.min(axis=0)), "to", fmt(gains.max(axis=0)),
              "miss", misses.get((day, h)))


if __name__ == "__main__":
    data = extract(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
    for strict in (False, True):
        score(data, strict)
