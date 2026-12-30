"""Look for a pulse at a given time and direction. Do not use channel 4 to pick a peak."""
import numpy as np

from links import FS, band, energy, lander


def background(e):
    return np.median(e.reshape(-1, FS)[:, ::8], axis=1)


class Probe:
    def __init__(self, x, origin):
        self.raw = x
        self.origin = origin
        self.y = np.stack([band(channel, lander.SOS) for channel in x])
        self.noise = background(energy(self.y[:3], 8) / 3)
        self.e = energy(self.y, 8)
        self.gate = 15 * background(self.e)

    def below(self, q):
        j = q - self.origin + np.arange(-64, 65)
        return int(np.all(self.e[j] <= self.gate[j // FS]))

    def score(self, pred, v):
        center = pred - self.origin
        lag = -FS * (lander.VERT @ v) / lander.C
        whole = np.floor(lag).astype(int)
        frac = (lag - whole)[:, None]
        j = center + whole[:, None] + np.arange(-76, 84)
        ch = np.arange(4)[:, None]
        sound = self.y[ch, j]*(1-frac) + self.y[ch, j+1]*frac
        beam = sound[:3].sum(axis=0)
        power = np.convolve(beam[8:-16]**2, np.ones(8)/24, "valid")
        # Search centers -64 through +64. Each uses [center-4, center+4).
        assert len(power) == 129
        k = int(power.argmax())
        t = center - 64 + k
        noise = self.noise[center // FS]
        ratio = power[k] / noise if noise > 0 else 0
        z = np.vstack((sound[:, k:k+32], beam[k:k+32]))
        norms = np.linalg.norm(z, axis=1)
        unit = z / np.where(norms > 0, norms, 1)[:, None]
        corr = unit @ unit.T
        low = min(corr[0, 1], corr[0, 2], corr[1, 2])
        held = corr[3, 4]
        clip = np.max(np.abs(self.raw[:, t-32:t+32])) >= 0.999
        hit = ratio >= 4 and low >= .35 and held >= .50 and not clip
        return int(hit), k-64, round(ratio, 4), round(low, 5), round(held, 5), int(clip)
