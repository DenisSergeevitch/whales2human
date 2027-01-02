"""Generate paired, fully artificial four-channel records and separate answer keys."""
import numpy as np


FS = 48_000
DURATION = 2.4
RECEIVERS = np.array([[0, 0, 20], [0.7, 0, 20], [0, 0.7, 20], [0, 0, 20.7]])
STATIONS = np.array([[-36, 16, 24], [36, -16, 24]], dtype=float)
THIRD = np.array([10, 38, 28], dtype=float)
CASES = ("quiet", "reply", "decoy", "echo", "busy", "shared", "late", "busy_null")

offset = np.arange(-15, 16)
PULSE = np.cos(2 * np.pi * 9000 * offset / FS) * np.exp(-0.5 * (offset / 3)**2)


def scene(seed: int, case: str):
    """Return audio[channel, sample] and a JSON-compatible key on channel 0."""
    if case not in CASES:
        raise ValueError(f"Unknown scene {case!r}")
    rng = np.random.Generator(np.random.PCG64(seed))
    # Draw all times before branching so changing the case preserves the pairing.
    a = rng.integers(9600, 11521)
    b = a + rng.integers(40800, 55201)
    c = b + rng.integers(1200, 1921)
    gaps = rng.integers(2160, 3121, size=(3, 3))
    audio = rng.standard_normal((4, int(FS * DURATION)))
    busy = case in ("busy", "busy_null")
    audio *= 0.018 if busy else 0.006
    key = dict(calls=[], missing=[], echoes=[])

    def path(origin, times, strength):
        distances = np.linalg.norm(RECEIVERS - origin, axis=1)
        arrivals = times + np.rint(distances[:, None] * FS / 1500).astype(int)
        for channel, events, distance in zip(audio, arrivals, distances):
            for center in events:
                channel[center - 15:center + 16] += (strength / distance) * PULSE
        return arrivals[0].tolist()

    def call(source, position, start, row, strength, reply=False):
        times = start + np.r_[0, gaps[row].cumsum()]
        direct = path(position, times, strength)
        key["calls"].append(dict(source=source, clicks=direct, reply=reply))
        if case == "echo" or busy:
            image = position * [1, 1, -1]
            key["echoes"].extend(path(image, times, -0.70 * strength))

    call(0, STATIONS[0], a, 0, 8)
    if case in ("reply", "decoy", "shared", "busy"):
        # Different histories, same samples for reply, decoy and shared.
        source = 2 if case == "decoy" else 1
        call(source, STATIONS[1], b, 1, 8, reply=case in ("reply", "busy"))
    if case == "late":
        call(2, THIRD, a + 79680, 2, 30)
    if busy:
        call(2, THIRD, c, 2, 5)
        # Use the same planned outage even if the B group is never emitted.
        delay = np.linalg.norm(RECEIVERS[0] - STATIONS[1]) * FS / 1500
        second = int(b + gaps[1, 0] + np.rint(delay))
        lo, hi = second - 240, second + 240
        audio[:, lo:hi] = 0.0
        key["missing"].append([lo, hi])
    return audio, key
