"""Follows the clicks of one whale by shape, side and loudness. The next click is the first moment that the network takes for a click of this whale; if several lie within the deaf time, the one it is surest of. No rhythm enters: the network is never told how long ago the last click was."""
import csv
from pathlib import Path

import numpy as np

import net
from four import series
from scene import WINDOW, Scene, middle_like, shape

LIMIT = 1.                              # the network must be this sure (a chance of 73%)
NEAR = 58                               # samples of 96 kHz: the place of a click is looked for within 0.6 ms


def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def day(r):
    return f"{r['station']} {r['date']}"


def ready(folder, r):
    """Sound of a listed series, the clicks of its middle third and what is usual for this whale; None if the middle has less than 12 clicks."""
    start = float(r["start_s"]) - int(r["first_sample"]) / 16000
    s, a, b = series(Path(folder) / f"{r['id']}.wav", start, start + float(r["end_s"]) - float(r["start_s"]), float(r["middle_gap_ms"]) / 1000)
    middle = [k for k, _, _ in s.first(a, b)]
    if len(middle) < 12:
        return None
    s.listen(middle)
    return s, middle, middle_like(s, middle)


class Reader:
    def __init__(self, s, own, nets, limit=LIMIT):
        """own: what is usual for this whale; nets: the networks that may read this day, their mean counts."""
        self.s, self.own, self.nets, self.limit = s, own, nets, limit

    def look(self, places, start=0.):
        """Candidates after the last click, their numbers and how sure the networks are of each."""
        q = Scene(self.s, places, self.own, start)
        c = q.candidates() if q.ok else []
        X = np.array([q.numbers(i) for i in c], np.float32)
        return np.array(c, int) + (q.a if q.ok else 0), X, np.mean([net.run(n, X) for n in self.nets], 0) if len(c) else np.zeros(0)

    def next(self, places, start=0.):
        at, _, z = self.look(places, start)
        ok = np.flatnonzero(z >= self.limit)
        if not len(ok):
            return None
        near = ok[at[ok] - at[ok[0]] < self.s.deaf]
        return self.place(places, int(at[near[np.argmax(z[near])]]))

    def place(self, places, k):
        """Where exactly the click stands: within 0.6 ms of k, the moment at which its shape is most like the last five. Without this the mean shapes of clicks would blur."""
        a, _, like = self.s.compare(shape(self.s, places[-5:]), k - NEAR, k + NEAR + 1)
        return a + int(np.argmax(like)) if len(like) else k

    def follow(self, places, most=2000):
        places = list(places)
        while len(places) < most and places[-1] + int(WINDOW * self.s.rate) + 800 < self.s.n and (k := self.next(places)) is not None:
            places.append(k)
        return places

    def silent(self, places):
        """No click of this whale for 1 s after the last one, looked at in four windows."""
        return places[-1] + int(1.12 * self.s.rate) < self.s.n and all(self.next(places, i * WINDOW) is None for i in range(4))
