"""Forecast the last third of frozen T-3412 direct tracks on the two T-3556 dates."""
import os
import runpy
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import soundfile as sf

BASE = runpy.run_path("experiments/ipi-bandlimit/check.py")
RATE = 200000
BAND = (2000., 14000.)


def spacing(est, t, wave):
    indices = np.rint(t*RATE)
    if np.count_nonzero((indices >= 400) & (indices+4400 < len(wave))) < 10:
        return None
    lag, quality, _ = est(t, wave, RATE, BAND)
    if not np.isfinite([lag, quality]).all():
        return None
    return int(round(lag*1000)), quality


def readout(est, times, x, synthetic=None):
    index = np.array_split(np.arange(len(times)), 3)
    centres = [times[ix].mean() for ix in index]
    if synthetic is not None:
        starts = np.rint(times*RATE).astype(int)
        assert starts.min() >= 200 and starts.max()+200 <= len(x)
        pulse = x[starts[:, None]+np.arange(-200, 200)].astype(float)
        pulse = (pulse-pulse.mean(1, keepdims=True))*np.hanning(400)
        frac = (times-times[0])/(times[-1]-times[0])
        offsets = np.rint((4.7+.6*frac)*200 if synthetic else np.full(len(times), 1000)).astype(int)
        # Pack silent cuts on a 30 ms grid. Preserve within-cut alignment and real forecast horizons.
        cuts = np.zeros((len(times), 6000))
        cuts[:, 400:800] = pulse
        for i, d in enumerate(offsets):
            cuts[i, 400+d:800+d] = .8*pulse[i]
        assert np.all(np.any(pulse, axis=1))
        first = np.argmax(np.abs(cuts[:, :800]), axis=1)
        copy = np.argmax(np.abs(cuts[:, 800:]), axis=1)+800
        assert np.array_equal(copy-first, offsets)
        wave = cuts.ravel()
        marks = (np.arange(len(times))*6000+600)/RATE
    else:
        wave, marks = x, times

    before = [spacing(est, marks[ix], wave) for ix in index[:2]]
    if None in before:
        return None
    (a, qa), (b, qb) = before
    u, v, w = centres
    assert u < v < w
    forecast = np.array([(a+b)/2, b+(b-a)*(w-v)/(v-u)])
    last = spacing(est, marks[index[-1]], wave)
    if last is None:
        return None
    target = last[0] if synthetic is None else offsets[index[-1]].mean()*5
    error = np.abs(forecast-target)
    alt = np.abs([(a-target+b-target)*.5, (a*(v-w)+b*(w-u))/(v-u)-target])
    assert np.allclose(alt, error, atol=1e-7, rtol=0)
    deviation = None
    if synthetic is not None:
        truth = np.array([offsets[ix].mean()*5 for ix in index])
        deviation = np.abs([a, b, last[0]] - truth)
        assert np.allclose(deviation[2], abs(last[0]-target))
    return SimpleNamespace(pred=forecast, target=target, error=error, quality=min(qa, qb, last[1]),
                           deviation=deviation)


