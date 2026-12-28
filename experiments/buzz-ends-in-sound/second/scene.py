"""What can be said about every moment after a click, given the clicks of the whale before it.

Twenty-three numbers for each candidate moment: shape, side, loudness, the noise around. None of them tells how long ago the last click was, so whatever learns from them cannot expect a rhythm."""
import numpy as np

from four import A, B, direction, unit

NAMES = ("like5 like1 like12 height side05 side1 side2 beam total sharp onset over_noise own_like own_side near_noise angle worse wave whale_wave beam_like own_beam_like rest own_angle").split()
WINDOW = .2785                          # s: a longer gap ends a series
MOST = 40                               # at most this many candidates of each kind


def sums(v, half):
    t = np.r_[0, np.cumsum(v)]
    return t[2 * half:] - t[:-2 * half]


def tops(v, least, apart):
    """Local maxima of v above `least`, `apart` samples from each other, the highest first."""
    out, free = [], np.ones(len(v), bool)
    idx = np.flatnonzero(v >= least)
    for i in idx[np.argsort(v[idx])[::-1]]:
        if free[i]:
            out.append(int(i))
            free[max(0, i - apart):i + apart] = False
            if len(out) >= MOST:
                break
    return out


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-12))


def middle_like(s, m):
    """What is usual for this whale, from the clicks of the middle: likeness of a click to the five before it, how well the four hydrophones add up, likeness of the added wave, angle to its own direction. The weakest tenth, for the angle the median."""
    like = [float((shape(s, m[max(0, i - 5):i]) * unit(s.window(m[i]))).sum()) for i in range(4, len(m))]
    d = s.aim(m[-16:])
    u = direction(d)
    side = [together(s, d, k)[1] for k in m[-24:]]
    w = [unit(added(s, d, k)) for k in m[-30:]]
    one = [float(w[i] @ unit(sum(w[max(0, i - 5):i]))) for i in range(3, len(w))]
    return float(np.quantile(like, .1)), max(5., float(np.quantile(side, .1)) - 1), float(np.quantile(one, .1)), float(np.median([s.judge(k + s.behind, u)[0] for k in m[-24:]]))


def shape(s, places):
    return unit(sum(unit(s.window(k)) for k in places))


def added(s, d, k):
    """The four hydrophones added up for the delays d, around a click."""
    return sum(s.y[c, k - A + d[c]:k + B + d[c]] for c in range(4)).astype(float)


def together(s, d, k):
    """The loudest millisecond near a click: energy that adds up, and how many dB it stands above the rest (0 for noise)."""
    w = np.array([s.y[c, k - 108 + d[c]:k + 144 + d[c]] for c in range(4)], float)
    t = w.sum(0) ** 2 / 4
    r = np.maximum((w * w).sum(0) - t, 0) / 3
    t, r = sums(t, 48), sums(r, 48)
    i = int(np.argmax(t))
    return float(t[i]), float(db(t[i]) - db(r[i]))


class Scene:
    def __init__(self, s, places, own, start=0.):
        """places: the clicks so far. The scene is the 0.2785 s after the last one, or as long a window `start` seconds later."""
        self.s, self.own, last = s, own, places[-5:]
        self.a = places[-1] + max(s.deaf, int(start * s.rate))
        self.b = min(s.n - 700, places[-1] + int((start + WINDOW) * s.rate))
        self.ok = self.b - self.a > 50
        if not self.ok:
            return
        a, b, n = self.a, self.b, self.b - self.a
        _, self.h, self.l5 = s.compare(shape(s, last), a, b)
        self.l1, self.l12 = s.compare(shape(s, places[-1:]), a, b)[2], s.compare(shape(s, places[-12:]), a, b)[2]
        d, pad = s.aim(places), 480
        self.u = direction(d)
        w = np.array([s.y[c, a - pad + d[c]:b + pad + d[c]] for c in range(4)], float)
        one, tot = w.sum(0), (w * w).sum(0)
        tog = one ** 2 / 4
        rest = np.maximum(tot - tog, 0) / 3
        cut = lambda v, half, shift=0: sums(v, half)[pad - half + shift:pad - half + shift + n]
        self.side = [db(cut(tog, half)) - db(cut(rest, half)) for half in (24, 48, 96)]
        self.beam, self.tot, self.rest = cut(tog, 48), cut(tot, 48), cut(rest, 48)
        self.sharp, self.onset = db(self.tot) - db(cut(tot, 432) / 9), db(self.tot) - db(cut(tot, 48, -96))
        self.hm = np.median([s.loud(k) for k in last])
        self.bm = np.median([s.beam_at(d, k)[0] for k in last])
        self.tm = np.median([(s.y[:, k + s.behind - 48:k + s.behind + 48].astype(float) ** 2).sum() for k in last])
        self.over, self.near = float(db(self.bm) - db(np.median(self.beam))), float(db(np.quantile(self.tot, .75)) - db(self.tm))
        tpl = unit(sum(unit(added(s, d, k)) for k in last))
        seg = one[pad - A:pad - A + n + A + B - 1]
        q = np.r_[0, np.cumsum(seg * seg)]
        self.lb = np.correlate(seg, tpl, "valid") / np.sqrt(np.maximum(q[A + B:] - q[:-(A + B)], 1e-12))

    def candidates(self):
        """Moments that are alike, or come from the whale's side, or are simply loud."""
        h, c, t = 2 * db(np.maximum(self.h, 1e-9) / self.hm), db(self.beam / self.bm), db(self.tot / self.tm)
        apart, back, found = self.s.deaf // 2, self.s.behind, set(tops(np.where(self.l5 > .25, h, -99), -14, self.s.deaf // 2))
        found |= {i - back for i in tops(np.where(self.side[1] > 2, c, -99), -11, apart)} | {i - back for i in tops(t, -4, apart)}
        out = []
        for i in sorted(found):
            if 0 <= i < self.b - self.a and (not out or i - out[-1] > 60):
                out.append(i)
        return out

    def numbers(self, i):
        """The numbers of NAMES for the candidate i."""
        best = lambda v: float(v[max(0, i - 36):max(0, i - 36) + 73].max())
        j = min(max(0, i + self.s.behind), len(self.beam) - 1)
        g = max(0, j - 48) + int(np.argmax(self.beam[max(0, j - 48):j + 49]))
        return [best(self.l5), best(self.l1), best(self.l12), float(2 * db(max(best(self.h), 1e-9) / self.hm)), *(float(v[g]) for v in self.side), float(db(self.beam[g] / self.bm)), float(db(self.tot[g] / self.tm)),
                float(self.sharp[g]), float(self.onset[g]), self.over, self.own[0], self.own[1], self.near, *self.s.judge(self.a + g, self.u), best(self.lb), self.own[2], float(db(self.rest[g] / self.bm)), self.own[3]]
