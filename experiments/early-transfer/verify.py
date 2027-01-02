"""Recount decisions, check censored predictions and locate the 50 ms edge."""
from pathlib import Path
import runpy
import sys
import numpy as np
import soundfile as sf

audio = runpy.run_path(str(Path(__file__).with_name("audio.py")))
s, m, D = audio["s"], audio["m"], audio["D"]


def check(calls, width):
    key = lambda h: (h.t[0], h.line)
    issued, _ = m["select"](calls, width, s["READER"])
    direct = []
    for y in calls:
        if len(y.t) > 1 and (y.t[1]-y.t[0])*1000 <= 150:
            continue
        a = max((h for h in calls if h.file == y.file and key(h) < key(y)), key=key, default=None)
        if not a or a.role == y.role or len(a.t) < 2:
            continue
        if not y.t[0]-5 <= a.t[0] < y.t[0] <= a.t[1]:
            continue
        ends = [i for i in range(1, min(5, len(a.t))) if 1000*(a.t[i]-y.t[0]) < width]
        if ends and all((a.t[i]-a.t[i-1])*1000 >= 15 for i in ends):
            direct.append((a, y))
    assert len(issued) == len(set(direct)) == len(direct)
    assert set(direct) == {(r[0], r[1]) for r in issued}
    for r in issued:
        a, y, lag, x, g = r
        cutoff = y.t[0]+D(".15")
        cropped = [h._replace(t=tuple(t for t in h.t if t <= cutoff)) for h in calls
                   if h.file == y.file and h.t[0] <= cutoff]
        replay, _ = m["select"](cropped, width, s["READER"])
        pair, = [q for q in replay if q[1].line == y.line]
        assert pair[0].line == a.line and pair[2:] == r[2:]
        pred, _, measured, mid = s["predict"](r, width)
        np.testing.assert_array_equal(pred, s["predict"](pair, width)[0])
        for gap, flags in [(g, measured), (lag+D(width)/2000, mid)]:
            label, = [lab for lo, hi, lab in s["regions"]() if lo < float(gap) < hi]
            assert flags == [int(k == label) for k in m["LABELS"]]
    return issued


def positions(data, t):
    start = round(t*60000)-120
    v = np.abs(np.diff(data[start-1:start+240]))
    pos = [v.argmax(), *[np.flatnonzero(v >= v.max()/d)[0] for d in (2, 4)]]
    return np.array(pos)+start


def main(root):
    data = s["panels"](root)
    for w in (50, 125):
        for tag, calls in data.items():
            verified = check(calls, w)
            print("verified", tag, w, len(verified))
    rows = check(data["140b"], 125)
    print("clip A Y | ms from 50: sheet max half quarter | shift A2 Y1 | can cross, clipped")
    flexible = narrow = saturated = 0
    for a, y, *_ in rows:
        path = root/"S04"/(a.file+".flac")
        assert audio["sha256"](path.read_bytes()).hexdigest()+"  S04/"+path.name in (
            s["HERE"].parent/"may-audio.sha256").read_text().splitlines()
        signal, fs = sf.read(path)
        u, v = a.t[1], y.t[0]
        p, q = positions(signal, u), positions(signal, v)
        margin = 1000*(u-v)-50
        estimates = (p-q-3000)/60
        shifts = [p[0]/60-1000*float(u), q[0]/60-1000*float(v)]
        cross = margin-4 < 0 <= margin+4
        clip = any(audio["peak"](signal, t)[2] for t in a.t[:2]+y.t[:2])
        flexible += cross
        narrow += margin < 0
        saturated += margin < 0 and clip
        print(a.file, a.line, y.line, *(f"{v:.5f}" for v in [margin, *estimates, *shifts]),
              int(cross), int(clip))
    print("can cross, narrow, narrow clipped", flexible, narrow, saturated)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
