"""T-215. Signed changes across clicks. See spectral-change-plan.md.

Adapted from the author's #182 sample and classifier and #202 timing links.
Run each mode with the original inputs outside this checkout.
"""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median

import numpy as np

DEV = {date.fromisoformat(d) for d in (
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
    "2015-03-19", "2015-03-26", "2015-03-31")}
CALLS = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {CALLS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
        "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}
MS = 1_000_000  # nanoseconds


def rows(root, name):
    f = root / name
    if sha256(f.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Check version of {name}")
    with f.open(newline="") as stream:
        yield from csv.DictReader(stream)


def shapes(root):
    clicks = defaultdict(dict)
    indices = defaultdict(list)
    for r in rows(root, "clickspec.csv"):
        key, i = r.pop("codanum"), int(r.pop("clicknum"))
        indices[key].append(i)
        if i > 3:
            continue
        if i in clicks[key]:
            raise ValueError(f"Duplicate click {key} {i}")
        v = np.array([float(x) for hz, x in r.items() if 1000 <= float(hz) < 10000])
        if np.all(np.isfinite(v) & (v > 0)):
            clicks[key][i] = np.log(v) - np.log(v).mean()
    shapes_by_id = {k: np.stack([x[1], x[2], x[3]])
                    for k, x in clicks.items() if set(x) == {1, 2, 3}}
    return shapes_by_id, indices


@dataclass
class Call:
    day: date
    tag: str
    row: int
    key: str
    name: str
    pulse: int
    timing: np.ndarray
    shape: np.ndarray


def sample(root, later):
    meta = {r["codanum"]: r for r in rows(root, "codamd.csv") if r["focal"] == "True"}
    spectra, indices = shapes(root)
    counts, groups = defaultdict(Counter), defaultdict(list)
    for line, r in enumerate(rows(root, CALLS), 2):
        day = date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
        if not later and day not in DEV:
            continue
        n = counts[day]
        size = int(float(r["nClicks"]))
        n["series"] += 1
        n["clicks"] += size
        if r["Focal"] != "1.0":
            n["other"] += 1
            continue
        if not 4 <= size <= 41:
            n["incomplete"] += 1
            continue
        gaps = tuple(round(float(r[f"ICI{i}"] or 0) * 1e9) for i in range(1, size))
        if min(gaps) <= 0:
            n["incomplete"] += 1
            continue
        groups[day, size].append((line, r, gaps))

    calls = []
    for (day, size), group in groups.items():
        n = counts[day]
        for line, r, gaps in group:
            key, tag = r["codaNUM2018"], r["Tag"]
            m = meta.get(key)
            ipi = [float(r[f"IPI{i}"] or 0) for i in (1, 2, 3)]
            if any(s["Tag"] != tag and all(abs(x-y) <= 2*MS for x, y in zip(gaps, h))
                   for _, s, h in group):
                n["disputed"] += 1
            elif (not m or not m["whale"] or m["whale"] != r["Name"]
                  or r["IDN"] in ("", "0", "9999")):
                n["no_credit"] += 1
            elif abs(round(float(m["Duration"]) * 1e9) - sum(gaps)) > MS:
                n["duration"] += 1
            elif not all(0 < x < 65535 for x in ipi):
                n["pulse"] += 1
            elif key not in spectra:
                n["spectrum"] += 1
            elif sorted(indices[key]) != list(range(1, size+1)):
                n["mismatch"] += 1
                print("mismatch", day, line, key, size, sorted(indices[key]))
            else:
                n["kept"] += 1
                n["kept_clicks"] += size
                timing = np.log([gaps[0]/1e9, gaps[1]/1e9, sum(gaps)/1e9, size])
                calls.append(Call(day, tag, line, key, m["whale"],
                                  round(median(ipi)*MS), timing, spectra[key]))
    assert len({c.key for c in calls}) == len(calls)
    for d, n in sorted(counts.items()):
        if (d in DEV) != later:
            print("flow", d, dict(n))
    print("total", dict(sum((n for d, n in counts.items() if (d in DEV) != later), Counter())))
    return sorted(calls, key=lambda c: c.row)


def features(clicks):
    """Last two axes are click and frequency. Preserve both signed changes."""
    delta = np.diff(clicks, axis=-2)
    return {"S": clicks.mean(axis=-2),
            "D": np.concatenate((delta[..., 0, :], delta[..., 1, :]), axis=-1),
            "reverse": -np.concatenate((delta[..., 1, :], delta[..., 0, :]), axis=-1)}


def distances(x, train, test, groups, reverse=None):
    """Compute standardized distances to equal-day centers. Only queries can reverse."""
    sd = x[train].std(axis=0)
    scale = np.where(sd > 0, sd, 1)
    center = x[train].mean(axis=0)
    z = (x-center)/scale
    centers = np.stack([np.mean([z[ix].mean(axis=0) for ix in days.values()], axis=0)
                        for days in groups.values()])
    if reverse is not None:
        z[test] = (reverse[test]-center)/scale
    return ((z[train + test, None, :] - centers)**2).mean(axis=2)


METHODS = ("PTD", "PTS", "PT", "D", "S", "reverse", "forceD", "forceS", "unknown")


def evaluate(calls, test, held):
    sizes = Counter((c.name, c.day) for c in calls if c.day in DEV - held)
    train = [i for i, c in enumerate(calls) if sizes[c.name, c.day] >= 5]
    groups = defaultdict(lambda: defaultdict(list))
    for i in train:
        c = calls[i]
        groups[c.name][c.day].append(i)
    names = np.array(list(groups), dtype=str)
    truth = np.array([calls[i].name for i in train])
    guesses = {m: np.full(len(test), "-") for m in METHODS}
    print("enrolled", sorted(held) or "replay", dict(Counter(calls[i].name for i in train)))
    if len(names) >= 2:
        x = features(np.stack([c.shape for c in calls]))
        x["P"] = np.array([[c.pulse] for c in calls], float)
        x["T"] = np.stack([c.timing for c in calls])
        d = {k: distances(x[k], train, test, groups) for k in "PTSD"}
        d["R"] = distances(x["D"], train, test, groups, x["reverse"])
        for method in ("PTD", "PTS", "PT", "D", "S", "PTR"):
            values = sum(d[k] for k in method)/len(method)
            impostor = np.where(truth[:, None] == names, np.inf, values[:len(train)])
            cutoff = np.quantile(impostor.min(axis=1), .05, method="lower")
            # R differs from D only in the held-out rows.
            if method == "PTD":
                original = cutoff
            if method == "PTR":
                assert cutoff == original
            query = values[len(train):]
            order = np.argsort(query, axis=1)
            best, other = np.take_along_axis(query, order[:, :2], axis=1).T
            unique = ~np.isclose(best, other, rtol=0, atol=1e-12)
            nearest = np.where(unique, names[order[:, 0]], "-")
            guess = np.where(best <= cutoff + 1e-12, nearest, "-")
            guesses["reverse" if method == "PTR" else method] = guess
            if method in ("PTD", "PTS"):
                guesses["force"+method[-1]] = nearest
    return [(calls[i], calls[i].name in groups, {m: guesses[m][j] for m in METHODS})
            for j, i in enumerate(test)]


def rate(trials, model, known):
    by_day = defaultdict(list)
    for c, k, guesses in trials:
        if k == known:
            g = guesses[model]
            by_day[c.day].append(bool(g == c.name if known else g != "-"))
    values = [mean(v) for v in by_day.values()]
    return mean(values) if values else float("nan")


def score(trials, model):
    return (rate(trials, model, True) + 1 - rate(trials, model, False))/2


def report(label, trials):
    known = sum(k for _, k, _ in trials)
    for model in METHODS:
        hits = sum(int(k and g[model] == c.name) for c, k, g in trials)
        wrong = sum(int(k and g[model] not in ("-", c.name)) for c, k, g in trials)
        false = sum(int(not k and g[model] != "-") for _, k, g in trials)
        print(label, model, f"{hits}/{known}", "wrong", wrong,
              f"{false}/{len(trials)-known}", "abstain", len(trials)-hits-wrong-false,
              f"{rate(trials, model, True):.4f} {rate(trials, model, False):.4f}",
              f"{score(trials, model):.4f}")


def identify(root, later, details):
    calls = sample(root, later)
    tests = {c.day for c in calls} - DEV if later else DEV
    trials = []
    for dates in ([tests] if later else [{d} for d in sorted(tests)]):
        test = [i for i, c in enumerate(calls) if c.day in dates]
        trials.extend(evaluate(calls, test, dates & DEV))
    trials.sort(key=lambda t: (t[0].day, t[0].row))
    print("date model hits/known wrongKnown false/absent abstain recall falseRate score")
    report("all", trials)
    for day in sorted(tests):
        subset = [t for t in trials if t[0].day == day]
        print(day, dict(Counter(c.name for c, _, _ in subset)))
        report(day, subset)
    print("omit PTD-recall falseRate score gainOverPTS")
    for attr in ("day", "name"):
        for value in sorted({getattr(c, attr) for c, _, _ in trials}):
            rest = [t for t in trials if getattr(t[0], attr) != value]
            full = score(rest, "PTD")
            print("omit", value, f"{rate(rest, 'PTD', True):.4f} {rate(rest, 'PTD', False):.4f}",
                  f"{full:.4f} {full-score(rest, 'PTS'):+.4f}")
    if details:
        print("detail day tag row codanum name enrolled", *METHODS)
        for c, k, g in trials:
            print("detail", c.day, c.tag, c.row, c.key, c.name, int(k), *(g[m] for m in METHODS))


@dataclass
class Mark:
    file: str
    row: int
    role: int
    marks: np.ndarray

    @property
    def key(self):
        return self.file, self.row


def may_inputs(root):
    import soundfile as sf
    import xlrd

    calls, audio = defaultdict(list), {}
    manifest = Path(__file__).with_name("spectral-change.sha256")
    versions = (line.split() for line in manifest.read_text().splitlines())
    for digest, filename in versions:
        path = root/filename
        with path.open("rb") as stream:
            if sha256(stream.read()).hexdigest() != digest:
                raise ValueError(filename)
        name = path.stem
        if path.suffix == ".flac":
            data, rate = sf.read(path)
            if rate != 60000 or data.ndim != 1:
                raise ValueError(filename)
            audio[name] = data
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = np.array([round(v*60000) for v in r[4:] if v != ""])
            if len(t) == r[0] and np.all(np.diff(t) > 0) and r[1] in (0, 1):
                calls[name].append(Mark(name, i+1, int(r[1]), t))
        print("input", name, "rows", sheet.nrows-1, "valid", len(calls[name]),
              "4+", sum(len(c.marks) >= 4 for c in calls[name]),
              "clicks", sum(len(c.marks) for c in calls[name]))
    return calls, audio


def links(calls, details):
    source = [c for k, seq in calls.items() if k.startswith("sw140a") for c in seq]
    other = [c for k, seq in calls.items() if k.startswith("sw140b") for c in seq]
    hits, degree = defaultdict(list), Counter()
    for a, b in product(source, other):
        if len(a.marks) >= 4 and len(a.marks) == len(b.marks):
            err = max(abs(np.diff(b.marks-a.marks)))
            if err <= 120:
                hits[a.file, b.file].append((a, b, err))
                degree.update([a.key, b.key])
    for key, pairs in hits.items():
        one = [(a, b, err) for a, b, err in pairs if degree[a.key] == degree[b.key] == 1]
        offsets = [int(b.marks[0]-a.marks[0]) for a, b, _ in one]
        print("timing", key, "candidates", len(pairs), "unique", len(one))
        if len(one) < 4:
            continue
        residuals = [x-median(offsets[:i]+offsets[i+1:]) for i, x in enumerate(offsets)]
        kept = [pair for pair, r in zip(one, residuals) if abs(r) <= 900]
        if details:
            for (a, b, error), residual in zip(one, residuals):
                print("link", a.file, b.file, a.row, b.row, a.role, b.role,
                      len(a.marks), int(error), float(residual))
        print("clock (-1,0,+1 s)", [sum(abs(r+s*60000) <= 900 for r in residuals)
                                     for s in (-1, 0, 1)], "roles",
              dict(Counter((a.role, b.role) for a, b, _ in kept)))
        yield key, kept


def pairings(group, blind):
    choices = []
    for i, j in combinations(range(len(group)), 2):
        a, b, _ = group[i]
        c, d, _ = group[j]
        if not blind and (a.role == b.role or c.role == d.role or a.role == c.role):
            continue
        choices.append((abs(a.marks[0]-c.marks[0]), a.row, c.row, i, j))
    used = set()
    for _, _, _, i, j in sorted(choices):
        if not used.intersection((i, j)):
            used.update((i, j))
            yield group[i], group[j]


def tag_spectra(mark, calls, audio):
    """Three clicks at 60 kHz. Keep both window lengths and any clipping flag."""
    x = audio[mark.file]
    shapes, clipped = [], False
    for t in mark.marks[:3]:
        if any(q.row != mark.row and min(abs(q.marks-t)) <= 300 for q in calls[mark.file]):
            return
        y = x[t-120:t+121]
        strength = abs(y-y.mean())
        noise = x[t-1200:t-300].std()
        if not 0 < 3*noise <= strength.max():
            return
        peak = t-120+int(strength.argmax())
        windows = []
        for half in (105, 60):
            z = x[peak-half:peak+half]
            clipped |= bool(max(abs(z)) >= .999)
            power = abs(np.fft.rfft((z-z.mean())*np.hanning(len(z)), 240))**2
            log = np.log(np.maximum(power[4:40], 1e-20))
            windows.append(log-log.mean())
        shapes.append(windows)
    return np.stack(shapes), clipped


def tag_test(root, details):
    calls, audio = may_inputs(root)
    windows = list(links(calls, details))
    for blind in (False, True):
        panel = "blind" if blind else "roles"
        results = defaultdict(list)
        count = Counter()
        for (f, g), group in windows:
            for (a, b, _), (c, d, _) in pairings(group, blind):
                count["pairs"] += 1
                views = [tag_spectra(q, calls, audio) for q in (a, b, c, d)]
                if any(v is None for v in views):
                    count["unsupported"] += 1
                    continue
                clip = any(v[1] for v in views)
                count["clipped"] += int(clip)
                data = np.stack([v[0] for v in views])  # four views, three clicks, two widths
                for variant, j in (("primary", 0), ("short", 1), ("clean", 0)):
                    if variant == "clean" and clip:
                        continue
                    x = features(data[:, :, j, :])
                    for model in ("S", "D", "reverse"):
                        a1, _, a2, _ = x["D" if model == "reverse" else model]
                        _, b1, _, b2 = x[model]
                        same = (rms(a1, b1)+rms(a2, b2))/2
                        swapped = (rms(a1, b2)+rms(a2, b1))/2
                        cross = (rms(a1, a2)+rms(b1, b2))/2
                        results[variant, model].append((f, same/swapped, same/cross))
                        if details:
                            print("pair", panel, f, g, a.row, b.row, c.row, d.row, int(clip),
                                  variant, model, *(f"{v:.6f}" for v in
                                  (same, swapped, cross, same/swapped, same/cross)))
        print(panel, dict(count))
        for (variant, model), values in results.items():
            for k, ratio in ((1, "R/X"), (2, "R/C")):
                data = [v[k] for v in values]
                drop = [median(data[:i]+data[i+1:]) for i in range(len(data)) if len(data) > 1]
                keep = [median(v[k] for v in values if v[0] == w) for w in sorted({v[0] for v in values})]
                print(panel, variant, model, ratio, f"{sum(x < 1 for x in data)}/{len(data)}",
                      f"{median(data):.6f}", "drop", bounds(drop), "windows", bounds(keep))


def rms(x, y):
    return np.sqrt(np.mean((x-y)**2))


def bounds(values):
    return f"{min(values):.6f}–{max(values):.6f}" if values else "-"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--tags", action="store_true")
    mode.add_argument("--later", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.tags:
        tag_test(args.directory, args.details)
    else:
        identify(args.directory, args.later, args.details)
