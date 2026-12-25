"""T-300. Revisit 2019 minute forecasts with 3S3 Appendix B depth vertices."""
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf

from . import buzz_level as level
from . import buzz_slowing as slowing
from .buzz_turn import Trial

PLOTS = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
EARLY = {"182a": 94, "182b": 110, "186a": 132, "186b": 148}
PANELS = {"241a": [184], "241b": [197], "244a": [220, 222], "245a": [232],
          "255b": [300], "255c": [313], "255d": [320], "259b": [333, 335]}


def panel(page):
    paths = page.get_cdrawings()
    # Match the depth panel's grey gridlines to the printed tick values.
    grid = [e["rect"] for e in paths if len(e["items"]) == 1
            and .85 < (e.get("color") or [0])[0] < .90 and 390 < e["rect"][1] < 545]
    xs = sorted(x for x, y, r, b in grid if r == x and b-y > 140)
    ys = sorted(y for x, y, r, b in grid if b == y and r-x > 200)
    labels = page.get_text("words")
    times = [w[4].split(":") for w in labels if ":" in w[4] and w[1] > 660]
    meters = [int(w[4]) for w in labels if w[2] < 59 and 383 < w[1] < 544 and w[4].isdigit()]
    sec = [3600*int(h) + 60*int(m) for h, m in times]
    if page.number+1 in EARLY.values():
        sec = [-3600*float(w[4]) for w in labels if w[0] > 58 and 660 < w[1] < 689]
        assert np.all(np.diff(sec) == 1800)
    else:
        assert np.all(np.diff(sec) == 900)
    assert meters[0] == 0
    tx, dy = np.polyfit(xs, sec, 1), np.polyfit(ys, meters, 1)
    assert max(abs(np.polyval(tx, xs)-sec)) < .15 and max(abs(np.polyval(dy, ys)-meters)) < .1

    def vertices(color, minimum):
        traces = [e["items"] for e in paths if e.get("color") == color
                  and 390 < e["rect"][1] < 552 and len(e["items"]) >= minimum]
        return np.array([pt for trace in traces for pt in [trace[0][1], *(i[2] for i in trace)]])

    black = vertices((0., 0., 0.), 100)
    pink = vertices((1., 0., 1.), 2)
    assert np.all(np.diff(black[:, 0]) >= 0)
    # Coincident abscissas use the first observation, black before magenta.
    for points in (np.vstack([black, pink]), black):
        x, idx = np.unique(points[:, 0], return_index=True)
        yield np.polyval(tx, x), np.polyval(dy, points[idx, 1])


def zero(who):
    end = "07-01T22:18" if who.startswith("182") else "07-06T04:12"
    return datetime.fromisoformat(f"2017-{end}+00:00").timestamp()


def align(series, track, who):
    x, y = series[0]
    t, d = track[:2]
    t = t/1000-zero(who)
    half = (x[-1]+x[0])/2
    required = max(60, .8*(half-x[0])/60)

    def errors(first):
        obs = t
        j = np.searchsorted(x, obs).clip(1, len(x)-1)
        j -= obs-x[j-1] <= x[j]-obs
        ok = np.isfinite(d) & (abs(obs-x[j]) <= 3) & ((obs <= half) == first)
        return abs(d[ok]-y[j[ok]])

    before, after = errors(True), errors(False)
    print(who, "clock check", len(before), len(after),
          [np.round(np.percentile(e, [50, 90]), 3) for e in (before, after) if len(e)])
    if (len(before) >= required and len(after) >= 30 and
            all(np.median(e) <= 5 and np.percentile(e, 90) <= 15 for e in (before, after))):
        return series
    raise ValueError("Initial clock failed. Check alignment separately before scoring.")


def early_panels(path, tracks):
    slowing.check(path, PLOTS)
    curves = {}
    with pymupdf.open(path) as doc:
        for who, page in EARLY.items():
            pair = align(list(panel(doc[page-1])), tracks[who], who)
            if pair:
                curves[who] = [(page, pair)]
    return curves


