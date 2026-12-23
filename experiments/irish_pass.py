"""Read the ObSERVE publication figures and replay the Irish pass."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from pypdf import PdfReader


HUE = dict(blue=138, green=85, navy=170, orange=21, pink=233, red=0, teal=118, yellow=42)
PINS = {
    'observe': '3f0944af6c2bf022e7c150c094f53e8e3f2dd8cfb81896369c2b4347202085f2',
    'iwc': '6e8e813c8cbbd3e97afb110a34a92cdc5ec1d4e3b42300251843abb46d6606a8',
}


def images(root):
    panels = []
    for doc, pages, key in [('observe', [48, 157], '/Image492'), ('iwc', [5], '/Im3')]:
        path = root/(doc+'.pdf')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[doc]
        book = PdfReader(path)
        streams = [book.pages[n-1]['/Resources']['/XObject'][key].get_data() for n in pages]
        assert len(set(streams)) == 1
        print('panel', doc, pages, hashlib.sha256(streams[0]).hexdigest())
        panels.append(Image.open(BytesIO(streams[0])))
    return panels


def read(image, tolerance=8, saturation=80):
    h, s, v = np.moveaxis(np.asarray(image.convert('HSV'), dtype=int), -1, 0)
    out = {}
    for color, center in HUE.items():
        mask = (abs((h-center+128) % 256-128) <= tolerance) & (s >= saturation) & (v >= 75)
        points = defaultdict(list)
        count = Counter()
        for x in range(69, 1331):
            t = (x-69)*1200/1262
            y = np.flatnonzero(mask[61:428, x])
            if len(y) < 3 or np.ptp(y) > 18:
                count['rejected'] += 1
                continue
            points[int(t//15)].append((t, np.median(y)*180/366))
            count['columns'] += 1
        obs = {}
        for j, data in points.items():
            if len(data) >= 4:
                t, y = np.median(data, axis=0)
                if 10 <= y <= 170:
                    obs[j] = (t, y)
        out[color] = obs
        print('track', color, count['columns'], len(points), len(obs))
    return out


def predict(data, t):
    x, y = np.array(data).T
    # Fit cot(angle) = constant + rate * time.
    c = 1/np.tan(np.radians(y))
    slope = (x-x.mean()) @ (c-c.mean()) / ((x-x.mean()) @ (x-x.mean()))
    return np.degrees(np.arctan2(1, c.mean()+slope*(t-x.mean())))


def crowded(tracks, b, j):
    return any(c != b and j in track and abs(track[j][1]-tracks[b][j][1]) < 5
               for c, track in tracks.items())


@dataclass
class Trial:
    b: str
    a: str
    j: int
    geom: float
    last: float
    own: float
    move: float
    time: float
    actual: float
    close: bool

    def errors(self):
        x = self.geom + .5*self.own
        v = [self.geom, self.last, x, x+self.move, x-self.move, x+.25*self.own]
        return abs(np.array(v)-self.actual)


def trials(tracks, exact_time=False, checks=None):
    for j in range(8, 78):
        history, residual, now, audit = {}, {}, {}, Counter()
        for c, obs in tracks.items():
            if j not in obs:
                audit['absent'] += 1
                continue
            data = [obs[i] for i in range(j-8, j) if i in obs]
            if len(data) < 4 or data[-1][0]-data[0][0] < 45:
                audit['history'] += 1
                continue
            if crowded(tracks, c, j):
                audit['crowd'] += 1
                continue
            history[c] = data
            t, now[c] = obs[j]
            residual[c] = np.clip(now[c]-predict(data, t), -4, 4)
        for b in now:
            options = [(abs(now[b]-now[a]), a) for a in now if abs(now[b]-now[a]) >= 15]
            if not options:
                audit['alone'] += 1
                continue
            _, a = min(options)
            target = tracks[b].get(j+2)
            center = 15*(j+2.5)
            t = target[0] if exact_time and target else center
            g = predict(history[b], t)
            audit['scored' if target else 'unresolved'] += 1
            yield Trial(b, a, j, g, now[b], residual[b], .25*residual[a],
                        *(target or (np.nan, np.nan)), bool(target and crowded(tracks, b, j+2)))
        assert sum(audit.values()) == len(tracks)
        if checks is not None:
            checks.update(audit)


def summary(name, events, details=False):
    ok = [r for r in events if np.isfinite(r.actual)]
    missing = sum(abs(r.move) for r in events if not np.isfinite(r.actual))
    if not ok:
        print(name, 'empty', len(events))
        return
    err = np.array([r.errors() for r in ok])
    gain = err[:, 2]-err[:, 3]
    print('result', name, len(events), len(ok), *np.round(err.mean(0), 6),
          'gain', round(gain.mean(), 7), 'bounds',
          *np.round((gain.sum()+np.array([-missing, missing]))/len(events), 6))
    if not details:
        return
    for r in events:
        print('issue', r.b, r.a, r.j, *np.round([r.geom, r.last, r.own, r.move,
              r.time, r.actual], 6), int(r.close))
    rng = np.random.default_rng(431)
    control = np.zeros(999)
    for field in ('b', 'block'):
        labels = np.array([r.b if field == 'b' else r.j//20 for r in ok])
        for v in np.unique(labels):
            ids = labels == v
            print(field, v, sum(ids), *np.round(err[ids, 2:4].mean(0), 5),
                  round(gain[ids].mean(), 6), 'without', round(gain[~ids].mean(), 6))
            if field == 'b':
                delta = np.array([r.move for r in ok])[ids]
                base = np.array([r.geom+.5*r.own-r.actual for r in ok])[ids]
                null = [np.sum(abs(base)-abs(base+np.roll(delta, s))) for s in range(len(delta))]
                ix = rng.integers(1, len(delta), size=999) if len(delta)>1 else np.zeros(999, int)
                control += np.array(null)[ix]
    print('rotate', np.quantile(control/len(ok), [0, .5, .95, 1]),
          (1+sum(control >= gain.sum()-1e-12))/1000)
    for i in (gain.argmin(), gain.argmax()):
        print('example', ok[i].b, ok[i].a, ok[i].j, *np.round(err[i], 6))


if __name__ == '__main__':
    report, journal = images(Path(sys.argv[1]))
    checks = Counter()
    tracks = read(report)
    events = list(trials(tracks, checks=checks))
    print('coverage', dict(checks))
    summary('primary', events, True)
