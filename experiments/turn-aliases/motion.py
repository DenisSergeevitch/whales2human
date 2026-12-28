"""Ideal tag pair. SI units, right-handed axes, z positive up."""

import numpy as np
from scipy.spatial.transform import Rotation

G = 9.81
C = np.cos(np.radians(-38.0))
S = np.sin(np.radians(-38.0))
FIELD = np.array([C, 0.0, S])
UP = np.array([0.0, 0.0, 1.0])
FORWARD = np.array([1.0, 0.0, 0.0])
K = 40 / 51


def lobe(t, center, width):
    x = (np.asarray(t) - center) / width
    return np.where(abs(x) < 0.5, np.cos(np.pi * x)**2, 0.0)


def pulse(t):
    return (lobe(t, 2, 0.8) - lobe(t, 4, 0.8)
            + K * (lobe(t, 4.7, 0.6) - lobe(t, 1.3, 0.6)))


def twist(a):
    """Small root, a is the negative y component of the acceleration."""
    return 2 * np.arctan(a / (G * C + np.sqrt((G * C)**2 - (S*S - C*C) * a*a)))


def check_root(a):
    """Independent monotonic solution of the original force equation."""
    lo = np.full_like(a, -0.1)
    hi = np.full_like(a, 0.1)
    for _ in range(52):
        u = (lo + hi) / 2
        low = G * C * np.sin(u) < a * (S*S + C*C * np.cos(u))
        lo, hi = np.where(low, u, lo), np.where(low, hi, u)
    return (lo + hi) / 2


def bounds(amplitude):
    """Upper bounds over the continuum, including transitions between lobes."""
    peak = float(twist(amplitude))
    a_dot = np.pi * amplitude * max(1 / 0.8, K / 0.6)
    floor = S*S + C*C * np.cos(peak)
    x_bound = G * abs(S*C) * (1 - np.cos(peak)) / floor
    # derivative of the force equation with respect to twist
    u_dot = a_dot / (G * C * (C*C + S*S * np.cos(peak)))
    x_dot = G * abs(S*C) * np.sin(peak) * u_dot / floor**2
    speed_lo = 1.5 - 4 * x_bound
    y_speed = 0.4 * amplitude  # bounds the largest partial signed area
    speed_hi = np.hypot(1.5 + 4 * x_bound, y_speed)
    return {
        "speed_low": speed_lo, "speed_high": speed_hi,
        "axis_gap_deg": 3.3 + np.degrees(peak + np.arctan(y_speed / speed_lo)),
        "accel": np.hypot(x_bound, amplitude),
        "jerk": np.hypot(a_dot, x_dot),
        "rate_deg_s": 3.3 * np.pi / 2 + np.degrees(u_dot),
    }


def simulate(amplitude=0.20):
    """Check readings and integrated motion, supplementing the analytic proof."""
    from scipy.integrate import cumulative_trapezoid

    t = np.arange(6001) / 1000
    nominal = np.radians(3.3) * (lobe(t, 2, 2) - lobe(t, 4, 2))
    u = twist(amplitude * pulse(t))
    assert np.max(abs(u - check_root(amplitude * pulse(t)))) < 1e-13
    force = G / (S*S + C*C * np.cos(u))
    readings, states, rates, gyro = [], [], [], []
    for sign in (1, -1):
        turn = Rotation.from_rotvec((nominal + sign * u)[:, None] * FIELD)
        # This is the physical acceleration from the prescribed trajectory.
        a = np.zeros((len(t), 3))
        a[:, 0] = G * S * C * (1 - np.cos(u)) / (S*S + C*C * np.cos(u))
        a[:, 1] = -sign * amplitude * pulse(t)
        v = cumulative_trapezoid(a, t, axis=0, initial=0) + 1.5 * FORWARD
        position = cumulative_trapezoid(v, t, axis=0, initial=0)
        f = turn.inv().apply(a + G * UP)
        m = turn.inv().apply(FIELD)
        readings.append(np.column_stack([position[:, 2], f, m]))
        states.append((position, v))
        rates.append(np.degrees((turn[2000].inv() * turn[4000]).magnitude()) / 2)
        # With constant body field, finite increments also lie on its axis.
        inc = (turn[:-1].inv() * turn[1:]).as_rotvec()
        gyro.append(inc[:, 0] * 1000)
        reconstructed = m[:-1] * (inc[:, 0] / m[:-1, 0])[:, None]
        assert np.max(abs(inc - reconstructed)) < 1e-12
        assert np.max(abs(np.linalg.norm(f, axis=1) - force)) < 1e-12
    error = np.max(abs(readings[0] - readings[1]))
    assert error < 1e-12
    assert np.max(abs(np.linalg.norm(states[0][1], axis=1)
                      - np.linalg.norm(states[1][1], axis=1))) < 1e-12
    for x, y in zip(*states):
        assert np.max(abs(x[t >= 5] - y[t >= 5])) < 1e-10
    assert min(rates) < 3.7 < max(rates)
    assert min(abs(3.7 - x) for x in rates) > 2 * 0.42 / C
    assert np.max(abs(gyro[0] - gyro[1])) > 0.01
    b = bounds(amplitude)
    assert 1 < b["speed_low"] <= b["speed_high"] < 2 and b["axis_gap_deg"] < 10
    assert b["accel"] < 0.21 and b["jerk"] < 1 and b["rate_deg_s"] < 12
    print("Ideal net rates (deg/s)", *(f"{r:.6f}" for r in rates), "vs 3.700000")
    print("Continuous bounds", *(f"{k}={v:.6f}" for k, v in b.items()))
    print("Equal ideal readings and speeds at 6001 samples. End states agree.")
    print("The forward gyro separates the motions and recovers every increment.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    simulate()