def analyse(core, path, rows):
    sections = core["parse_harp_blocks"](path)
    tracks = []
    for block in sorted({int(r["block_idx"]) for r in rows}):
        expected = sorted((r for r in rows if int(r["block_idx"]) == block),
                          key=lambda r: int(r["track_idx"]))
        start, stop, utc, rate = sections[block]
        stamp = datetime.fromisoformat(utc).timestamp()
        x, sr = sf.read(path, start=round(start*rate), stop=round(stop*rate), dtype="float32")
        assert x.ndim == 1 and sr == rate == RATE
        t, snr = core["detect_clicks"](x, sr)
        detected = core["find_echo_tracks"](t, snr, len(x)/sr, float(expected[0]["z_h_m"]))
        if [tr["n_pairs"] for tr in detected] != [int(r["n_pairs"]) for r in expected]:
            return []
        for tr in detected:
            times = np.sort(t[tr["di"]])
            assert (np.diff(times) > 0).all()
            hours = set(range(int((stamp+times[0])//3600),
                              int((stamp+max(t[tr["ei"]]))//3600)+1))
            estimates = [readout(core["coherent_ipi"], times, x, k) for k in (None, False, True)]
            tracks.append(SimpleNamespace(block=block, start=times[0], end=times[-1], hours=hours,
                                          measurements=estimates))
        del x
    return tracks


def episodes(tracks):
    groups = []
    for i, track in enumerate(tracks):
        hours, indices = set(track.hours), {i}
        for h, ids in groups[:]:
            if hours & h:
                hours.update(h)
                indices.update(ids)
                groups.remove((h, ids))
        groups.append((hours, indices))
    return [indices for _, indices in groups]


def matches(query, offers):
    q = query.measurements[0]
    # One row per rule, one column per offered track. Query is always first.
    passed = np.abs(q.pred[:, None]-[x.measurements[0].target for x in offers]) <= 150
    decisions = []
    for j, row in enumerate(passed):
        candidates = [k for k in reversed(range(len(offers)))
                      if abs(offers[k].measurements[0].target-q.pred[j]) <= 150]
        assert list(reversed(candidates)) == list(np.flatnonzero(row))
        correct = row[0] and row.sum() == 1
        wrong = not row[0] and row.sum() == 1
        substitute = row[1:].sum() == 1
        assert substitute == (len([k for k in candidates if k != 0]) == 1)
        decisions.append([correct, wrong, not(correct or wrong), substitute])
    return np.array(decisions, int)


def average(values, shape):
    return np.mean(values, axis=0) if values else np.full(shape, np.nan)


def real(tracks, groups, clear):
    losses, choices, reports = [], [], []
    rates = []
    n = issued = 0
    for group in groups:
        eligible = [tracks[i] for i in sorted(group) if tracks[i].measurements[0] is not None
                    and (not clear or tracks[i].measurements[0].quality >= 2)]
        n += len(eligible)
        if not eligible:
            continue
        losses.append(np.mean([tr.measurements[0].error for tr in eligible], axis=0))
        counts = []
        for q in eligible:
            rivals = [r for r in eligible if r is not q and r.block == q.block
                      and min(q.end, r.end)-max(q.start, r.start) >= 10]
            decisions = matches(q, [q]+rivals)
            if rivals:
                choices.append(decisions)
                counts.append(decisions[:, -1])
            else:
                issued += 1
            reports.append(decisions)
        if counts:
            rates.append(np.mean(counts, axis=0))
    if len(groups) == 1 and choices:
        assert np.allclose(rates[0], np.mean(choices, axis=0)[:, -1])
    print("quality", ">=2" if clear else "finite", "measured", n, "rival queries", len(choices))
    assert issued+len(choices) == n
    for j, rule in enumerate(["constant", "line"]):
        all_decisions = sum((r[j] for r in reports), np.zeros(4, int))
        competing = sum((r[j] for r in choices), np.zeros(4, int))
        print(rule, "intact correct wrong abstain", *all_decisions[:3],
              "among rival queries correct wrong abstain substitute", *competing)
    return SimpleNamespace(n=n, r=len(choices), err=average(losses, 2), rate=average(rates, 2))


def print_values(label, values):
    print(label, *(f"{x:.6f}" for x in values))


def sound(folder, review=False):
    print("Timing errors in ms and substitution fractions, constant then line")
    worlds = []
    for core, site, path, rows in BASE["inputs"](folder):
        tracks = analyse(core, path, rows)
        if not tracks:
            print(site, "replay failed")
            continue
        assert len(rows) == len(tracks)
        groups = episodes(tracks)
        dates = sorted({datetime.fromtimestamp(h*3600, tz=core["timezone"].utc).date()
                        for tr in tracks for h in tr.hours})
        assert len(dates) == 1
        print(site, dates[0], "blocks episodes tracks", len({r.block for r in tracks}),
              len(groups), len(tracks))
        tested = []
        for clear in (False, True):
            stat = real(tracks, groups, clear)
            print_values("error", stat.err/1000)
            print_values("substitution", stat.rate)
            tested.append(stat)
        synthetic = []
        for k, label in enumerate(["fixed", "moving"], 1):
            averages, deviations, retained = [], [], 0
            for group in groups:
                good = [tracks[i].measurements[k] for i in sorted(group)
                        if tracks[i].measurements[k] is not None]
                if good:
                    retained += len(good)
                    averages.append(np.mean([v.error for v in good], axis=0))
                    deviations.append(np.mean([v.deviation for v in good], axis=0))
            avg = average(averages, 2)
            print(label, "measured", retained, "of", len(tracks))
            print_values("control error", avg/1000)
            if review:
                print_values("posthoc third readout MAE in ms", average(deviations, 3)/1000)
            synthetic.append((retained/len(tracks), avg))
        worlds.append((site, tested, synthetic))

    print("31M and 32M have no verified encounter intervals")
    if len(worlds) < 2:
        print("insufficient dates")
        return
    held = []
    for site, test, _ in worlds:
        other = np.mean([s[0].err for key, s, _ in worlds if key != site], axis=0)
        choose = int(other[1] < other[0])
        held.append(test[0].err[choose]/1000)
        print(site, "other-day rule", ["constant", "line"][choose], "error", f"{held[-1]:.6f}")
    print("held mean error", f"{np.mean(held):.6f}")
    print("No Site M episodes entered. Full and M-overlap-excluded groups coincide.")
    ok = True
    for j, label in enumerate(["finite", "quality >=2"]):
        cells = [s[j] for _, s, _ in worlds]
        err, rate = [np.mean([getattr(s, key) for s in cells], axis=0) for key in ("err", "rate")]
        print_values(label+" equal-day errors", err/1000)
        print_values(label+" equal-day substitution", rate)
        if j == 0:
            ok &= all(s.n >= 5 and s.r >= 5 and s.err[0] < s.err[1] and s.rate[0] <= s.rate[1]
                      for s in cells) and err[0] < err[1] and rate[0] <= rate[1]
    for j, label in enumerate(["fixed", "moving"]):
        controls = [s[j] for _, _, s in worlds]
        avg = np.mean([e for _, e in controls], axis=0)
        print_values(label+" equal-day errors", avg/1000)
        ok &= min(c for c, _ in controls) >= .90 and ((avg[0] <= avg[1]) if not j else avg[0] > avg[1])
    print("joint advantage", "passes" if ok else "withheld")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("use assertions")
    sound(Path(sys.argv[1]), sys.argv[2:] == ["--review"])
