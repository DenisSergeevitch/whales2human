"""Transfer the T-1285 forecast without training on an evaluation deployment."""
import argparse
import runpy
from collections import Counter
from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from itertools import product
from math import isfinite
from pathlib import Path

import numpy as np
import rdata

PARENT = Path(__file__).with_name("buzz_effort_rank.py")
if sha256(PARENT.read_bytes()).hexdigest() != "1bbe6ffa558a00718567caf6a554f3a1cbda6ad5c3110a45d776e159960365f4":
    raise ValueError("Expected the published T-1285 scorer")
r = runpy.run_path(str(PARENT))
M = r["M"]
EARLY = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = {199: ("199a", "199b", "199c"), 182: ("182a", "182b"), 186: ("186a", "186b")}
STOPS = {182: "2017-07-01T22:18:00+00:00", 186: "2017-07-06T04:12:00+00:00"}


def load_test(path):
    if sha256(path.read_bytes()).hexdigest() != EARLY:
        raise ValueError("Expected S148M at 966fe648")
    table = rdata.read_rda(path)["mtab"]
    tags = {tag: {} for group in GROUPS.values() for tag in group}
    follow = set()
    cols = ["Tag_ID", "Start_UTC", "Session", "depth_first", "fl_rate", "nBUZZ"]
    for pos, (name, utc, state, z, n, k) in enumerate(table[cols].itertuples(index=False), 1):
        tag = name[-4:]
        if tag not in tags or name != ("sw05_" if tag.startswith("199") else "sw17_") + tag:
            continue
        grid = tags[tag]
        t = round(utc * 1000)
        last = next(reversed(grid), None)
        if abs(t-utc*1000) > .001 or (last is not None and (t-last != M or grid[last].pos+1 != pos)):
            raise ValueError(f"Check source time at {pos}")
        if any(isfinite(x) and (x != int(x) or x < 0) for x in (n, k)):
            raise ValueError(f"Invalid count at {pos}")
        if state == "Baseline" and isfinite(n):
            follow.add(pos)
        ok = pos in follow and isfinite(z) and isfinite(k)
        grid[t] = r["Minute"](pos, z, n, int(k > 0) if isfinite(k) else None, ok)
    if not all(tags.values()):
        raise ValueError("Missing S148M tag")
    return tags, follow


def extend(h, b, t):
    """Sensitivity only: five counts and flags, still three depth steps."""
    past = [b[t-j*M] for j in range(5, 0, -1)]
    own = (*h.own[:4], *(x.n/5 for x in past), *(x.buzz for x in past))
    return replace(h, own=own)


def select(a, b, tag, follow, stop, five):
    held, counts = [], Counter()
    phase = min(a) % M
    for t, row in b.items():
        if t+M > stop:
            counts["cut"] += 1
            continue
        h = r["history"](a, b, t, phase)
        if isinstance(h, str):
            counts[h] += 1
            continue
        if five:
            h = extend(h, b, t)
        # Recompute with future and unused minutes removed, target masked.
        s = r["cue_start"](t, phase)
        donor = {s-j*M: a[s-j*M] for j in range(3)}
        prior = {t-j*M: b[t-j*M] for j in range(1, 6)}
        prior[t] = replace(row, n=-1, buzz=None, use=False)
        masked = r["history"](donor, prior, t, phase)
        if (extend(masked, prior, t) if five else masked) != h:
            raise ValueError(f"Future dependency at {row.pos}")
        if row.pos not in follow:
            counts[f"lost{h.cue}"] += 1
            continue
        counts[f"kept{h.cue}"] += 1
        held.append(r["Trial"](tag, row.pos, h, int(row.n)))
    return held, counts


def directions(group, reverse):
    tags = GROUPS[group]
    for i, a in enumerate(tags):
        yield a, tags[(i + (-1 if reverse else 1)) % len(tags)]


def predict(train, g, held):
    if g in train or set(train) - r["PAIRS"].keys():
        raise ValueError("Training must contain only 2019 tags")
    return r["forecasts"]({**train, g: held}, g)


def minute_scores(held, joint, own):
    y = np.array([x.y for x in held])
    cue = np.array([x.h.cue for x in held])
    c = np.asarray(joint)/r["K"]
    return np.array([np.mean((y-p)**2) for p in (c, c+cue, np.asarray(own)/r["K"])])


