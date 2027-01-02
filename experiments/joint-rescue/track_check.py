"""Small independent checks on the Track features and decision arithmetic."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import track
from instrument import synth
import numpy as np
from itertools import product


def recalc(wave, tau):
    # Complex128 FFT, explicit peak selection, sliding windows and exhaustive sums.
    f = np.fft.rfft(wave.astype(float))
    hz = np.arange(2049)*16000/4096
    f *= np.clip(np.minimum(hz-1600, 5400-hz)/750, 0, 1)
    z = np.fft.ifft(f, n=4096).T
    power = (abs(z)**2).sum(1)
    z /= np.sqrt(np.median(power.reshape(-1, 64).mean(1)))
    order = np.argsort(-power)
    centers = sorted([t for t in order
                      if power[t] >= power[max(0,t-177):t+178].max()][:4])
    windows = np.pad(z, [(124, 124), (0, 0)], mode='edge')
    bins = np.lib.stride_tricks.sliding_window_view(windows, 13, axis=0)
    q = np.stack([bins[t:t+237] for t in centers])
    refs = q[:, 118]
    nu = np.angle((refs[:, :, :-1].conj()*refs[:, :, 1:]).sum((1, 2)))
    rot = np.exp(2j*np.median(nu.clip(.95,1.8))*tau)
    unit = refs.conj()/np.linalg.norm(refs, axis=(1, 2))[:, None, None]
    d = (q * unit[:, None]).sum((2, 3))
    c = (q * unit[:, None] * rot[None, None, :, None]).sum((2, 3))
    c[:, 107:130] = d[:, 107:130] = 0
    tracks, local = [], []
    for a in [c.real, abs(c), abs(c)-.65*abs(d), abs(d)]:
        scores = []
        for u, v in product(range(-87, 88), range(-7, 8)):
            vals = sorted(a[i, 118+u+v*i] for i in range(4))
            scores.append([sum(vals), sum(vals[:3]), sum(vals[1:])])
        tracks.extend(np.max(scores, axis=0))
        peaks = sorted(max(row) for row in a)
        local.extend(peaks + [sum(peaks)/4])
    return tracks + local


if __name__ == '__main__':
    for tag in 'NV':
        for k in [30000, 30001, 30017]:
            x, tau, _ = synth(tag, 8, k)
            ref = np.array([recalc(row, tau) for row in x])
            a = track.extra(x, np.stack([tau]*2))
            np.testing.assert_allclose(a, ref, rtol=0, atol=1e-4)
    print('12 strict windows matched independent correlation and track calculation.')

    # This digest comes from the original simulator. Check both the default and explicit
    # zero offsets, including non-mixture modes and original angle cases.
    from hashlib import sha256
    for explicit in [False, True]:
        h = sha256()
        for tag in ['N', 'V', 'P', 'D2']:
            for mode in range(9):
                for i in [0, 1, 16, 17, 104, 999]:
                    for angle in ([None, 90, 45] if mode in (4, 8) else [None]):
                        shift = [0]*5 if explicit and mode in (4, 8) else None
                        for z in synth(tag, mode, i, angle, rival_offsets=shift):
                            h.update(z.tobytes())
        if h.hexdigest() != 'b71a2519269bb06bebfcd8f7e340e73d5dd562c5932b1288cd52d7a433c10ba2':
            raise ValueError(f'Simulator mismatch, explicit={explicit}: {h.hexdigest()}')
    print('312 original scenarios matched the reference with default and zero shifts.')
    for bad in [[0]*6, [0]*4, [0, 0, 0, 0, 61], [-61, 0, 0, 0, 0], [.5]*5, [False]*5]:
        try:
            synth('N', 8, 1, rival_offsets=bad)
        except ValueError:
            continue
        raise AssertionError('Invalid offsets accepted')
    print('Six invalid offset lists rejected.')
