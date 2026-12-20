"""T-366. Does a locally characteristic opening predict the next marked speaker?"""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from itertools import accumulate, combinations, groupby
from math import log
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

# One T-37 view per date. Release times before the 30-second buffer.
VIEWS = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
         "078a": 35600, "085a": 34260, "090b": 32485, "103a": None}
TRANSFER = "103a"
TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
S = 10**9
MS = S // 1000
LN2 = log(2)


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf8")
    hashes = {p: h for h, p in map(str.split, manifest.splitlines())}
    hashes[TABLE] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    hashes["S06/sw16_103aprh10.mat"] = (
        "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d")
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Check source version for {name}")
    return path


def rows(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def contrast(gaps):
    return (gaps[0] - gaps[2]) / (gaps[0] + gaps[2])


def catalogue(root):
    """Validate direction on pre-tag calls. Never fit on the evaluation dates."""
    units = defaultdict(lambda: defaultdict(list))
    lookup = {}
    total = Counter()
    for _, r in rows(root, "S01/DominicaCodas.csv"):
        day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        g = tuple(float(r[f"ICI{i}"]) for i in range(1, 4))
        if day.year > 2012:
            lookup[r["codaNUM2018"]] = (day, r["Unit"], r["Clan"], int(r["nClicks"]), g)
            continue
        total["rows"] += 1
        if int(r["nClicks"]) < 4 or min(g) < .015:
            continue
        total["eligible"] += 1
        units[r["Clan"], r["Unit"]][day].append(contrast(g))
    scores = {k: mean(map(mean, d.values())) for k, d in units.items()}
    print("historical", dict(total), "dates", len(set().union(*units.values())))
    for key, days in sorted(units.items()):
        print(*key, len(days), sum(map(len, days.values())), f"{scores[key]:+.6f}")

    def average(clan, omit=None):
        return mean(v for k, v in scores.items() if k[0] == clan and k != omit)

    diff = [average("EC1", k) - average("EC2", k) for k in scores]
    print("clan means and deletion range", average("EC1"), average("EC2"), min(diff), max(diff))
    return lookup


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    rec: str
    b: bool
    valid: bool
    start: int
    gaps: tuple
    marks: tuple


def parse(i, r, original):
    tag = r["REC"][2:6] if original else r["Tag"][2:]
    n = int(r["nClicks"])
    gaps = []
    for j in range(1, min(n, 29 if original else 41)):
        gap = round(float(r[f"ICI{j}"] or 0) * S)
        if gap <= 0:
            break
        gaps.append(gap)
    t = round(float(r["TsTo"]) * S)
    b = int(r["Whale"]) == 1 if original else r["Focal"] == "1.0"
    valid = len(gaps) == n - 1 and int(r["Whale"]) > 0
    if not original:
        valid &= r["Focal"] in {"0.0", "1.0"} and b == (int(r["Whale"]) == 1)
    return Call(i, tag, r["REC"], b, valid, t, tuple(gaps), tuple(accumulate(gaps, initial=t)))


def similar(g, h):
    return len(g) == len(h) and all(abs(a - b) <= 2*MS for a, b in zip(g, h))


def disputed(calls):
    groups = defaultdict(list)
    for c in calls:
        if c.b and c.valid and len(c.gaps) >= 3:
            groups[c.tag[:3], len(c.gaps)].append(c)
    pairs = [(a, b) for group in groups.values() for a, b in combinations(group, 2)
             if a.tag != b.tag and similar(a.gaps, b.gaps)]
    bad = {c.row for pair in pairs for c in pair}
    print("dual-credit links / rows", len(pairs), len(bad))
    return bad


def sources(root, tags, lookup, as_released):
    days = {t[:3] for t in tags}
    old = [parse(i, r, True) for i, r in rows(root, "S01/sperm-whale-dialogues.csv")
           if r["REC"][2:5] in days]
    old_bad = disputed(old)
    streams = defaultdict(list)
    for c in old:
        streams[c.tag].append(c)
    all_calls, audit, names = [], defaultdict(Counter), defaultdict(set)
    for i, r in rows(root, TABLE):
        if r["Tag"][2:5] not in days:
            continue
        c = parse(i, r, False)
        all_calls.append(c)
        if c.tag not in tags:
            continue
        a = audit[c.tag]
        if c.b:
            names[c.tag].add(r["Name"])
        key = lookup.get(r["codaNUM2018"])
        if key:
            d, unit, clan, n, g = key
            expected = "EC2" if c.tag == TRANSFER else "EC1"
            if (d.strftime("%j") != c.tag[:3] or unit != r["Unit"] or clan != expected
                    or d.year != int(r["Date"][-4:])):
                raise ValueError(f"Inconsistent catalogue context at row {i}")
            a[clan] += 1
            a["length_diff"] += n != int(r["nClicks"])
            a["gap_diff"] += any(abs(x/S - y) > .002 for x, y in zip(c.gaps, g))
    bad = disputed(all_calls)
    by_tag = defaultdict(list)
    for c in all_calls:
        if c.tag not in tags:
            continue
        a = audit[c.tag]
        if not c.valid:
            bad.add(c.row)
            a["invalid"] += 1
        matches = [p for p in streams[c.tag] if abs(p.start - c.start) <= MS//10]
        if c.rec == "sw061b00" and not as_released:
            # A tied start may have two labels but must identify a single REC.
            rec, = {p.rec for p in matches}
            c = replace(c, rec=rec)
            a[rec] += 1
        by_tag[c.tag].append(c)
        if len(matches) == 1:
            a["matched"] += 1
            if c.b != matches[0].b:
                raise ValueError(f"Role conflict at {c.row}")
        if c.b and any(p.row in old_bad for p in matches):
            bad.add(c.row)
    for tag in tags:
        name, = names[tag]
        print(tag, "audit", dict(audit[tag]), "blocked", sum(c.row in bad for c in by_tag[tag]))
        yield tag, name, by_tag[tag], bad


def sensors(root, tag):
    year = 14 if tag in ("106a", "114b", "119b") else 16 if tag == TRANSFER else 15
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    m = loadmat(path, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    if m["fs"] != 10:
        raise ValueError(tag)
    stop = (VIEWS[tag] - 30)*10 if VIEWS[tag] else None
    return np.column_stack((m["p"], m["pitch"]))[:stop]


@dataclass
class Turn:
    tag: str
    name: str
    rec: str
    cue: int
    target: int
    delay: float
    overlap: bool
    x: float
    y: int
    context: list
    rhythm: list


def history(before, start, t, last_b, gaps, motion):
    features = []
    for role in (False, True):
        times = [c.start for c in before if c.b == role]
        features.extend([len(times), (start-times[-1])/S if times else 12,
                         (times[-1]-times[-2])/S if len(times) > 1 else 12,
                         int(bool(before) and before[-1].b == role)])
    features.extend([(t-last_b)/S, *sorted(g/S for g in gaps), sum(gaps)/S])
    k = t // (S//10)
    features.extend([*motion[k], *(motion[k]-motion[k-20])])
    prior = [c for c in before if c.b and len(c.marks) >= 4 and c.marks[3] <= t]
    return features, [contrast(prior[-1].gaps), 1] if prior else [0, 0]


def choose(group, j, bad, motion, name):
    """Return one turn or a single exclusion reason. Do not bridge a rejected start."""
    c = group[j]
    if c.b:
        return "B"
    if c.row in bad:
        return "bad_cue"
    g = c.gaps[:3]
    if len(g) != 3 or min(g) < 15*MS:
        return "no_prefix"
    start, t = c.start, c.marks[3]
    others = [q for q in group if q.row != c.row]
    if any(start <= q.start <= t for q in others):
        return "underway"
    past = group[:j]
    before = [q for q in past if q.start >= start-12*S]
    marked = [(z, q) for q in past for z in q.marks if t-12*S <= z <= t]
    b_clicks = [(z, q.row) for z, q in marked if q.b]
    last_b, source = max(b_clicks, default=(t-12*S, None))
    if source in bad or any(q.row in bad for q in before):
        return "bad_history"
    if any(abs(z-u) <= 2*MS for q in past for z in q.marks if z <= t for u in c.marks[:4]):
        return "collision"
    if any(start-q.start <= S and len(q.gaps) >= 3 and q.marks[3] <= t
           and similar(g, q.gaps[:3]) for q in past):
        return "copy"
    if j+1 == len(group):
        return "missing"
    nxt = group[j+1]
    lead = nxt.start - t
    if lead <= S//10:
        return "early"
    if lead > 6*S:
        return "late"
    if nxt.row in bad:
        return "bad_next"
    if any(abs(z-nxt.start) <= 2*MS for q in group if q != nxt for z in q.marks):
        return "ambiguous"
    left, right = t//(S//10)-20, nxt.start//(S//10)
    if left < 0 or right >= len(motion) or not np.isfinite(motion[left:right+1]).all():
        return "coverage"
    data, rhythm = history(before, start, t, last_b, g, motion)
    overlap = any(q.b and q.marks[-1] >= start for q in past)
    return Turn(c.tag, name, c.rec, c.row, nxt.row, lead/S, overlap,
                contrast(g), int(nxt.b), data, rhythm)


def trials(root, transfer, details, as_released=False):
    lookup = catalogue(root)
    tags = [tag for tag in VIEWS if transfer or tag != TRANSFER]
    selected = []
    total = Counter()
    for tag, name, calls, bad in sources(root, tags, lookup, as_released):
        motion = sensors(root, tag)
        count = Counter(rows=len(calls), marks=sum(len(c.marks) for c in calls))
        calls.sort(key=lambda c: (c.rec, c.start, c.row))
        for _, records in groupby(calls, lambda c: c.rec):
            group = list(records)
            count["REC"] += 1
            for j, c in enumerate(group):
                result = choose(group, j, bad, motion, name)
                if isinstance(result, str):
                    count[result] += 1
                    if details and not c.b:
                        print("excluded", tag, c.row, result)
                else:
                    selected.append(result)
                    count["used"] += 1
        print(tag, "flow", dict(count))
        if tag != TRANSFER:
            total.update(count)
    print("development flow", dict(total))
    return selected


def fit(x, y, train, test):
    """Newton steps for a ridge logit. Return natural log odds on test."""
    sd = x[train].std(axis=0)
    z = (x - x[train].mean(axis=0)) / np.where(sd > 1e-12, sd, 1)
    z = np.column_stack((np.ones(len(x)), z))
    a = z[train]
    penalty = np.diag([0] + [10]*x.shape[1])
    w = np.zeros(z.shape[1])
    for _ in range(50):
        p = expit(a @ w)
        grad = a.T @ (p-y[train]) + penalty @ w
        if np.max(abs(grad)) < 1e-8:
            return z[test] @ w
        h = (a.T * (p*(1-p))) @ a + penalty
        w -= np.linalg.solve(h, grad)
    raise ValueError("Ridge fit did not converge")


def predict(events, transfer, adjustment=""):
    x = np.array([e.context + (e.rhythm if adjustment == "prior" else []) for e in events])
    y = np.array([e.y for e in events])
    tag = np.array([e.tag for e in events])
    groups = np.array([e.name for e in events]) if adjustment == "wearer" else tag
    test = (tag == TRANSFER) if transfer else (tag != TRANSFER)
    logits = np.zeros(len(events))
    for group in sorted(set(groups[test])):
        train = (tag != TRANSFER) & (groups != group)
        held = test & (groups == group)
        logits[held] = fit(x, y, train, held)
    return logits[test]


def loss(logit, y):
    return np.logaddexp(0, (1-2*y)*logit) / LN2


def ceiling(z, x, y, weights):
    """Best possible single nonnegative multiplier, even with labels revealed."""
    def slope(k):
        return weights @ (x * (expit(z + k*LN2*x) - y))

    if slope(0) >= 0:
        return 0., 0., slope(0)
    if np.all(weights * x * (2*y-1) >= 0):
        return np.inf, weights @ (loss(z, y) * (x != 0)), slope(0)
    lo, hi = 0., 1.
    while slope(hi) < 0:
        if hi > 1e12:
            raise ValueError("No finite best strength")
        hi *= 2
    for _ in range(60):
        mid = (lo+hi)/2
        if slope(mid) < 0:
            lo = mid
        else:
            hi = mid
    return hi, weights @ (loss(z, y)-loss(z + hi*LN2*x, y)), slope(0)


def timing_control(rows, by_rec, z, x, y, weights):
    """Keep one cue all recording. Also average over every cyclic shift exactly."""
    first = np.empty_like(x)
    rotated = np.empty_like(x)
    later = np.ones(len(rows), bool)
    for ii in by_rec.values():
        later[ii[0]] = False
        first[ii] = x[ii[0]]
        # Across all shifts, every slot receives each x in the group once.
        rotated[ii] = loss(z[ii, None] + LN2*x[ii], y[ii, None]).mean(axis=1)
    carry = z + LN2*first
    local = loss(z + LN2*x, y)
    saving = loss(carry, y) - local
    tags = np.array([e.tag for e in rows])
    print("tag later wins vs first, first loss, actual vs first, actual vs rotation mean")
    for t in [*dict.fromkeys(tags), "all"]:
        m = tags == t if t != "all" else np.ones(len(rows), bool)
        w = weights*m / weights[m].sum()
        print(t, sum(m & later), sum(m & later & (saving > 0)),
              *(f"{w @ v:.8f}" for v in (loss(carry, y), saving, rotated-local)))
    print("vs first: best_k, max_saving, slope0", *ceiling(carry, x-first, y, weights))


def summarize(events, z, transfer, details=False, full=False):
    rows = [e for e in events if (e.tag == TRANSFER) == transfer]
    tag = np.array([e.tag for e in rows])
    y = np.array([e.y for e in rows])
    x = np.array([e.x for e in rows]) * (-1 if transfer else 1)
    size = Counter(tag.tolist())
    weights = np.array([1/len(size)/size[t] for t in tag])
    base, local = loss(z, y), loss(z + LN2*x, y)
    gain = base - local
    if not full:
        return weights @ gain
    if details:
        for i, e in enumerate(rows):
            print("turn", e.tag, e.cue, e.target, e.y, f"{e.delay:.7f}",
                  f"{x[i]:+.10f}", f"{expit(z[i]):.12f}", f"{expit(z[i]+LN2*x[i]):.12f}",
                  f"{gain[i]:+.12f}")
    print("tag n B wins ties history local saving opposite best_k max_saving slope0")
    for t in [*size, "mean"]:
        mask = tag == t if t in size else np.ones(len(y), bool)
        w = weights*mask / sum(weights[mask])
        values = [w @ base, w @ local, w @ gain, w @ loss(z - LN2*x, y),
                  *ceiling(z, x, y, w)]
        print(t, sum(mask), sum(y[mask]), sum(gain[mask] > 0), sum(gain[mask] == 0),
              *(f"{v:.8f}" for v in values))

    rng = np.random.default_rng(366)
    by_rec = defaultdict(list)
    for i, e in enumerate(rows):
        by_rec[e.tag, e.rec].append(i)
    shifted = np.tile(x, (999, 1))
    movable = 0
    for ii in by_rec.values():
        if np.ptp(x[ii]) > 0:
            movable += len(ii)
            idx = np.arange(len(ii)) - rng.integers(len(ii), size=(999, 1))
            shifted[:, ii] = x[ii][idx]
    null = (base - loss(z + LN2*shifted, y)) @ weights
    print("REC, movable, rotation mean, >= observed, tail", len(by_rec), movable,
          f"{null.mean():+.8f}", sum(null >= weights @ gain - 1e-14),
          (1+sum(null >= weights @ gain - 1e-14))/1000)
    timing_control(rows, by_rec, z, x, y, weights)
    for label, mask in [("lead > .5", [e.delay > .5 for e in rows]),
                        ("no overlap", [not e.overlap for e in rows])]:
        dates = sorted(set(tag[mask]))
        print(label, sum(mask), len(dates),
              mean(gain[(tag == t) & mask].mean() for t in dates) if dates else None)
    return weights @ gain


def run(events, transfer, details):
    print("transfer" if transfer else "development")
    summarize(events, predict(events, transfer), transfer, details, True)
    for control in ["prior", "wearer"]:
        print(control, summarize(events, predict(events, transfer, control), transfer))
    for t in sorted({e.tag for e in events} - {TRANSFER}):
        subset = [e for e in events if e.tag != t]
        print("omit", t, summarize(subset, predict(subset, transfer), transfer))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--as-released", action="store_true", help="keep the truncated sw061b00 REC")
    cli.add_argument("--transfer", action="store_true", help="score only 103a, trained on development")
    args = cli.parse_args()
    run(trials(args.root, args.transfer, args.details, args.as_released), args.transfer, args.details)
