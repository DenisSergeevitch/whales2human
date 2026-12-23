"""T-1511. Order supplied catalogue names on overlapping crops."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys

import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
pulse = here / "id_pulse.py"
assert sha256(pulse.read_bytes()).hexdigest() == "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"
sys.argv = ["replay", sys.argv[1], str(here / "id_waveform.py")]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(pulse))
g = p["g"]
index = {v: k for k, v in enumerate(g["idx"])}
day, label = g["day"], g["labels"]
with g["table"].open(encoding="utf-8-sig") as src:
    table = dict(enumerate(csv.DictReader(src), 2))
kind = {i: table[g["links"][i][0]]["CodaType"] for i in index}
audio = {i: g["audio"][i] for i in index}
marks = {i: np.array(list(p["peaks"](i))) for i in index}
assert len(index) == 231


def intersections():
    # Use integer energy to shortlist possible matches as in #1395.
    w = 1102
    blocks, shifts = defaultdict(list), defaultdict(set)
    for i, x in audio.items():
        for k in range(0, len(x)-w+1, w):
            b = x[k:k+w]
            if np.ptp(b):
                blocks[b @ b].append((i, k))
    keys = np.array(sorted(blocks))
    for i, x in audio.items():
        cs = np.r_[0, np.cumsum(x*x)]
        energy = cs[w:]-cs[:-w]
        where = np.searchsorted(keys, energy)
        for k in np.flatnonzero(np.r_[keys, -1][where] == energy):
            for j, h in blocks[energy[k]]:
                if i < j and np.array_equal(x[k:k+w], audio[j][h:h+w]):
                    shifts[i, j].add(k-h)
    for (i, j), ds in sorted(shifts.items()):
        if len(ds) != 1:
            continue
        d, = ds
        l, r = max(0, d), min(len(audio[i]), len(audio[j])+d)
        if r-l >= 2205 and np.array_equal(audio[i][l:r], audio[j][l-d:r-d]):
            assert day[i] == day[j]
            yield i, j, d


def select(links, clean):
    count, used = Counter(), set()
    for i, j, d in links:
        count["all"] += 1
        if label[i] == label[j]:
            continue
        count["distinct"] += 1
        a, b = marks[i], marks[j]
        if max(a[0], b[0]+d) >= min(a[-1], b[-1]+d):
            continue
        count["simultaneous"] += 1
        if kind[i] != kind[j]:
            continue
        count["same"] += 1
        if not {label[i], label[j]} <= set(g["y"][g["days"] != day[i]]):
            continue
        count["trained"] += 1
        if clean:
            far = abs(a[:, None]-(b+d)) > 441
            a, b = a[far.all(1)], b[far.all(0)]
        if min(len(a), len(b)) < 4:
            continue
        count["separate"] += 1
        if used.intersection((i, j)):
            continue
        used.update((i, j))
        count["unique"] += 1
        yield i, j, a, b
    print("clean", clean, count)
    assert [count[k] for k in ("all", "distinct", "simultaneous", "same")] == [68, 60, 40, 26]


def features(i, times):
    def curve(offset):
        return np.mean([p["curve"](audio[i][k-offset:k-offset+441]) for k in times], axis=0)
    main = curve(88)
    return (np.maximum.reduceat(main, p["starts"]),
            np.maximum.reduceat(curve(1411), p["starts"]),
            p["lags"][main.argmax()])


def credit(z):
    return .5 if abs(z) <= 1e-10 else float(z > 0)


def unrestricted(scores, names, ids, distinct=True):
    # Post hoc. Enforce different names, with no supplied pair.
    z = scores[0, :, None] + scores[1, None, :]
    if distinct:
        np.fill_diagonal(z, -np.inf)
    best = z >= z.max()-1e-10
    return float(best[ids.index(names[0]), ids.index(names[1])])/best.sum()


def score(d, examples):
    train = g["days"] != d
    y = g["y"][train]
    rhythm = g["rhythm"]
    models = []
    for x in [rhythm, np.c_[rhythm, p["profile"]], np.c_[rhythm, p["early"]]]:
        model = make_pipeline(StandardScaler(), LogisticRegression(
            solver="liblinear", multi_class="ovr", class_weight="balanced",
            C=1, random_state=1, max_iter=500))
        models.append(model.fit(x[train], y))
    for i, j, a, b in examples:
        names = [label[i], label[j]]
        r = rhythm[[index[i], index[j]]]
        main, early, lag = map(np.array, zip(features(i, a), features(j, b)))
        outcomes, hits, joint = [], [], []
        for model, x in zip(models, [r, np.c_[r, main], np.c_[r, early]]):
            c = list(model.classes_)
            values = model.decision_function(x)
            joint.append(unrestricted(values, names, c))
            difference = np.subtract(*values)
            outcomes.append(credit(difference[c.index(names[0])]-difference[c.index(names[1])]))
            hits.append(int(np.array_equal(model.predict(x), names)))
        centers = [np.median(p["peak"][train][y == name]) for name in names]
        outcomes.append(credit(abs(lag[::-1]-centers).sum()-abs(lag-centers).sum()))
        ids = sorted(set(y))
        refs = [np.median(p["peak"][train][y == name]) for name in ids]
        joint.append(unrestricted(-abs(lag[:, None]-refs), names, ids))
        joint.append(unrestricted(-abs(lag[:, None]-refs), names, ids, False))
        joint.append(credit((lag[0]-lag[1])*(centers[0]-centers[1])))
        print(d, i, j, *names, len(a), len(b), *outcomes, *hits, *joint)
        yield set(names) == {"5560", "5561"}, outcomes + hits + joint


links = list(intersections())
for clean in (True, False):
    by_date = defaultdict(list)
    for row in select(links, clean):
        by_date[day[row[0]]].append(row)
    results = {d: list(score(d, by_date[d])) for d in sorted(by_date)}
    for adult in (False, True):
        daily = []
        for d, group in results.items():
            rows = [v for pair, v in group if pair or not adult]
            if rows:
                print("adult only", adult, d, len(rows), np.sum(rows, axis=0))
                daily.append(np.mean(rows, axis=0))
        print("means", np.mean(daily, axis=0))
        gain = np.subtract(*np.array(daily).T[[1, 0]])
        print("gain", gain.mean(), "omit", (gain.sum()-gain)/(len(gain)-1))


def attempt(lag, centers, distinct):
    # Post hoc abstention. Never substitute the next candidate after a tie.
    costs = [(abs(lag[0]-u) + abs(lag[1]-v), (a, b))
             for a, u in centers.items() for b, v in centers.items()
             if not distinct or a != b]
    if not costs:
        return None
    best = min(costs)[0]
    winners = [pair for cost, pair in costs if cost == best]
    if len(winners) != 1:
        return None
    pair, = winners
    if max(abs(x-centers[k]) for x, k in zip(lag, pair)) > 4.41:
        return None
    return pair


cases = Counter()
for i, j, a, b in select(links, True):
    truth = label[i], label[j]
    lag = features(i, a)[2], features(j, b)[2]
    for mode in ("full", "earlier", "hide1", "hide2"):
        mask = g["days"] < day[i] if mode == "earlier" else g["days"] != day[i]
        if mode.startswith("hide"):
            mask &= g["y"] != truth[int(mode[-1])-1]
        centers = {k: np.median(p["peak"][mask & (g["y"] == k)]) for k in set(g["y"][mask])}
        for distinct in (False, True):
            guess = attempt(lag, centers, distinct)
            status = "empty" if not centers else "known" if set(truth) <= centers.keys() else "missing"
            outcome = "abstain" if guess is None else "exact" if guess == truth else "error"
            cases[mode, distinct, status, outcome] += 1
            print("audit", mode, distinct, status, day[i], i, j, truth, guess, outcome)
for key in sorted(cases):
    print(key, cases[key])
