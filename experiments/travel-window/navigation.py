"""Read the authenticated navigation arrays for the optional history calculation."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import struct
from points import S, C
from summaries import table, group, scaled


PINS = {
    '950a6348cab0af74e117443d32bb5422ec3a0be277cf73293b1f54c9e481b9ea',
    'fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af',
    '2dad46043da161e7ca2d76a38a968fdb2ebcc236c6213161142ace69b483980d',
    '4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d',
    '71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1',
    'd7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9',
    '403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46',
}
RECORD = struct.Struct('<12d')


def packed(directory,name):
    if (directory/(name+'.f64')).is_file():
        blob = (directory/(name+'.f64')).read_bytes()
    elif (directory/name).is_file():
        import h5py
        import numpy as np
        with h5py.File(directory/name,'r') as h:
            parts = [h[f'recorders/Rec-{s}/track/{axis}'][:] for s in 'ABCD' for axis in 'xyz']
            n = min(map(len,parts))
            blob = np.column_stack([v[:n] for v in parts]).astype('<f8').tobytes()
    else:
        return None
    if sha256(blob).hexdigest() not in PINS:
        return None
    return blob


class Archive:
    def __init__(self,root,directory,panel):
        self.payload = {g[2]:None for g,t,*rest in panel}
        for name in self.payload:
            self.payload[name] = packed(Path(directory),name)
        print('History files screened and present',len(self.payload),sum(bool(b) for b in self.payload.values()))
        self.raw = defaultdict(list)
        for r in table(root,'clicks'):
            if r['is_3of4']!='0' or any(not r['tau_'+s+'_ms'] for s in 'ABCD'):
                continue
            t = Q(r['t_rel_s'])
            arrivals = tuple(t+Q(r['tau_'+s+'_ms'])/1000 for s in 'ABCD')
            self.raw[group(r),r['tid']].append((t,arrivals))

    def histories(self,g,t,buoys,keys):
        blob = self.payload[g[2]]
        if not blob:
            return None
        def at(j,time):
            sec = int(g[3])+round(time)
            assert sec>=0
            values = RECORD.unpack_from(blob,sec*RECORD.size)
            return tuple(scaled(S*Q(str(x))) for x in values[3*j:3*j+3])
        order = [g[-1]]+[s for s in 'ABCD' if s!=g[-1]]
        assert tuple(at('ABCD'.index(s),t) for s in order)==buoys
        out = {}
        for tag in keys:
            rows = sorted(self.raw[g,tag],key=lambda x:x[0])
            selected = [arrivals for start,arrivals in rows if start<t][-7:]
            assert 6<=len(selected)<=7
            out[tag] = [tuple((scaled(C*stamp),at(j,stamp)) for j,stamp in enumerate(times))
                        for times in selected]
        return out
