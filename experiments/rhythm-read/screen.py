"""Waveform scores and raw slot reader. No simulation labels enter either step."""
import numpy as np

M = 4080
T = np.arange(620, 851)
D = np.array([[560, 1280, 2160], [1040, 1920, 2640],
              [672, 1440, 2272], [928, 1760, 2528]])
POS = T[:, None, None] + D[::2]
U = np.arange(-7, 8)
P = np.exp(-.5 * (U / 3.5)**2) * np.cos(2*np.pi*3400*U/16000 + .012*U**2)


def graph():
    """Connect all positions that can trade pulses, reflections included."""
    root = np.arange(M)
    for left, right in zip(D[::2], D[1::2]):
        for a, b in zip(left, right):
            for w in range(595, 897):
                root[root == root[w+b]] = root[w+a]
    _, idx, sizes = np.unique(root, return_inverse=True, return_counts=True)
    for left, right in zip(D[::2], D[1::2]):
        w = np.arange(595, 897)[:, None]
        assert np.array_equal(idx[w+left], idx[w+right])
    return idx, sizes[idx]


KEY, SIZE = graph()
# A fixed trial uses 45 distinct components in each positive form.
BLOCKS = KEY[POS[..., None] + U].reshape(len(T), 2, -1)
assert (np.diff(np.sort(BLOCKS, axis=-1), axis=-1) > 0).all()
DEN = np.sqrt((P**2 / SIZE[POS[..., None] + U]).sum(axis=(-1, -2)))


def corr(x):
    """Output at n-7 is the signed template response centered at n."""
    return np.stack([np.correlate(row, P, 'valid') for row in x])


def score(windows):
    """Return three scores per window, plus a tentative raw label or -1.

    Vectorize the reader on every window. The caller publishes a label
    only if the Anchored screen passes its independently fixed cutoff.
    """
    assert windows.ndim == 3 and windows.shape[1:] == (4, 4096)
    y = windows.astype(np.float64)
    x = sum(y[:, k, k:k+M] for k in range(4)) / 2
    rms = np.sqrt(np.mean(x[:, :512]**2, axis=1))
    assert np.isfinite(y).all() and (rms > 0).all()
    total = np.stack([np.bincount(KEY, weights=row)[KEY] for row in x])

    # Sum squared component responses over three 16-sample slots.
    z = (total / np.sqrt(SIZE))**2
    energy = np.lib.stride_tricks.sliding_window_view(z, 16, axis=1)
    base = energy[:, POS-8].sum(axis=-1).sum(axis=-1).max(axis=(1, 2)) / rms**2

    # Restrict the maximum of the two-family scan to the top three starts.
    inside = corr(total / SIZE)[:, POS-7].sum(axis=-1) / DEN
    best = inside.max(axis=-1) / rms[:, None]
    raw = corr(x)
    ends = raw[:, T-7] + raw[:, T+3200-7]
    top = np.sort(np.argsort(-ends, kind="stable")[:, :3], axis=1)
    row = np.arange(len(y))[:, None]
    gate = best[row, top].max(axis=1)
    scores = np.column_stack((base, best.max(axis=1), gate))
    assert np.isfinite(scores).all()

    # Each slot can choose among four labels. Preserve disagreement.
    starts = T[top, None, None]
    votes = raw[row[:, :, None, None], starts + D - 7]
    strength = ends[row, top] + votes.max(axis=2).sum(axis=2)
    labels = votes.argmax(axis=2)[row[:, 0], strength.argmax(axis=1)]
    label = np.where((labels == labels[:, :1]).all(axis=1), labels[:, 0], -1)
    return scores, label
