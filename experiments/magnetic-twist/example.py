"""Two interpretations of identical sensor endpoints, no data required."""
from math import radians
import numpy as np
from scipy.spatial.transform import Rotation

m = np.array([0.,0.,1.])
vertical = np.array([.8,0.,-.6])
reference = Rotation.from_euler("z",np.array([0.,4.,0.,5.])[:,None],degrees=True)
a = reference.apply(vertical)


def state(offsets):
    # Frame matrices map an inertial vector into tag coordinates.
    frames = reference * Rotation.from_euler("z",offsets[:,None],degrees=True)
    v = frames.apply(vertical)
    force = a-v
    assert np.allclose(frames.apply(m),m)
    assert np.allclose(v+force,a)
    angles = [np.degrees((frames[i].inv()*frames[i+1]).magnitude()) for i in (0,2)]
    print(f"angles {angles[0]:.4f} {angles[1]:.4f}")
    return np.linalg.norm(force,axis=1), np.sum(v*force,axis=1)


if __name__=="__main__":
    change = np.array([-.5,.5,.5,-.5])
    plus,minus = state(change),state(-change)
    assert np.allclose(plus,minus)
    assert np.allclose(plus[0],1.6*np.sin(radians(.25)))
    print("both worlds, every endpoint")
    print(f"force {plus[0][0]:.8f} g, vertical {plus[1][0]:.8f} g")
