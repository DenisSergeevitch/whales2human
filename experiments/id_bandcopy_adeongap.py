"""Refit the frozen T-1641 reports without audio, preserving all BLE candidates."""
import contextlib
import csv
import hashlib
import io
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
prior = runpy.run_path(str(HERE/'id_bandcopy_adeondays.py'))
other, periods = prior['load_flags']()


def original(name):
    return subprocess.check_output(['git', 'show', prior['BASE']+':experiments/'+name], cwd=HERE)


def flags(name):
    unit, stamp = name.split('.')[:2]
    rec, day = prior['REC'][unit.lower()], stamp[:8]
    status = max((p['day'],p['kind']) for p in periods if p['recorder']==rec and p['day']<=day)[1]
    return int((rec,day) in other), int(status=='flag')


def inventory(root):
    counts = []
    for src, table, folder in [('original','id-twoarrays.csv','twoarrays'),
                               ('interior','id-lagtag-interior.csv','twoarrays-interior')]:
        rows = list(csv.DictReader(io.StringIO(original(table).decode())))
        for r in rows:
            a,b = r['first'],r['second']
            for f in (a,b):
                with np.load(root/folder/(Path(f).stem+'.npz'),allow_pickle=False) as t:
                    assert len(t['times'])==len(t['labels'])
            if src=='original':
                for f in (a,b):
                    with np.load(root/'quality1622'/(Path(f).stem+'.npz'),allow_pickle=False) as t:
                        assert len(t['times'])==len(t['x'])
            counts.append(dict(panel=src, first=Path(a).stem, second=Path(b).stem,
                               day_a=flags(a)[0], geometry_a=flags(a)[1],
                               day_b=flags(b)[0], geometry_b=flags(b)[1]))
    sav = [p for p in (root/'quality1622').glob('*.npz') if p.name.startswith(('AMAR509.', 'AMAR679.'))]
    assert len(sav)==13
    for p in sav:
        with np.load(p,allow_pickle=False) as t:
            assert len(t['times'])==len(t['x'])==len(t['y']) and t['x'].shape[1]==17
    stamps = {r['file'] for r in csv.DictReader(io.StringIO(original('id-relink.csv').decode()))
              if r['state']=='intact'}
    for stamp in stamps:
        with np.load(root/'mono1615'/(stamp+'.npz'),allow_pickle=False) as t:
            assert {'ch1','ch2','sparse'} <= set(t.files)
    print('mono stamps', len(stamps))
    with np.load(root/'fusion.npz',allow_pickle=False) as t:
        assert t['x'].shape[-1]==4 and len(t['x'])==len(t['names'])
    return counts


def report(mod, arrays, kind, mode):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod['report'](**arrays)
    def parse(lines):
        for line in lines[1:]:
            v = line.split()
            if v[0] not in ('transfer','screen'):
                continue
            if kind=='gate':
                if v[1]!='multi':
                    continue
                del v[1]
            yield v
    result = list(parse(buf.getvalue().splitlines()))
    if mode=='full':
        file = 'id-longgap-'+('counts' if kind=='gate' else 'repeat')+'.txt'
        assert result==list(parse(original(file).decode().splitlines()))
    for v in result:
        yield dict(mode=mode, rule=kind, **dict(zip(
            'sample date method represented outside calls hits outside_calls masked_calls'.split(),v,strict=True)))


def transitions(model, arrays, use):
    x,ok,y = [arrays[k] for k in ('x','ok','y')]
    train = (arrays['split']=='SAV') & use
    prob = model['fit'](x,ok,y,train)
    conf = prob.max(1)
    select = (arrays['split']=='transfer') & arrays['multi']
    assert use[select].all()
    quota = np.zeros(len(y),bool)
    for name in set(arrays['name'][select]):
        rows = select & (arrays['name']==name)
        real = np.flatnonzero(rows & ~arrays['masked'])
        n = len(real)*3//10
        if n:
            top = real[np.argsort(-conf[real],kind='stable')[:n]]
            quota[top] = True
            quota[rows & arrays['masked'] & (conf>=conf[top].min())] = True
    return {key:np.where(emitted,prob.argmax(1),-1)
            for key,emitted in [('gate',conf>=.95),('quota',quota)]}


def main(root,tmp):
    for name in ['id_longgap','id_longgap_repeat']:
        (tmp/(name+'.py')).write_bytes(original(name+'.py'))
    model = runpy.run_path(str(tmp/'id_longgap.py'))
    repeat = runpy.run_path(str(tmp/'id_longgap_repeat.py'))
    from types import SimpleNamespace
    repeat['report'].__globals__['model'] = SimpleNamespace(fit=model['fit'])
    path = root/'longgap.npz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='3258524c091289c9b29a14d933a1d1444118455b10b1fa2b14a49227c52bb19b'
    with np.load(path,allow_pickle=False) as data:
        z = dict(data)
    scores, support, choices = [], [], {}
    for mode in ('full','days','geometry','both'):
        if mode=='days':
            pairs = inventory(root)
        use = np.ones(len(z['name']),bool)
        if mode!='full':
            day,geo = np.array([flags(f) for f in z['name']],bool).T
            use &= ~(day if mode=='days' else geo if mode=='geometry' else day|geo)
        for group in ('SAV','transfer','screen'):
            keep = use & (z['split']==group)
            support.append(dict(mode=mode,group=group,files=len(set(z['name'][keep])),
                                dates=len({n.split('.')[1][:8] for n in z['name'][keep]}),
                                represented=sum(keep & (z['y']>=0)),
                                outside=sum(keep & (z['y']<0) & ~z['masked']),masked=sum(keep & z['masked'])))
        if not (use & (z['split']=='transfer')).any():
            continue
        data = {k:v[use] for k,v in z.items()}
        for kind, mod in [('gate',model),('quota',repeat)]:
            scores.extend(report(mod,data,kind,mode))
        choices[mode] = transitions(model,z,use)
    delta = []
    for rule in ('gate','quota'):
        a,b = [choices[m][rule] for m in ('full','days')]
        for group,mask in [('represented',z['y']>=0),('outside',(z['y']<0)&~z['masked']),('masked',z['masked'])]:
            k = (z['split']=='transfer') & z['multi'] & mask
            delta.append(dict(rule=rule,group=group,total=sum(k),before=sum(k&(a>=0)),after=sum(k&(b>=0)),
                              added=sum(k&(a<0)&(b>=0)),withdrawn=sum(k&(a>=0)&(b<0)),
                              switched=sum(k&(a>=0)&(b>=0)&(a!=b))))
    for suffix, rows in [('pairs',pairs),('scores',scores),('support',support),('moves',delta)]:
        prior['write']('gap-'+suffix,rows)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(sys.argv[1]),Path(tmp))
