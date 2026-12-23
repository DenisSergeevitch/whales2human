"""T02 #1341. A fixed clock predicts the wearer's first click in a target bin."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import file_digest
from itertools import accumulate
import json
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat
from scipy.special import expit

HERE = Path(__file__).resolve().parent
T = 10_000_000  # integer arithmetic, not a claim of 100 ns precision
H = T // 2
LATE = {"sw091", "sw097", "sw100", "sw103", "sw115", "sw133", "sw134"}
# W02, experiments/dive.py
OFF = dict(
    zip(
        "061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
        (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620),
    )
)
if not __debug__:
    raise RuntimeError("Run without -O")


def ticks(x):
    return round(float(x) * T)


def inputs(root, other):
    files = {}
    for manifest in ("inputs", "dive-depth"):
        for line in (HERE / (manifest + ".sha256")).read_text().splitlines():
            h, key = line.split()
            if key == "S01/sperm-whale-dialogues.csv" or (
                manifest == "dive-depth" and key.startswith(("S19A/", "S06/"))
            ):
                files[key] = h
    if other:
        files["S81A/Shane_Annotations.xlsx"] = (
            "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
        )
    mats, tables = {}, {}
    for key, h in files.items():
        path = root / key
        with path.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == h, key
        if key.startswith("S06/"):
            mats["sw" + path.name[5:9]] = path
        elif key.startswith("S81A/"):
            book = load_workbook(path, read_only=True, data_only=True)
            rows = iter(book["AllCodas"].values)
            header = next(rows)
            tables["S81A"] = [dict(zip(header, r)) for r in rows if r[header.index("REC")]]
            book.close()
        else:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                tables[key.split("/")[0]] = list(csv.DictReader(stream))
    assert len(mats) == 23
    return mats, tables


@dataclass
class Call:
    at: int
    role: int
    clicks: tuple
    gaps: tuple
    tag: str
    invalid: bool = False
    disputed: bool = False


def labels(tables, name):
    cross = [
        (ticks(r["TsTo"]), r["REC"][6:9]) for r in tables["S01"] if r["REC"].startswith("sw061b")
    ]
    groups, credits = defaultdict(list), defaultdict(list)
    for r in tables[name]:
        rec = r["REC"]
        if not rec:
            continue
        tag = rec[:6]
        t = ticks(r["TsTo"])
        if rec == "sw061b00":
            (sec,) = {s for u, s in cross if abs(t - u) <= 1000}
            rec += "-" + sec
        if tag == "sw133a" and name == "S01":
            t -= ticks(7446.3355)
        role = int(int(r["Whale"]) == 1)
        if name != "S01":
            assert tag == r["Tag"]
            if r["Focal"] in ("", None):
                role = -1
            else:
                assert float(r["Focal"]) == role
        gaps = tuple(ticks(r.get("ICI" + str(j)) or 0) for j in range(1, int(r["nClicks"])))
        invalid = min(gaps, default=0) <= 0 or abs(sum(gaps) - ticks(r["Duration"])) > 5000
        a = Call(t, role, tuple(accumulate(gaps, initial=t)), gaps, tag, invalid)
        groups[rec].append(a)
        if role == 1 and not invalid:
            credits[tag[:5], len(gaps)].append(a)
    for rows in credits.values():
        for r in rows:
            r.disputed = any(
                r.tag != v.tag and all(abs(x - y) <= 20000 for x, y in zip(r.gaps, v.gaps))
                for v in rows
            )
    print(
        "input",
        name,
        len(groups),
        sum(map(len, groups.values())),
        Counter(
            "invalid" if a.invalid else "disputed" if a.disputed else a.role
            for rows in groups.values()
            for a in rows
        ),
    )
    return groups


def trace(path, tag):
    mat = loadmat(path, squeeze_me=True, variable_names=["A", "M", "fs", "p"])
    a, m, p = mat["A"], mat["M"], mat["p"]
    assert a.shape == m.shape == (len(p), 3) and mat["fs"] in (10, 12.5)
    step = ticks(1 / mat["fs"])
    stop = min(len(p) * step - 60 * T, (OFF.get(tag[2:], 10**6) - 30) * T)
    size = np.linalg.norm(m, axis=1, keepdims=True)
    return step, stop, p, np.column_stack([a, m / np.where(size > 0, size, np.nan)])


def sensors(data, t):
    """Use samples strictly before t. The pressure context ends one second earlier."""
    step, stop, p, x = data
    if t < 2 * T or t >= stop:
        return None

    def index(end):
        return (end - 1) // step

    z0, z1 = p[index(t - 2 * T)], p[index(t - T)]
    start = index(t - 2 * T) + 1
    end = index(t) + 1
    if start == 0 or not np.isfinite(x[start:end]).all() or not np.isfinite([z0, z1]).all():
        return None

    def movement(end):
        lo, mid, hi = (index(end - offset) + 1 for offset in (T, H, 0))
        v = x[lo:hi].reshape(-1, 2, 3)
        energy = np.sum(np.diff(v, axis=0) ** 2, axis=2)
        split = mid - lo

        def lrms(d):
            return np.log(np.sqrt(d.mean(axis=0)) + 1e-12)

        return tuple(
            np.concatenate(
                (
                    lrms(energy),
                    np.log(np.linalg.norm(v[-1] - v[0], axis=1) + 1e-12),
                    lrms(energy[split:]) - lrms(energy[: split - 1]),
                    energy.max(axis=0) / (energy.sum(axis=0) + 1e-24),
                )
            )
        )

    return (*movement(t - T), z1, z1 - z0), movement(t)


@dataclass
class Window:
    rec: str
    t: int
    state: tuple
    movement: tuple
    ahead: int
    near: int
    intervening: int
    status: str


def history(rows, t):
    """Input time, role, clicks already marked. No final click or duration feature."""
    info = []
    for role in (1, 0):
        prior = [a for a in rows if a.at < t and a.role == role]
        starts = [a.at for a in prior]
        last = max((u for a in prior for u in a.clicks if u < t), default=t - 5 * T)
        if role and t - last <= T:
            return None
        info.extend(
            [
                sum(u >= t - 5 * T for u in starts),
                min(5, (t - starts[-1]) / T) if starts else 5.0,
                min(5, (t - last) / T),
            ]
        )
        if role:
            info.append(min(5, (starts[-1] - starts[-2]) / T) if len(starts) > 1 else 5.0)
    return tuple(info)


def schedule(rows, phase):
    # Prior start in [t-5,t). Every row can trigger the clock, even one later disputed.
    ticks = set()
    for r in rows:
        first = (r.at - phase) // H * H + H + phase
        ticks.update(range(first, first + 5 * T, H))
    return sorted(t for t in ticks if t >= rows[0].at + T)


def sample(name, groups, mats, phase=0, delay=0):
    windows = []
    stage = defaultdict(Counter)
    tag = None
    for rec, section in sorted(groups.items()):
        if rec[:6] != tag:
            tag = rec[:6]
            data = trace(mats[tag], tag)
        count = stage["later" if tag[:5] in LATE else "earlier"]
        rows = sorted(section, key=lambda a: a.at)
        end = max(r.clicks[-1] for r in rows)
        unsure = [r for r in rows if r.disputed or r.invalid or r.role < 0]
        own = [r.at for r in rows if r.role == 1]
        for t in schedule(rows, phase):
            context = history(rows, t)
            if context is None:
                count["recent click"] += 1
                continue
            motion = sensors(data, t - delay)
            if motion is None:
                count["sensor"] += 1
                continue
            past, latest = motion
            # From here onward, classify the already issued decision.
            if any(a.at < t + 3 * H and a.clicks[-1] >= t - 5 * T for a in unsure):
                count["ambiguous"] += 1
                continue
            status = "full" if end >= t + 3 * H else "edge"
            count[status] += 1
            starts = [s - t for s in own if t <= s < t + 3 * H]
            windows.append(
                Window(
                    rec,
                    t,
                    context + past,
                    latest,
                    int(any(s >= T for s in starts)),
                    int(any(s < H for s in starts)),
                    int(any(s < T for s in starts)),
                    status,
                )
            )
    print("windows", name, {k: dict(v) for k, v in stage.items()})
    return windows


def fit(x, y, test):
    """Same summed logistic loss and slope penalty as buzz-direction/score.py."""
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1.0
    z = np.c_[np.ones(len(x)), (x - mu) / sd]
    reg = np.diag([0.0] + [10.0] * x.shape[1])
    w = np.zeros(z.shape[1])
    for _ in range(50):
        p = expit(z @ w)
        h = z.T @ ((p * (1 - p))[:, None] * z) + reg
        step = np.linalg.solve(h, z.T @ (p - y) + reg @ w)
        w -= step
        if abs(step).max() < 1e-10:
            xx = (test - mu) / sd
            return w[0] + xx @ w[1:], xx[:, -8:] @ w[-8:], np.quantile(expit(z @ w), 0.9)
    raise ArithmeticError("Ridge did not converge")


def forecasts(train, test, target):
    y = np.array([getattr(r, target) for r in train])
    results = [np.full(len(test), y.mean())]
    thresholds = [y.mean()]
    for idx in (slice(17, None), slice(None, 17), slice(None)):

        def data(rows):
            return np.array([a.state + a.movement for a in rows])[:, idx]

        z, part, cut = fit(data(train), y, data(test))
        results.append(expit(z))
        thresholds.append(cut)
    return np.array(results).T, np.array(thresholds), z - part, part


def shifts(rows, y, base, part, rng):
    # Circular shifts of only the latest second's additive contribution.
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.rec].append(i)
    losses = np.zeros(999)
    movable = 0
    for ix in groups.values():
        n = len(ix)
        offsets = rng.integers(n, size=(999, 1))
        if n > 1:
            movable += n
        rotated = part[ix][(np.arange(n) - offsets) % n]
        losses += ((expit(base[ix] + rotated) - y[ix]) ** 2).sum(axis=1)
    return losses / len(y), movable


def rounded(xs):
    return [round(float(x), 8) for x in xs]


def evaluate(label, allrows, target, audit=None, development=False):
    groups = defaultdict(list)
    for r in allrows:
        groups[r.rec[:5]].append(r)
    early = [r for r in allrows if r.rec[:5] not in LATE]
    rng = np.random.default_rng(1325)
    scores, rotations = [], []
    tp = np.zeros(4, dtype=int)
    fp = tp.copy()
    cases = hits = movable = 0
    for date, rows in sorted(groups.items()):
        if (date in LATE) == development:
            continue
        train = [r for r in early if r.rec[:5] != date]
        y = np.array([getattr(r, target) for r in rows])
        p, cut, base, part = forecasts(train, rows, target)
        alarm = p > cut
        scores.append(((p - y[:, None]) ** 2).mean(axis=0))
        null, n = shifts(rows, y, base, part, rng)
        rotations.append(null)
        movable += n
        tp += alarm.T @ y
        fp += alarm.T @ (1 - y)
        cases += len(rows)
        hits += sum(y)
        print(
            label,
            date,
            len(rows),
            sum(y),
            rounded(scores[-1]),
            "alarms",
            (alarm.T @ y).tolist(),
            (alarm.T @ (1 - y)).tolist(),
        )
        if audit:
            for i, r in enumerate(rows):
                print(
                    json.dumps(dict(**vars(r), run=label, p=p[i].tolist(), flag=alarm[i].tolist())),
                    file=audit,
                )
    if not development:
        print(label, "cuts", rounded(cut))
    avg = np.mean(scores, axis=0)
    gain = np.array([x[2] - x[3] for x in scores])
    drop = (gain.sum() - gain) / (len(gain) - 1)
    print(
        label,
        "equal",
        len(scores),
        cases,
        hits,
        rounded(avg),
        "gain",
        round(float(gain.mean()), 8),
        "wins",
        sum(gain > 0),
        "delete",
        rounded([drop.min(), drop.max()]),
        "move",
        movable,
        "as good",
        sum(np.mean(rotations, axis=0) <= avg[3] + 1e-12),
        "TP",
        tp.tolist(),
        "FP",
        fp.tolist(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", type=argparse.FileType("x"))
    parser.add_argument("--other", action="store_true", help="Recount the other annotation views")
    args = parser.parse_args()
    mats, tables = inputs(args.root, args.other)
    main_calls = labels(tables, "S19A")
    assert set(mats) == {r[:6] for r in main_calls}

    def full(rows):
        return [r for r in rows if r.status == "full"]

    issued = sample("main", main_calls, mats)
    rows = full(issued)
    print("order: training rate, latest second alone, context, context plus latest")
    for group in (False, True):
        print(
            "intervening account",
            group,
            dict(Counter((r.intervening, r.ahead) for r in rows if (r.rec[:5] in LATE) == group)),
        )
    evaluate("development", rows, "ahead", args.audit, True)
    evaluate("test", rows, "ahead", args.audit)
    evaluate("immediate", rows, "near", args.audit)
    evaluate("prior", [r for r in rows if r.state[0] > 0], "ahead")
    evaluate("edge", issued, "ahead")
    for name, phase, delay in [("guard", 0, T // 5), ("phase", T // 4, 0)]:
        other = full(sample(name, main_calls, mats, phase, delay))
        evaluate(name, other, "ahead")
    if args.other:
        for name in ("S01", "S81A"):
            other = full(sample(name, labels(tables, name), mats))
            evaluate(name, other, "ahead")


if __name__ == "__main__":
    main()
