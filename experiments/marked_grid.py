"""T02 / #794. Fixed-time forecasts of exported marks. See marked-grid-plan.md."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.io import loadmat
from scipy.special import expit

HERE = Path(__file__).resolve().parent
S, STEP = 1_000_000, 200_000
DEV = "106a 114b 119a 061b 078a 085a 090b".split()
TEST = "091a 097a 100a 103a 115b 133a 134a".split()
ALT = ["091b", "097a", "100b", *TEST[3:]]
MAY = ["140", "143"]
STOP = dict(zip(DEV, (30655, 23390, 33470, 26830, 35600, 34260, 32485)))
MARKS = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def pins(name):
    return {k: v for v, k in (r.split() for r in (HERE / name).read_text().splitlines() if r)}


def checked(file, sha):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"Check input {file.name}")
    return file


def us(x):
    return round(float(x) * S)


@dataclass(frozen=True)
class Mark:
    rec: str
    row: int
    tag: str
    wearer: bool
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]


def read(root):
    groups, limits, traces = defaultdict(list), {}, {}
    with checked(root / MARKS, PIN).open(encoding="utf-8-sig", newline="") as f:
        unknown = Counter()
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if r["Focal"] not in ("0.0", "1.0"):
                unknown[tag] += 1
                continue
            clicks = [us(r["TsTo"])]
            for k in range(1, min(40, int(float(r["nClicks"])))):
                x = r[f"ICI{k}"]
                if not x or float(x) <= 0:
                    break
                clicks.append(clicks[-1] + us(x))
            groups[tag].append(Mark(r["REC"], i, tag, r["Focal"] == "1.0", tuple(clicks)))
    print("unassigned", unknown)
    assert len(groups) + len(unknown) == 23
    assert not set(unknown).intersection(DEV + TEST + ALT)
    for tag in DEV:
        limits[tag] = (STOP[tag] - 30) * S
    for name, sha in pins("translator/sensors.sha256").items():
        tag = name[5:9]
        if tag in DEV + TEST:
            m = loadmat(checked(root / "S06" / name, sha), variable_names=["p", "fs"],
                        squeeze_me=True)
            fs = float(m["fs"])
            assert fs > 0 and (2*fs).is_integer()
            traces[tag] = fs, m["p"]
    assert set(traces) == set(DEV + TEST)
    audio = pins("may-audio.sha256")
    for name, sha in sorted(pins("inputs.sha256").items()):
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        file = checked(root / name, sha)
        rec, tag = file.stem, file.stem[2:6]
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        if (set(sheet.col_values(1)[1:]) - {0, 1}
                or rec in ("sw140b_Coda_27", "sw143a_Coda_8")):
            print("skip", rec, sheet.nrows - 1)
            continue
        path = f"S04/{rec}.flac"
        info = sf.info(str(checked(root / path, audio[path])))
        limits[rec] = info.frames * S // info.samplerate
        for j in range(1, sheet.nrows):
            seq = tuple(us(x) for x in sheet.row_values(j)[4:] if x != "")
            assert seq and seq[0] >= 0 and list(seq) == sorted(seq)
            groups[rec].append(Mark(rec, j + 1, tag, sheet.cell_value(j, 1) == 1, seq))
        print("audio", rec, limits[rec], len(groups[rec]),
              "clicks beyond", sum(t > limits[rec] for r in groups[rec] for t in r.clicks))
    return groups, limits, traces


def extra_sheets(root, groups):
    """Screen every other worksheet for competing credits, never score it."""
    extra = {}
    headers = {f"S04/{k}": v for k, v in pins("sensor-shape.sha256").items()}
    for name, sha in {**pins("inputs.sha256"), **headers}.items():
        rec = Path(name).stem
        if rec in groups or not (name.startswith("S04/") and name.endswith(".xls")):
            continue
        sheet = xlrd.open_workbook(str(checked(root / name, sha))).sheet_by_index(0)
        extra[rec] = [
            Mark(rec, j+1, rec[2:6], True, tuple(us(x) for x in sheet.row_values(j)[4:] if x != ""))
            for j in range(1, sheet.nrows) if sheet.cell_value(j, 1) == 1
        ]
    assert len(extra) == 13
    return extra


def disputes(groups):
    by = defaultdict(list)
    for calls in groups.values():
        for c in calls:
            if c.wearer:
                by[c.tag[:3], len(c.clicks)].append(c)
    bad = set()
    for rows in by.values():
        for a, b in combinations(rows, 2):
            if a.tag != b.tag and all(
                abs((v-u) - (y-x)) <= 2000
                for u, v, x, y in zip(a.clicks, a.clicks[1:], b.clicks, b.clicks[1:])
            ):
                bad.update([a, b])
    return bad


def motion(trace, t):
    if trace is not None:
        fs, p = trace
        i = ((t-S) * int(2*fs) - 1) // (2*S)
        if i >= 10*fs and i < len(p):
            a, b, c = p[i], p[i-int(2*fs)], p[i-int(10*fs)]
            if np.isfinite([a, b, c]).all():
                return a/100, (a-b)/2, (a-c)/10, 0
    return 0, 0, 0, 1


@dataclass
class Tick:
    day: str
    last: Mark
    t: int
    y: int
    next_row: int
    fast: bool
    bracket: bool
    h: tuple
    clicks: tuple
    cue: int
    delay: int
    stale: int
    move: tuple


def schedule(calls, limit, trace, offset, flow):
    """History decides eligibility. Only y, next_row, fast and bracket look ahead."""
    w = sorted((c for c in calls if c.wearer), key=lambda c: (c.t, c.row))
    ws = [c.t for c in w]
    other = sorted(c.t for c in calls if not c.wearer)
    wc = sorted(t for c in w for t in c.clicks)
    oc = sorted(t for c in calls if not c.wearer for t in c.clicks)
    by_rec = defaultdict(list)
    ready = {}
    for c in calls:
        by_rec[c.rec].append(c.t)
        if not c.wearer and len(c.clicks) >= 3:
            ready[c.t] = min(ready.get(c.t, 10**20), c.clicks[2] + S//10)
    flow["wearer"] += len(w)
    for i, last in enumerate(w):
        first = last.t + S
        for t in range(first + (offset-first) % STEP, last.t + 8*S + 1, STEP):
            if bisect_right(ws, t) != i+1:
                flow["superseded"] += 1
                continue
            if t + STEP > limit:
                flow["edge"] += 1
                continue

            def count(times, lo, hi):
                return min(5, bisect_right(times, t-lo) - bisect_right(times, t-hi))

            age = t-last.t
            gap = last.t-ws[i-1] if i else 10*S
            recent = other[bisect_right(other, t-4*STEP):bisect_right(other, t-STEP)]
            wc0 = count(wc, 0, STEP)
            age_bin = min(13, (age-S)//(S//2))
            h = (1, *(int(k == age_bin) for k in range(14)), min(gap, 10*S)/(10*S),
                 int(i > 0 and abs(age-gap) <= S//2), count(ws, 0, 8*S),
                 count(other, 4*STEP, 8*S), int(count(other, 0, STEP) > 0),
                 wc0, count(wc, STEP, 4*STEP))
            oc1 = count(oc, STEP, 4*STEP)
            clicks = (count(oc, 0, STEP), oc1, int(oc1 > 0))
            delay = int(any(ready.get(o, 10**20) <= t for o in recent))
            stale = int(count(other, 6*STEP, 9*STEP) > 0)
            nxt = w[i+1] if i+1 < len(w) else None
            y = int(nxt is not None and nxt.t <= t+STEP)
            fast = nxt is not None and nxt.t-last.t <= 6*S
            bracket = any(t+STEP <= u <= t+10*S for u in by_rec[last.rec])
            yield Tick(last.tag[:3], last, t, y, nxt.row if nxt else 0, fast, bracket,
                       h, clicks, int(bool(recent)), delay, stale, motion(trace, t))


def clocks(data, tags, offset=0, bad=frozenset()):
    groups, limits, traces = data
    ticks = []
    for tag in tags:
        flow = Counter()
        for name, calls in groups.items():
            if (name[2:5] if name.startswith("sw") else name) != tag:
                continue
            kept = [c for c in calls if c not in bad]
            flow["drops"] += len(calls)-len(kept)
            ticks.extend(schedule(kept, limits.get(name, 10**20), traces.get(name), offset, flow))
        print("flow", tag, dict(flow))
    return ticks


def fit(x, y):
    # Newton on pooled training ticks. Unit penalty except on the intercept.
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0
    b = np.zeros(x.shape[1])
    for _ in range(50):
        p = expit(x @ b)
        d = np.linalg.solve(x.T @ ((p*(1-p))[:, None]*x) + penalty,
                            x.T @ (p-y) + penalty @ b)
        b -= d
        if max(abs(d)) < 1e-10:
            return b
    raise ValueError("fit did not converge")


def design(ticks):
    h = np.array([r.h for r in ticks])
    clicks = np.column_stack((h, [r.clicks for r in ticks]))
    m = np.column_stack((clicks, [r.move for r in ticks]))
    cue = [r.cue for r in ticks]
    return dict(h=h, hc=np.column_stack((h, cue)), base=clicks,
                full=np.column_stack((clicks, cue)),
                stale=np.column_stack((clicks, [r.stale for r in ticks])),
                trained_delay=np.column_stack((clicks, [r.delay for r in ticks])),
                motion=m, mc=np.column_stack((m, cue)))


def train(ticks):
    y = np.array([r.y for r in ticks])
    weights = {k: fit(x, y) for k, x in design(ticks).items()}
    for name in ("hc", "full", "stale", "mc", "trained_delay"):
        print("slope", name, "%.9f" % weights[name][-1])
    weights["constant"] = np.log(y.mean()/(1-y.mean()))
    print("training", len(y), y.sum(), "flagged", sum(r.cue for r in ticks),
          "pressure missing", sum(r.move[-1] for r in ticks))
    return weights


def avg(delta, days, mask):
    return np.mean([delta[mask & (days == d)].mean() for d in np.unique(days[mask])])


def rotate(ticks, cue, conditioned):
    # Each tick sees every other flag within the group equally often.
    by = defaultdict(list)
    for i, r in enumerate(ticks):
        key = r.last.tag, r.last.rec, r.clicks if conditioned else ()
        by[key].append(i)
    freq = cue.astype(float)
    for idx in by.values():
        if len(idx) > 1:
            freq[idx] = (sum(cue[idx])-cue[idx])/(len(idx)-1)
    return freq


def score(name, ticks, b, details):
    x = design(ticks)
    y = np.array([r.y for r in ticks])
    days = np.array([r.day for r in ticks])
    all_ticks = y >= 0
    cue = np.array([r.cue for r in ticks])
    delay = np.array([r.delay for r in ticks])
    # The alternate panel replaces two tags without loading their pressure.
    # Report timing alone there and on the May clips.
    use_motion = name != "alternate" and not name.startswith("may")
    eta = {k: v @ b[k] for k, v in x.items() if use_motion or k not in ("motion", "mc")}
    eta["constant"] = np.full(len(y), b["constant"])
    off = eta["full"] - cue*b["full"][-1]
    on = off + b["full"][-1]
    eta["delay"] = off + delay*b["full"][-1]

    def loss(z):
        return np.logaddexp(0, (1-2*y)*z)

    losses = {k: loss(z) for k, z in eta.items()}
    for key in ("rotation", "matched"):
        freq = rotate(ticks, cue, key == "matched")
        losses[key] = (1-freq)*loss(off) + freq*loss(on)
    mixed = cue != freq
    assert np.all(delay <= cue)
    delta = losses["base"] - losses["full"]
    bracket = np.array([r.bracket for r in ticks])
    # At y=1 the loss for a row currently labelled zero changes by -logit.
    change = np.where((y == 0) & ~bracket, eta["full"]-eta["base"], 0)
    recent = np.array([r.h[-2] > 0 for r in ticks])
    for d in sorted(set(days)):
        i = days == d
        print("date", name, d, "ticks y flags hits delayed delayed_hits missing",
              i.sum(), y[i].sum(), cue[i].sum(), y[i] @ cue[i], delay[i].sum(),
              y[i] @ delay[i], sum(r.move[-1] for r in ticks if r.day == d) if use_motion else "NA",
              "base gain stale_gain delayed_gain", *(f"{a[i].mean():.9f}" for a in
                (losses["base"], delta, losses["base"]-losses["stale"],
                 losses["base"]-losses["delay"])))
        if name in ("test", "may"):
            moved = i & (cue != delay)
            print("audit", d, "mixed flags mixed_hits withheld hits change refit_gain matched_gain",
                  mixed[i].sum(), cue[mixed & i].sum(), y[mixed & i].sum(),
                  moved.sum(), y[moved].sum(),
                  "%.9f" % ((losses["full"]-losses["delay"])[moved].sum()/i.sum()),
                  "%.9f" % (losses["base"]-losses["trained_delay"])[i].mean(),
                  "%.9f" % (losses["base"]-losses["matched"])[i].mean())
        if name == "may":
            rec = np.array([r.last.rec for r in ticks])
            for key in sorted(set(rec[i])):
                group = rec == key
                print("file", key, group.sum(), y[group].sum(), cue[group].sum(),
                      "gain, without", delta[group].mean(), delta[i & ~group].mean())
    print("mean loss", name, " ".join(f"{k}={avg(v, days, all_ticks):.9f}"
                                     for k, v in losses.items()))
    print("gain", name, f"{avg(delta, days, all_ticks):.9f}", "unbracketed range",
          *(f"{avg(delta+f(change, 0), days, all_ticks):.9f}" for f in (np.minimum, np.maximum)))
    later = np.array([bool(r.next_row) for r in ticks])
    fast = np.array([r.fast for r in ticks])
    for label, z in (("later", later), ("terminal", ~later), ("short", fast),
                     ("long_or_terminal", ~fast), ("bracket", bracket), ("edge", ~bracket),
                     ("focal_click", recent), ("no_focal_click", ~recent), ("cue", cue == 1),
                     ("other", cue == 0)):
        if z.any():
            print("subset", name, label, "dates n y conditional contribution",
                  len(set(days[z])), z.sum(), y[z].sum(), f"{avg(delta, days, z):.9f}",
                  f"{avg(z*delta, days, all_ticks):.9f}")
    if name == "test":
        gains = [delta[days == d].mean() for d in sorted(set(days))]
        draws = np.random.default_rng(740).choice(gains, (10000, len(gains))).mean(axis=1)
        print("omissions", *(f"{np.delete(gains, k).mean():.9f}" for k in range(len(gains))))
        print("date bootstrap", np.quantile(draws, (.025, .975)))
    if name in ("test", "may"):
        for d in sorted(set(days)):
            candidates = np.flatnonzero(days == d)
            j = candidates[delta[candidates].argmin()]
            r = ticks[j]
            print("miss", name, d, r.last.rec, r.last.row, r.t, r.next_row, r.cue, r.y,
                  expit(eta["base"][j]), expit(eta["full"][j]), delta[j])
    for label, i in (("worst", delta.argmin()), ("best", delta.argmax())):
        r = ticks[i]
        print(label, name, r.last.rec, r.last.row, r.t, r.next_row, r.cue, r.y,
              expit(eta["base"][i]), expit(eta["full"][i]), delta[i])
    if details:
        for j, r in enumerate(ticks):
            print("row", name, r.last.tag, r.last.rec, r.last.row, r.t, r.next_row,
                  r.y, r.cue, r.delay, r.stale, int(r.bracket), int(r.fast), int(recent[j]),
                  *(f"{eta[k][j]:.12f}" for k in ("base", "full")), f"{delta[j]:.12f}")


def omit_train(tr, test, may):
    rows, tx = tr + test + may, len(tr)
    x = design(rows)
    y = np.array([r.y for r in rows])
    d = np.array([r.day for r in rows])
    for tag in DEV:
        keep = (np.arange(len(d)) < tx) & (d != tag[:3])

        def value(key):
            eta = x[key] @ fit(x[key][keep], y[keep])
            return np.logaddexp(0, (1-2*y)*eta)

        gain = value("base") - value("full")
        print("omit", tag, "later 140 143", avg(gain, d, np.isin(d, [t[:3] for t in TEST])),
              *(gain[d == tag_may].mean() for tag_may in MAY))


def main(root, details):
    data = read(root)
    bad = disputes(data[0])
    print("disputed", sorted(Counter(c.tag for c in bad).items()))
    tr, test, may = (clocks(data, tags) for tags in (DEV, TEST, MAY))
    assert all(len({(r.last.tag, r.t, r.last.rec if r.day in MAY else "") for r in a})
               == len(a) for a in (tr, test, may))
    b = train(tr)
    score("test", test, b, details)
    score("may", may, b, details)
    for name, tags, offset, remove in (
        ("offset", TEST, S//10, set()), ("alternate", ALT, 0, set()),
        ("clean", TEST, 0, bad), ("may_clean", MAY, 0, bad), ("may_offset", MAY, S//10, set())
    ):
        score(name, clocks(data, tags, offset, remove), b, details)
    expanded = disputes({**data[0], **extra_sheets(root, data[0])})
    print("all screens", sorted(Counter(c.tag for c in expanded).items()))
    may_clean = clocks(data, MAY, bad=expanded)
    score("may_all", may_clean, b, details)
    b2 = train(clocks(data, DEV, bad=expanded))
    score("refit", clocks(data, TEST, bad=expanded), b2, details)
    score("may_refit", may_clean, b2, details)
    omit_train(tr, test, may)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    main(args.data, args.details)
