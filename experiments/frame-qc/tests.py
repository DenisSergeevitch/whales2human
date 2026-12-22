"""Small synthetic checks, including the unidentifiable two-world example."""
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.spatial.transform import Rotation

a = run_path(str(Path(__file__).with_name('audit.py')))
S, C, inject = (a[name] for name in ('scores', 'mapping', 'inject'))
t = np.broadcast_to([[0., 0., 1.], [25., 0., -12.]], (1, 40, 2, 3)).copy()
R = Rotation.from_euler('xyz', [32, 51, -21], degrees=True).as_matrix()
b = t @ R.T
k = np.array([20])
for axis in 'xyz':
    v = inject(t, b, k, np.array([1]), axis, 20, False, {})
    assert np.allclose(v[:, :20], t[:, :20])
    J, P = S(v)
    assert abs(P[0, 10]-20) < 1e-8 and abs(J[0, 10]-20) < 1e-8
    assert (P <= J).all()
    corrected = C(v, b)[0]
    stale = C(v, v @ R.T)[0]
    assert np.allclose(stale, R)
    assert np.allclose(a['angle'](corrected[:, 20:], R), 20)
    # The same stream with fixed conversion can mean a body rotation.
    # With z parallel to gravity, yaw changes neither depth nor acceleration.
    if axis == 'z':
        assert np.allclose(t[..., 0, :], v[..., 0, :], rtol=0, atol=1e-14)
    ramp = inject(t, b, k, np.array([1]), axis, 20, True, {})
    assert S(ramp)[1].max() < 15
    pulse = v.copy()
    pulse[:, 22:] = t[:, 22:]
    assert S(pulse)[0].max() >= 15 and S(pulse)[1].max() < 15
assert S(t)[1].max() < 1e-4
assert not a['frame'](np.array([[1., 0., 0.], [2., 0., 0.]]))[1]
print("PASS: rigid copies, stale map, yaw ambiguity, pulse, ramp, collinearity")