def timing(tracks, who, row):
    t, _, _, _, rows, _ = tracks[who]
    # Both panels of 244a show the second calendar day of that deployment.
    if who in EARLY:
        return t[row-rows[0]]/1000 - zero(who)
    day = t[0]//86_400_000 + (who == "244a")
    return t[row-rows[0]]/1000 - 86400*day


def validate(series, track, day):
    x, y = series
    t, d = track[:2]
    t = t/1000-day*86400
    j = np.searchsorted(x, t).clip(1, len(x)-1)
    j -= (t-x[j-1] <= x[j]-t)
    ok = np.isfinite(d) & (abs(t-x[j]) <= 3)
    if not ok.any():
        return 0, np.nan, np.nan
    return ok.sum(), *np.percentile(abs(d[ok]-y[j[ok]]), [50, 90])


def load(path, tracks):
    slowing.check(path, PLOTS)
    curves = defaultdict(list)
    peer = {a: b for left, right in level.TEST for a, b in [(left, right), (right, left)]}
    with pymupdf.open(path) as doc:
        for who, pages in PANELS.items():
            day = tracks[who][0][0]//86_400_000 + (who == "244a")
            for no in pages:
                series = list(panel(doc[no-1]))
                n, median, high = validate(series[0], tracks[who], day)
                other = validate(series[0], tracks[peer.get(who, "255b")], day)
                print("check", who, no, n, round(median, 3), round(high, 3),
                      "decoy n/median", other[0], round(other[1], 3))
                if who == "255d":
                    x, y = series[0]
                    print("d last >20 m and end UTC seconds", x[y > 20].max(), x[-1])
                elif n >= 30 and median <= 5 and high <= 15:
                    curves[who].append((no, series))
    return curves


def measure(x, y, t, gap, row):
    # Last vertex at or before each boundary. Also require data through t+60.
    if x[0] > t-240 or x[-1] < t+60:
        return "outside"
    a, b, c, d, e, f, g, h, i = np.searchsorted(
        x, t + np.array([-240, -195, -180, -120, -60, -15, 0, 45, 60]), side="right")-1
    stop = i+1 if x[i] == t+60 else i+2
    if np.diff(x[a:stop]).max() > gap:
        return "gap"
    prev, last = y[e]-y[d], y[g]-y[e]
    sign = np.sign(last)
    if y[g] < 100 or min(abs(prev), abs(last)) < 20 or prev*sign <= 0:
        return "depth or travel"
    if sign*(y[g]-y[f]) < 3 or max(sign*(y[f:g+1]-y[g])) > 2:
        return "slowing or turning"
    path = sign*(y[g:i+1]-y[g])
    r = Trial(row.B, int(row.b_row), y[g], prev, last, y[g]-y[f], path[-1],
              path.max()-path[-1], sign*(y[h]-y[i]), x[g+path.argmax()]-t)
    pre = y[c]-y[a]
    ok = pre*sign >= 20 and sign*(y[c]-y[b]) >= 3 and max(sign*(y[b:c+1]-y[c])) <= 2
    fraction = abs(r.recent/r.last)
    extra = [fraction, sign*(y[c]-y[b])/10, sign*pre/100]
    return r, abs((y[c]-y[b])/pre) if ok else None, fraction, extra


