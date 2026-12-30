"""Synthetic check. A weak middle on B, two witnesses and an independently movable D mark."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint
from pulse import FS, Marks, detect, lander
from run import paired, third


def train(seed, shift, middle=28, direction=(.305, -.855, .419)):
    x = np.random.default_rng(seed).standard_normal((4, 14*FS)).astype("f4")
    axis = np.array(direction) / np.linalg.norm(direction)
    # Physical delays on the smaller array, independent of the detector normalization.
    tau = -FS*.385/(2*np.sqrt(2)*1468) * (np.sign(lander.VERT) @ axis)
    times = np.arange(5)*11200 + 9*FS + shift
    times[2] += 320
    grid = np.arange(-32, 33)
    dt = grid[None, :] - tau[:, None]
    pulse = np.exp(-.5*(dt/2.6)**2) * np.cos(2*np.pi*dt*3240/FS)
    for t, amp in zip(times, (28, 28, middle, 28, 28)):
        x[:, t+grid] += amp*pulse
    return x / 128


def main():
    waves = dict(A=train(345, -3133), B=train(99, 0, 4.85), C=train(36, 2412))
    gaps = [g for _, rows in paired("test", waves) for g in rows]
    assert [g["keep"] for g in gaps] == [1, 0]
    g = gaps[0]
    assert g["witness"] == "A" and g["target"] == "B"
    assert g["at_q"] == 166723 and g["below"] == g["q"] == 1
    assert not any(g[k] for k in ("half", "linear", "mirror", "reverse"))
    d = detect(train(66, 1700, direction=(-.8, .1, -.5)))

    def evaluate(marks):
        # The projection and the waveform score are intentionally unavailable here.
        blind = {k: g[k] for k in ("date", "target", "p", "a", "b", "n")}
        row, = [r for _, rows in third("test", marks, [blind]) for r in rows]
        return row

    assert evaluate(d)["r"] == 166723
    d.t[2] -= 640
    assert evaluate(d)["r"] == 166083  # D can disagree without losing its match
    assert evaluate(Marks(*(np.delete(a, 2, 0) for a in d)))["state"] == "zero"
    # Two equally good flank sets must not be broken by looking at a middle.
    j = np.argsort(np.r_[d.t, d.t+500])
    doubled = Marks(np.r_[d.t, d.t+500][j], np.vstack([d.u]*2)[j], np.vstack([d.v]*2)[j])
    assert evaluate(doubled)["state"] == "ambiguous"
    print("Synthetic transfer, direction, duplicate, disagreement and abstention OK")

    # A known point, then a tetrahedron with pairwise feasible but jointly impossible times.
    xyz = np.array([[0., 0., -5.], [300., 0., -20.], [0., 400., -15.], [-100., -200., -50.]])
    ranges = np.linalg.norm(xyz - [235., 200., -45.], axis=1)
    delays = ranges-ranges[0]
    assert joint.solutions(xyz, delays)[1] >= 1
    assert joint.approximate(xyz, delays)[0] < 1e-5
    xyz = np.vstack([np.zeros(3), np.eye(3)])
    delays = np.array([0., -.9, -.9, -.9])
    i, j = np.triu_indices(4, 1)
    assert np.all(abs(delays[i]-delays[j]) < np.linalg.norm(xyz[i]-xyz[j], axis=1))
    assert joint.solutions(xyz, delays) == (0, 0)
    print("Synthetic common source and contradictory times OK")


if __name__ == "__main__":
    main()
