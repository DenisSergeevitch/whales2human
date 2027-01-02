"""Reconstruct local navigation and two-emission examples. No positions printed."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import struct
import sys
from directions import ceilroot, norm2


CODE = {
    'score.py': '37a902b29d4db1c50b3d9a0389b77afb2663b0ecff7c939511888cbcc1f12090',
    'bound.py': '998466db359618aefa6d9a4fe61f335e1a456dcdc84922a08f1245755104bd10',
    'rays.py': '6889a5bf09f1aecb46a52763aa5c6f4656c0f073ffe79dc9ea7409134af5b33d',
    'sync.py': 'c9b835dc9b1c1e6c45c1bb33850aaac37bc1c462d01e50358360f542d367cebb',
    'clocks.py': 'c62523b1f3a7cb8d8c2fef9d0b83617effd31bb344378ad7d6c942f994509371',
}
PINS = {
    '950a6348cab0af74e117443d32bb5422ec3a0be277cf73293b1f54c9e481b9ea',
    'fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af',
    '2dad46043da161e7ca2d76a38a968fdb2ebcc236c6213161142ace69b483980d',
    '4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d',
    '71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1',
    'd7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9',
    '403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46',
}
ROW = struct.Struct('<12d')


def navigation(folder,name):
    f = folder/(name+'.f64')
    if f.is_file():
        blob = f.read_bytes()
    elif (folder/name).is_file():
        import h5py
        import numpy as np
        with h5py.File(folder/name,'r') as h:
            cols = [h[f'recorders/Rec-{s}/track/{a}'][:] for s in 'ABCD' for a in 'xyz']
            n = min(map(len,cols))
            blob = np.column_stack([v[:n] for v in cols]).astype('<f8').tobytes()
    else:
        return None
    if sha256(blob).hexdigest() not in PINS:
        raise ValueError('Check navigation array version')
    return blob


def sample(blob,sec):
    assert sec>=0
    v = ROW.unpack_from(blob,sec*ROW.size)
    return [(x,y,abs(z)) for x,y,z in zip(v[::3],v[1::3],v[2::3])]


def distance2(x,y):
    return norm2(a-b for a,b in zip(x,y))


def verify(fit,samples,arrivals):
    if not fit:
        return None
    a,t,b,u = fit
    for pos,sent,buoys,times in ((a,t,samples[:4],arrivals[0]),(b,u,samples[4:],arrivals[1])):
        for xyz,obs in zip(buoys,times):
            d2 = distance2(pos,xyz)*10000**2
            assert obs-sent+1000>=0 and (14691*max(0,obs-sent-1000))**2<=d2<=(14691*(obs-sent+1000))**2
    r2 = distance2(a,b)
    assert r2*10**6 > 100*(u-t)**2
    return tuple(lag>=0 and (14691*lag)**2>=r2*10000**2 for lag in (u-t,t-u))


def records(old,folder):
    src = Path(old)/'experiments'/'buoy-pairs'
    for name,pin in CODE.items():
        raw = (src/name).read_bytes().replace(b'\r\n',b'\n')
        if sha256(raw).hexdigest()!=pin:
            raise ValueError('Check T-4006 modules')
    sys.path.insert(0,str(src.resolve()))
    import clocks
    pairs, geometry, counts = clocks.inputs()
    assert (counts['rows'],counts['incomplete'],counts['missing'],len(pairs))==(15301,1786,13,336)
    tables = {name:navigation(Path(folder),name) for name in {p.group[3] for p in pairs}}
    checked = 0
    for key,rows in geometry.items():
        blob = tables.get(key[3])
        if blob:
            for sec,expected in rows:
                assert sample(blob,int(key[4])+int(sec))==[tuple(map(float,expected[s])) for s in 'ABCD']
                checked += 1
    print('Input, incomplete, missing geometry, candidates',counts['rows'],counts['incomplete'],
          counts['missing'],len(pairs))
    print('Navigation files and matched snapshots',sum(bool(v) for v in tables.values()),checked)
    missing = 0
    for p in pairs:
        blob = tables[p.group[3]]
        if not blob:
            missing += 1
            continue
        arrivals = [tuple(row[s] for s in 'ABCD') for row in p.arrivals_us]
        mm = []
        for row in arrivals:
            for j,t in enumerate(row):
                xyz = sample(blob,int(p.group[4])+round(Q(t,10**6)))[j]
                mm.append(tuple(round(v*1000) for v in xyz))
        origin = mm[0]
        mm = [(x-origin[0],y-origin[1],z) for x,y,z in mm]
        stations = [mm[j+4*(b<a)] for j,(a,b) in enumerate(zip(*arrivals))]
        motion = [ceilroot(distance2(x,y)) for x,y in zip(mm[:4],mm[4:])]
        fit = verify(clocks.locations(p,mm),mm,arrivals)
        yield p,stations,motion,arrivals,fit,mm
    print('Missing navigation',missing)
