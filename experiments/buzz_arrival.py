"""T-300. Check receiver evidence and the motion screen separately on two dates."""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat, whosmat

SHA = {
    "calves.pdf": "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf",
    "s19.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "sw16_115aprh10.mat": "e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_133bprh13.mat": "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
}


def clock(rows):
    """Cross-view timing witnesses, never labels for a feeding buzz."""
    def gaps(row):
        return np.array([float(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))])

    def stream(tag):
        return [r for r in rows if r["REC"].startswith("sw"+tag)]

    print("April coda rows 115a/b", len(stream("115a")), len(stream("115b")))
    pairs = []
    for a in stream("133a"):
        for b in stream("133b"):
            if a["nClicks"] == b["nClicks"] and int(a["nClicks"]) >= 4:
                if np.max(abs(gaps(a)-gaps(b))) < .002:
                    pairs.append((float(a["TsTo"]), float(b["TsTo"])))
    assert len(pairs) == len(set(x for x, _ in pairs)) == len(set(y for _, y in pairs)) == 9
    diffs = np.array([x-y for x, y in pairs])
    print("May witnesses", len(pairs), "offset range", np.round([min(diffs), max(diffs)], 4))
    assert np.all(abs(diffs-109) < .5)


def seconds(x):
    # Fig. 1, ticks at 0 and 6 hours, in PDF points.
    return (x-217.894)*21600/305.8


def align(line, zero, scale, track):
    fs, p = track
    t, depth = np.array([(seconds(item[-1].x), (item[-1].y-zero)*scale)
                         for item in line["items"]]).T
    early = t < t.max()/2
    def read(k):
        return p[np.rint((t+k)*fs).astype(int)]
    errors = np.array([np.mean(abs(read(k)-depth)[early]) for k in range(3501)])
    offset = errors.argmin()
    raw = read(offset)
    alt = min(errors[abs(np.arange(3501)-offset) > 60])
    later = np.mean(abs(raw-depth)[~early])
    calibrated = np.polyval(np.polyfit(depth[early], raw[early], 1), depth)
    print("Hz, offset, early/alternative/late/calibrated late MAE", fs, offset,
          np.round([errors[offset], alt, later, np.mean(abs(raw-calibrated)[~early])], 3))
    assert alt > errors[offset] and later < 5
    return int(offset), int(np.floor(t.max()+offset))


def blue(color):
    return color is not None and color[2] > .9 and color[0] < .5


def april(fig, zoom, offset, other_length, *, spans=False):
    # Fig. 1c first and last coloured paths, including the calf's red search clicks.
    # Fig. 3m–p zero tick, last labelled tick and its seconds. The drawings and
    # path indices refer only to the pinned article and PyMuPDF version.
    panels = [(400, 399, 121.878, 184.998, 100), (381, 394, 220.880, 289.841, 1000),
              (366, 390, 319.884, 405.253, 2000), (389, 382, 418.886, 503.256, 600)]
    marks, ends = [], []
    for dive, (first, last, x0, x1, span) in enumerate(panels, 1):
        start = seconds(fig[first]["rect"].x0)
        end = seconds(fig[last]["rect"].x1)
        def dots(top, colored):
            result = []
            for q in zoom:
                r, fill = q["rect"], q["fill"]
                x, y = (r.x0+r.x1)/2, (r.y0+r.y1)/2
                if top < y < top+57 and x0-.1 < x < x0+87 and fill and r.width < 3:
                    if blue(fill) or (not colored and fill in [(0, 0, 0), (1, 0, 0)]):
                        result.append((x-x0)*span/(x1-x0))
            return np.sort(result)
        angle, level = dots(529, True), dots(590, True)
        full = dots(590, False)
        assert abs(full[0]) < .1 and abs(full[-1]+start-end) < 1
        for cluster in np.split(level, np.flatnonzero(np.diff(level) > 2)+1):
            if len(cluster):
                assert np.any((angle >= cluster[0]-2) & (angle <= cluster[-1]+2))
                marks.append(start+offset+cluster[0])
                ends.append(start+offset+cluster[-1])
                print("April dive, first/last dot (file s), dots", dive,
                      np.round(start+offset+cluster[[0, -1]], 2), len(cluster))
    assert len(marks) == 6
    marks = np.array(marks)
    print("April span, 115b duration, maximum fitting any offset",
          round(np.ptp(marks), 1), other_length,
          max(np.sum((marks >= t) & (marks <= t+other_length)) for t in marks))
    return (marks, np.array(ends)) if spans else marks