def analyze(tracks, frames, curves, gap, black, offset, details):
    print("gap, black only, graph shift", gap, black, offset)
    groups, flags = defaultdict(list), defaultdict(list)
    totals = Counter()
    eligible = []
    for who, cases in frames.groupby("B"):
        counts = Counter()
        for row in cases.itertuples():
            t = timing(tracks, who, row.b_row) - offset
            result = "outside" if who in curves else "no panel"
            for page, versions in curves.get(who, []):
                result = measure(*versions[black], t, gap, row)
                if result != "outside":
                    break
            if isinstance(result, str):
                counts[result] += 1
                continue
            r, prior, now, extra = result
            # A's four completed flags before the cue precede the depth gap.
            eligible.append(dict(row._asdict(), y=r.turn(), older=row.both[-2], own=row.own+extra,
                                 both=row.both+extra, pre=prior is not None,
                                 peak=r.peak_s, back=r.back, finish=r.finish))
            counts["eligible"] += 1
            counts["marks"] += row.z
            counts["turns"] += r.turn()
            counts["marked turns"] += r.turn()*row.z
            counts["20m"] += r.turn(20)
            counts["no finish gate"] += r.turn(final=False)
            net = int(np.sign(row.last)*row.delta <= -10)
            counts["net"] += net
            counts["both"] += net*r.turn()
            counts["small"] += row.y
            counts["small and turn"] += row.y*r.turn()
            if details or r.turn():
                print("case", page, row.cue_row, row.z, row.delta, r.line(), prior, now)
            if prior is not None:
                groups[row.pair].append(result[:3])
                flags[row.pair].append(row.z)
                counts["pre"] += 1
                counts["pre turns"] += r.turn()
        print(who, len(cases), dict(counts))
        totals.update(counts)
    print("all", dict(totals))
    for pair, rows in groups.items():
        print("date", pair)
        slowing.compare(rows, flags[pair])
    return pd.DataFrame(eligible)


def split(data, prior, own_only):
    if own_only:
        data = data.assign(both=data.own)
    use = data[data.pre] if prior else data
    modern = use[use.pair.isin(["241", "244", "255", "259"])]
    early = use[~use.index.isin(modern.index)]
    for name, part in modern.groupby("pair"):
        yield modern[modern.pair != name], part
    yield modern, early


def predict(data, prior, details=False, own_only=False):
    parts = [level.forecast(train, test) for train, test in split(data, prior, own_only)]
    for label, out in (("2019", pd.concat(parts[:-1])), ("2017", parts[-1])):
        print("test", label, "prior", prior, "own only", own_only)
        for name, g in out.groupby("pair"):
            level.summary(name, g)
            level.summary("drop "+name, out[out.pair != name])
        level.summary("score", out)
        level.rotate(out)
        # After seeing the answer, set z=y. The resulting log loss is
        # no larger than for either possible label or no update.
        best = out.base + level.WEIGHT*(out.y-out.q)
        bound = np.logaddexp(0, best)-best*out.y
        print("hindsight bound", round(level.weights(out) @ bound, 8),
              "own misses", ((out.B_only >= .5) != out.y).sum())
        if own_only:
            print("earlier activity, events and opportunities")
            print(out.groupby(["z", out.older > 0]).y.agg(["sum", "size"]))

            def loss(value):
                v = out.base + level.WEIGHT*(value-out.q)
                return np.logaddexp(0, v) - v*out.y
            rate = out.groupby(["B", "hour"]).z.transform("mean")
            checks = [loss(out.older), (1-rate)*loss(0)+rate*loss(1), loss(rate)]
            for key, g in [*out.groupby("pair"), ("all", out)]:
                print("activity", key, *(round(level.weights(g) @ val.loc[g.index], 8)
                                         for val in checks))
        if details:
            print(out.to_csv(index=False), end="")


def inputs(path, folder):
    tracks = level.load(folder/"Supplementary_data.Rdata", True, level.TEST+[("255d",)])
    curves = load(path, tracks)
    frames = level.cases(tracks, level.TEST)
    assert len(frames) == 1726
    early = level.load(folder/"Manuscript_mtab_etab.Rd", False)
    older = level.cases(early, level.TRAIN[1:])
    return (tracks, frames, curves), (early, older, early_panels(path, early))


if __name__ == "__main__":
    modern, early = inputs(*map(Path, sys.argv[1:3]))
    details = "--cases" in sys.argv
    for gap in (3, 6.1):
        for black, offset in [(False, 0), (True, 0), (False, -3), (False, 3)]:
            recent = analyze(*modern, gap, black, offset, details)
            # Forecast comparison uses dense combined or coarse black only.
            if offset or (gap, black) not in [(3, False), (6.1, True)]:
                continue
            older = analyze(*early, gap, black, offset, details)
            whole = pd.concat([recent, older], ignore_index=True)
            for prior in (False, True):
                predict(whole, prior, details)
                predict(whole, prior, details, True)
