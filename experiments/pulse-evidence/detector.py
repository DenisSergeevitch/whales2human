"""Two-stage detector for the specified synthetic grid. No truth or case IDs."""
from dataclasses import dataclass
from math import dist
import numpy as np
from scipy.signal import fftconvolve

J = np.arange(8)
T = np.arange(-48, 49)
A = np.sqrt(1920.)
B = .68*A
START = J*38400
ROWS = np.arange(8)
D = np.array([4]*4+[12]*4)


def basis(t):
    w = 2*np.pi*(18000+12000*J/7)/96000
    s = w[:, None]*t
    return np.stack([np.cos(s), np.sin(s)], -1)*np.exp(-.5*(t/9)**2)[..., None]


EARLY = basis(T)
LATE = EARLY+.8*basis(T-D[:, None])
QE, QL = [np.linalg.qr(b)[0] for b in (EARLY, LATE)]
RECEIVERS = [(0, 0, 0), (.6, 0, 0), (0, 0, -.6), (0, 10, 0)]
GRID = np.array([[[round(64*dist((10+.12*j, (i-3.5)/2, 0), r))
                   for j in J] for r in RECEIVERS] for i in ROWS])
IMAGE = np.array([[round(64*dist((10+.12*j, (i-3.5)/2, 130), r))
                   for j in J] for i in ROWS for r in (RECEIVERS[0], RECEIVERS[3])]).reshape(8, 2, 8)


def scale(x, shape):
    if x.shape != shape or not np.isfinite(x).all():
        raise ValueError("invalid input")
    # One in eight samples, independent within channel. Never pool witnesses.
    power = np.median(x[..., ::8]**2, axis=-1, keepdims=True)
    return x/np.where(power > 0, np.sqrt(power), 1.)


def energy(x, q):
    return np.linalg.norm(np.einsum('...jt,jtk->...jk', x, q), axis=-1)


def echo(direct):
    coeff = np.einsum('...jt,jkt->...jk', direct, np.linalg.pinv(EARLY))
    y = np.einsum('...jk,jtk->...jt', coeff, LATE)
    return -B*y/np.maximum(1e-12, np.linalg.norm(y, axis=-1, keepdims=True))


def anchor(x):
    # Fold the eight early searches, allowing about ten samples of row spread.
    score = np.zeros(96000)
    for j in J:
        t = 48000+START[j]+GRID[3, 0, j]
        z = x[t-48:t+96000+48]
        score += sum(fftconvolve(z, v[::-1], 'valid')[:96000]**2 for v in QE[j].T)
    return 48000+int(score.argmax())


def search(x, centre, offsets, q, subtraction=None):
    shifts = np.asarray(offsets)[:, None]
    pos = centre+shifts
    sample = x[pos[..., None]+T]
    if subtraction is not None:
        location, pulse = subtraction
        delta = pos[..., None]+T-location[:, None]
        sample -= np.where(abs(delta) <= 48,
                           pulse[J[:, None], np.clip(delta+48, 0, 96)], 0.)
    scores = energy(sample, q)
    k = scores.argmax(axis=0)
    return pos[k, J], scores[k, J]


def values(xs):
    return tuple(int(t) for t in xs)


@dataclass(frozen=True)
class Reference:
    onset: int
    row: int
    early: tuple
    late: tuple
    early_ok: tuple
    late_ok: tuple
    raw_ok: tuple
    raw_late: tuple


def first(channels):
    """Commit this output before the witness is available."""
    x = scale(channels, (3, 480000))
    peak = anchor(x[0])
    starts = np.arange(max(48000, peak-18), min(144000, peak+19))
    rows, starts = np.repeat(np.arange(4), len(starts)), np.tile(starts, 4)
    centres = starts[:, None, None]+START+GRID[rows, :3]
    pieces = x[np.arange(3)[:, None, None], centres[..., None]+T]
    direct = pieces.mean(axis=1)
    score = 3*(2*A*energy(direct, QE)-A*A).sum(axis=1)
    late = starts[:, None]+START+IMAGE[rows, 0]
    est = echo(direct)
    # Compare fixed-norm echo and a second unknown phase component.
    residual = x[0, late[..., None]+T]
    score += (2*(residual*est).sum(axis=-1)-B*B).sum(axis=1)
    total = []
    for offset in (-8, 8):
        y = x[0, late[..., None]+T+offset]-np.roll(est, -offset, axis=-1)
        if offset < 0:
            y[..., :8] = x[0, late[..., None]+T[:8]+offset]
        else:
            y[..., -8:] = x[0, late[..., None]+T[-8:]+offset]
        total.append(score+2*B*energy(y, QL).sum(axis=1))
    side, k = np.unravel_index(np.argmax(total), (2, len(rows)))
    target = late[k]+(-8, 8)[side]
    e, es = search(x[0], centres[k, 0], range(-4, 5), QE)
    l, ls = search(x[0], target, range(-4, 5), QL, (late[k], est[k]))
    raw, rs = search(x[0], target, range(-4, 5), QL)
    return Reference(int(starts[k]), int(rows[k]), values(e), values(l),
                     values(es >= A/2), values(ls >= B/2), values(rs >= B/2), values(raw))


@dataclass(frozen=True)
class Decision:
    call: str
    hits: int
    six: bool
    wide: tuple
    support: tuple


def witness(ref, channel):
    x = scale(channel, (480000,))
    rows = np.array([ref.row, 7-ref.row])
    times = ref.onset+START+GRID[rows, 3]
    early = x[times[..., None]+T]
    k = energy(early, QE).sum(axis=1).argmax()
    centre = ref.onset+START+IMAGE[rows[k], 1]
    peak, strength = search(x, np.asarray(ref.late), range(6, 80), QL,
                            (centre, echo(early[k])))
    # A missing early observation cannot supply an echo model.
    ok = (np.array(ref.early_ok, bool) & np.array(ref.late_ok, bool) &
          (energy(early[k], QE) >= A/2) & (strength >= B/2))
    is_b = peak - ref.late >= 43
    b = int(sum(ok & is_b))
    e = int(sum(ok & ~is_b))
    call = ('complete' if b == 8 else 'partial' if b >= 6 else
            'reject' if e == 8 else 'abstain')
    return Decision(call, b, b >= 6, values(peak), values(ok & is_b))
