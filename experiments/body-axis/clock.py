"""Sensor index sensitivity with fixed trajectory and physical clock."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent


def check(mat, idx, head, pitch):
    # Reconstruct angles from published turned axes as in tools/s06.py.
    assert mat['fs'] == 10 and 0 <= idx.min() <= idx.max() < 368510
    assert np.array_equal(mat['head'][idx], head)
    assert np.array_equal(mat['pitch'][idx], pitch)
    a, m = mat['Aw'][idx], mat['Mw'][idx]
    p = np.arcsin(a[:,0]/np.linalg.norm(a, axis=1))
    roll = np.arctan2(a[:,1], a[:,2])
    x, y, z = m.T
    h = np.arctan2(z*np.sin(roll)-y*np.cos(roll),
                   x*np.cos(p)-(y*np.sin(roll)+z*np.cos(roll))*np.sin(p))
    assert np.isfinite([p,h]).all()
    return np.max(np.abs(p-pitch)), np.max(np.abs(np.angle(np.exp(1j*(h-head)))))


def turn_span(mat, idx):
    # Post-result diagnostic following tools/s06.py turn_of.
    def unit(v):
        return v / np.linalg.norm(v, axis=1, keepdims=True)
    def frame(a, m):
        x = unit(mat[a][idx])
        y = unit(np.cross(x, unit(mat[m][idx])))
        return np.stack((x,y,np.cross(x,y)), axis=-1)
    rot = frame('Aw','Mw') @ frame('A','M').transpose(0,2,1)
    traces = np.einsum('ijk,ljk->il', rot, rot)
    return np.degrees(np.arccos(np.clip((traces.min()-1)/2, -1, 1)))


def run(root, axis):
    sample, positives = axis['M']['selected'](root)
    base = np.array([round(a[0]/100) for a,b in sample.marks if a[1] in positives])
    mat = loadmat(root/'sw15_090aprh10.mat', squeeze_me=True)
    ref = axis['load'](root)
    assert np.max(abs(np.linalg.norm(ref[0]-[5,0,0], axis=1)-ref[1])) <= 1.60
    phase = np.deg2rad(np.arange(3600)/10)[:,None]
    for shift in (-10,-1,0,1,10):
        r, target, head, pitch, labels = axis['load'](root, shift)
        assert all(np.array_equal(ref[k], x) for k,x in ((0,r),(1,target),(4,labels)))
        dp, dh = check(mat, base+shift, head, pitch)
        for sign in (-1,1):
            v = np.stack((np.cos(head+phase)*np.cos(pitch), np.sin(head+phase)*np.cos(pitch),
                          np.broadcast_to(sign*np.sin(pitch), (len(phase),len(head)))), axis=-1)
            e = abs(np.linalg.norm(r - 5*v, axis=-1) - target)
            assert np.allclose(e, axis['errors'](r,target,head,pitch,sign), rtol=0, atol=1e-10)
            dropped = [e[:,labels!=label].max(axis=1).min() for label in set(labels)]
            yield dict(shift_samples=shift, sign=sign, marks=len(labels),
                       turn_span_deg=f'{turn_span(mat,base+shift):.6f}', pitch_delta_rad=f'{dp:.4g}', head_delta_rad=f'{dh:.4g}',
                       best_max_m=f'{e.max(axis=1).min():.6f}',
                       max_inside=int((e<=1.605).sum(axis=1).max()),
                       omissions=len(dropped), omit_best_m=f'{min(dropped):.6f}',
                       omit_pass=sum(x<=1.605 for x in dropped))


if __name__ == '__main__':
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'axis.py'
    rows = list(run(Path(sys.argv[1]),runpy.run_path(str(helper))))
    with (HERE/'clock.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