def may(fig, adult, origin, calf_window):
    circles = [q for q in fig if len(q["items"]) == 4 and q["width"]
               and abs(q["width"]-.229) < .001 and q["rect"].y0 > 260]
    assert len(circles) == 119
    strips = [(seconds(q["rect"].x0), seconds(q["rect"].x1)) for q in fig[:139]
              if blue(q["color"])]
    assert len(strips) == 2
    fs, p = adult
    for shift in (0., .229):
        t, d = np.array([(seconds((r.x0+r.x1)/2+shift)+origin,
                          ((r.y0+r.y1)/2+shift-270.185)*800/48.415)
                         for r in (c["rect"] for c in circles)]).T
        mae = np.mean(abs(np.interp(t*fs, np.arange(len(p)), p)-d))
        a, b = calf_window
        marks = np.sort(t-109)
        marks = marks[(marks >= a) & (marks <= b)]
        dist = np.array([min(max(lo+a-x, x-hi-a, 0) for lo, hi in strips) for x in marks])
        print("May shift (pt), adult MAE, in record, overlapping, within 20 s, nearest (s)",
              shift, round(mae, 3), len(marks), sum(dist == 0), sum(dist <= 20), round(dist.min(), 1))
        print("May coincident marks, strips (calf file s)", np.round(marks[dist == 0], 2),
              np.round(np.array(strips)+a, 2))
        yield marks, marks[dist == 0]


def screen(name, track, window, marks, coincident=()):
    fs, p = track
    first, end = window

    def count(times, detail=False):
        counts = np.zeros(6, dtype=int)  # outside, shallow, travel failure, eligible, small, stayed
        for t in np.unique(times).astype(int):
            if t-120 < first or t+60 > end:
                counts[0] += 1
                continue
            i, j, k, m = np.rint(fs*(t+np.array([-120, -60, 0, 60]))).astype(int)
            assert np.isfinite(p[i:m+1]).all()
            prev, last, change = np.diff(p[[i, j, k, m]])
            if p[k] < 100:
                counts[1] += 1
            elif min(abs(prev), abs(last)) < 20 or last*prev <= 0:
                counts[2] += 1
            else:
                extent = np.max(abs(p[k:m+1]-p[k]))
                counts[3:] += [1, abs(change) <= 10, extent <= 10]
                if detail and abs(change) <= 10:
                    print("start/max/end depth, time of maximum",
                          np.round([p[k], p[k:m+1].max(), p[m], p[k:m+1].argmax()/fs], 3))
                if detail:
                    print("eligible t, changes, extent, slowing", t,
                          np.round([prev, last, change, extent], 2), abs(last) < abs(prev))
        return counts

    def decisions(times, phase=0):
        return np.ceil((times+120-phase)/60)*60 + phase

    print(name, "outside/shallow/travel/eligible/small/stayed")
    for t in decisions(np.asarray(coincident)).astype(int):
        levels = p[np.rint((t+np.array([-120, -60, 0, 60]))*fs).astype(int)]
        print("coincidence decision and depths", t, np.round(levels, 2))
    print("all", count(np.arange(0, end+1, 60)))
    for shift in (0, -300, 300, -20, 20):
        shifted = marks+shift
        shifted = shifted[(shifted >= first) & (shifted <= end)]
        print("shift", shift, count(decisions(shifted), shift == 0))
    phases = np.array([count(decisions(marks, h)) for h in range(60)])
    print("all phases, overlapping decisions", phases.sum(0))
    print("phase min/max", phases.min(0), phases.max(0), "phases with an event", sum(phases[:, 4] > 0))


def main(folder):
    tracks = {}
    for name, digest in SHA.items():
        path = folder/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Check " + name)
        if name.endswith(".mat"):
            assert {k for k, _, _ in whosmat(path)} == set("p M A fs Aw Mw pitch roll head".split())
            m = loadmat(path, variable_names=["p", "fs"])
            tracks[name[5:9]] = m["fs"].item(), m["p"].ravel()
    with (folder/"s19.csv").open() as f:
        clock(list(csv.DictReader(f)))
    with pymupdf.open(folder/"calves.pdf") as pdf:
        fig = pdf[3].get_drawings()
        ca = align(fig[332], 200.497, 800/48.415, tracks["115a"])
        cj = align(fig[13], 61.794, 400/53.794, tracks["133b"])
        adult = align(fig[476], 270.185, 800/48.415, tracks["133a"])
        fs, p = tracks["115b"]
        marks = april(fig, pdf[5].get_drawings(), ca[0], len(p)/fs)
        screen("April received", tracks["115a"], ca, marks)
        for key, (marks, match) in zip(("literal", "corrected"), may(fig, tracks["133a"], adult[0], cj)):
            screen("May source only " + key, tracks["133b"], cj, marks, match)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