def summary(cases):
    if not cases or not all(cases.values()):
        return None
    metrics = np.array([r["score"](rows) for rows in cases.values()])
    gains = metrics[:, 0]-metrics[:, 1]
    joint, plus, own, residual, pre, last, target = metrics.mean(axis=0).tolist()
    ranks = [np.mean([.5+.5*np.sign(x[0]) for x in rows]) for rows in cases.values()]
    return {
        "C": joint, "F": plus, "H": own, "pre": pre, "last": last, "target": target,
        "gain": joint-plus, "bound": max(residual, 0)**2, "rank": float(np.mean(ranks)),
        "wins": int(sum(gains > 0)), "minimum": min(map(len, cases.values())),
        "omit": {g: float(np.delete(gains, i).mean()) for i, g in enumerate(cases)},
        "tail": sum(int(np.dot(s, gains) >= gains.sum()-1e-10)
                    for s in product((-1, 1), repeat=len(gains))),
    }


def verdict(v, rotated, controls):
    if not v or v["minimum"] < 10:
        return "INCONCLUSIVE"
    if v["C"] == 0 or v["gain"] < .01*v["C"] or v["wins"] < 2:
        return "RETIRE"
    if (v["F"] >= v["H"] or v["target"] <= v["pre"] or min(v["omit"].values()) <= 0
            or not rotated or v["gain"] <= rotated["gain"]
            or any(not c or c["gain"] <= 0 for c in controls)):
        return "INCONCLUSIVE"
    return "CANDIDATE"


def long_training(data, groups):
    times = {row.pos: t for grid in data.values() for t, row in grid.items()}
    return {g: [replace(x, h=extend(x.h, data[x.tag], times[x.b])) for x in rows]
            for g, rows in groups.items()}


def collect(tags, follow, g, offset, reverse, five):
    stop = int(datetime.fromisoformat(STOPS[g]).timestamp()*1000) if g in STOPS else float("inf")
    held = []
    for a, b in directions(g, reverse):
        grid = {t+offset: v for t, v in tags[a].items()}
        rows, counts = select(grid, tags[b], b, follow, stop, five)
        if not (reverse or five or offset):
            lag = M + (min(tags[b])-min(grid)) % M
            print("coverage", a, b, "lag_s", lag/1000, dict(counts))
        held.extend(rows)
    return held


def compare(train, g, held, details):
    if not held:
        return [], [], None
    joint, own = predict(train, g, held)
    original = list(r["contrasts"](held, joint, own, details=details))
    rotated = list(r["contrasts"](held, joint, own, shift=True))
    return original, rotated, minute_scores(held, joint, own)


def transfer(train, tags, follow, label, details=False, offset=0, reverse=False, five=False):
    cases, rotated, links = {}, {}, {}
    minute = []
    for g in GROUPS:
        held = collect(tags, follow, g, offset, reverse, five)
        for x in held:
            if x.b in links:
                raise ValueError(f"Duplicate test minute {x.b}")
            links[x.b] = (x.h.a, x.h.cue)
        rows, shifted, mse = compare(train, g, held, details)
        cases[g], rotated[g] = rows, shifted
        if mse is not None:
            minute.append(mse)
        signs = Counter(int(np.sign(row[0])) for row in rows)
        print(label, g, len(held), sum(x.h.cue for x in held), len(rows),
              *(signs[k] for k in (1, 0, -1)),
              r["score"](rows).round(7).tolist() if rows else "no matches")
        if label == "primary":
            print("minute C F H", g, mse.tolist() if mse is not None else "NA")
            print("rotation", g, len(shifted),
                  r["score"](shifted).round(7).tolist() if shifted else "NA")
    result, control = summary(cases), summary(rotated)
    print(label, "equal", result)
    if label == "primary":
        print("rotation equal", control)
        if len(minute) == len(GROUPS):
            print("minute equal C F H", np.mean(minute, axis=0).tolist())
    return result, control, links


def main(training, test, details):
    data = r["load"](training)
    train = r["trials"](data, 0)
    if sum(map(len, train.values())) != 2375:
        raise ValueError("Training selection differs from T-1285")
    extended = long_training(data, train)
    r["evaluate"](extended, "2019-five")
    tags, follow = load_test(test)
    print("scenario group minutes marks matches more tied fewer [C F H residual pre last target]")
    if details:
        print("match tag marked_B marked_A zero_B zero_A target joint own pre last")
    primary, rotated, old = transfer(train, tags, follow, "primary", details)
    controls = []
    for seconds in (-15, 15):
        v, _, new = transfer(train, tags, follow, f"clock{seconds}", offset=seconds*1000)
        common = old.keys() & new.keys()
        print("clock", seconds, "lost/added/changed A row/changed mark", len(old)-len(common),
              len(new)-len(common), sum(old[i][0] != new[i][0] for i in common),
              sum(old[i][1] != new[i][1] for i in common))
        controls.append(v)
    controls.append(transfer(train, tags, follow, "reverse", reverse=True)[0])
    transfer(extended, tags, follow, "five", five=True)
    print("transfer verdict", verdict(primary, rotated, controls))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("training", type=Path)
    parser.add_argument("test", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.training, args.test, args.details)
