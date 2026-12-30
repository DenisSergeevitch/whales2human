"""Recompute the spatial features on selected training and development windows."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # fix worker counts before importing NumPy
import numpy as np
from instrument import synth
from steer import extra


def _best(a, count):
    m = np.lib.stride_tricks.sliding_window_view(np.pad(a, (44,44)),89).max(axis=-1)
    return np.argsort(-np.where(a == m, a, 0.))[:count]


def _one(x, tau):
    # Full double-precision inverse transforms followed by subsampling.
    omega = np.arange(2113)*(2*np.pi/4224)
    d = np.fft.rfft(x.astype(float), n=4224)*np.exp(1j*tau[:,None]*omega)
    z = []
    for f in [1.,1.25,1.5,1.75]:
        y = d*np.exp(-.5*((omega-f)*3.6)**2)
        y[:,[0,-1]] = 0.
        z.append(4*np.fft.ifft(y,n=4224)[:,:4096:4])
    z = np.stack(z)
    energy = np.sum(abs(z)**2, axis=1)
    peak = energy.max(0)
    ids = np.sort(_best(peak,4))
    a = np.stack([z[np.argmax(energy[:,j]),:,j] for j in ids])
    a /= np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1.e-6)
    weight = np.zeros(4)
    slope = np.zeros(4)
    for i in range(1,4):
        aligned = a[i]*a[i-1].conj()
        aligned *= np.conj(aligned.sum())
        weight += abs(aligned)
        slope += abs(aligned)*np.clip(np.angle(aligned),-1.35,1.35)/max(ids[i]-ids[i-1],90)
    slope = np.clip(.8*slope/np.maximum(weight,.05),-.005,.005)
    a *= np.exp(-1j*ids[:,None]*slope)
    vector = a[np.argmax(peak[ids])]
    cov = a.T@a.conj()
    for _ in range(3):
        vector = cov@vector
        vector /= max(np.linalg.norm(vector),1.e-6)
    z *= np.exp(-1j*slope[:,None]*np.arange(1024))
    target = np.full(4,.5)
    cross = target@vector
    # Compare against an explicit 4x4 projection rather than subtracting beams.
    proj = np.eye(4)-np.outer(vector,vector.conj())
    direct = target@z
    rival = vector.conj()@z
    projected = (target@proj)@z/np.sqrt(max(.15,1-abs(cross)**2))
    other = np.sqrt(np.clip(energy-abs(direct)**2,0,None))
    remain = np.sqrt(np.clip(energy-abs(projected)**2-abs(rival)**2,0,None))
    rms = .5*np.sqrt(np.median(energy.reshape(4,64,16).mean(2),axis=1))
    scale = np.maximum(1.e-6,rms[:,None])
    result = [abs(cross), np.linalg.norm(slope), np.max(abs(direct)/scale),
              np.max(abs(rival)/scale)]
    for v in (abs(direct)-.45*other, abs(projected)-.45*remain,
              abs(projected)-.45*abs(rival)):
        scores = []
        for b in np.clip(v/scale,0,None):
            k = b[_best(b,5)]
            scores.append([k[4],k[3],k[2],np.mean(k[:4]),np.mean(k[1:4])])
        result.extend(np.max(scores,axis=0))
    return np.array(result)


if __name__ == '__main__':
    rows = [synth(tag,8,i,angle) for tag in ('N','V')
            for i,angle in [(0,None),(5011,90),(30000,45),(30019,None)]]
    x = np.concatenate([r[0] for r in rows])
    tau = np.repeat([r[1] for r in rows],2,axis=0)
    features = extra(x,tau)
    slow = np.stack([_one(v,t) for v,t in zip(x,tau)])
    assert features.shape == slow.shape == (16,19)
    np.testing.assert_allclose(features,slow,rtol=3.e-5,atol=2.e-5)
    np.testing.assert_allclose(extra(x[::-1],tau[::-1])[::-1],features,rtol=1.e-6,atol=1.e-6)
    assert np.isfinite(extra(x*0,tau)).all()
    print('16 x 19 spatial features matched full transforms and explicit projections')
