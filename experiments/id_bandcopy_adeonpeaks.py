"""Reproduce the T-1622 controls before excluding T-3162 training dates."""
import contextlib
import csv
import hashlib
import io
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
gap = runpy.run_path(str(HERE/'id_bandcopy_adeongap.py'))
original, flags, write = gap['original'], gap['flags'], gap['prior']['write']


def prepare(tmp):
    for name in ['id-twoarrays.csv', 'id_twoarrays.py','adeon_listener.py','id_crossmono.py',
                 'id_crossmono_repeat.py','id_peakquality.py','id_peakquality_trials.py','id_peakquality_rank.py']:
        (tmp/name).write_bytes(original(name))
    sys.path.insert(0,str(tmp))
    import adeon_listener as listener
    import id_peakquality as main
    import id_peakquality_rank as rank
    import id_crossmono as raw
    import id_crossmono_repeat as repeat
    main.listener = listener
    main.raw = rank.raw = raw
    main.repeat = rank.repeat = repeat
    return main, rank, listener


def inventory(tmp, root, listener):
    with (tmp/'id-twoarrays.csv').open() as f:
        pairs = list(csv.DictReader(f))
    sav = [s for s in listener.HOLDOUT_MANIFEST if s.site=='SAV']
    assert len(sav)==13 and len(pairs)==20
    resources = []
    for mode in ('full','days','geometry','both'):
        def excluded(name):
            day,geo = flags(name)
            return (mode in ('days','both') and day) or (mode in ('geometry','both') and geo)
        train = [s for s in sav if not excluded(s.filename)]
        test = [r for r in pairs if not any(excluded(r[k]) for k in ('first','second'))]
        resources.append(dict(mode=mode,train=len(train),pairs=len(test)))
        if mode in ('geometry','both'):
            assert not test
        else:
            assert test==pairs
    hashes = []
    for name in [s.filename for s in sav]+[r[k] for r in pairs for k in ('first','second')]:
        fields = dict(file=Path(name).stem,day_flag=flags(name)[0],mast_flag=flags(name)[1],twoarrays='')
        for folder in ('quality1622','twoarrays'):
            if folder=='twoarrays' and name.startswith(('AMAR509','AMAR679')):
                continue
            path = root/folder/(Path(name).stem+'.npz')
            fields[folder] = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes.append(fields)
    return resources, hashes


def collect(tmp, root, main, rank, mode):
    if mode=='days':
        src = (tmp/'id_peakquality.py').read_text()
        assert src.count('assert len(files) == 13') == 1
        src = src.replace('assert len(files) == 13','assert len(files) == 12')
        # Only the local imported module's training manifest changes.
        main.listener.HOLDOUT_MANIFEST = [s for s in main.listener.HOLDOUT_MANIFEST
                                          if s.site=='SAV' and not flags(s.filename)[0]]
        scope = dict(main.__dict__)
        exec(compile(src, str(tmp/'id_peakquality.py'), 'exec'),scope)
        train = scope['train']
    else:
        train = main.train
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        model = train(tmp,root)
        data = list(main.collect(tmp,root,model))
        print('subset model n issued picks hits other total recovered reversed shifted lost')
        for d in ('forward','reverse','screen'):
            v = [r for r in data if r[0]==d]
            print('files',len(set(r[1] for r in v)))
            main.report(d,v)
            main.report('first',[r for r in v if r[2]])
            for day in sorted({r[1][:8] for r in v}):
                main.report(day,[r for r in v if r[1][:8]==day])
                rest = [r[-1] for r in v if r[1][:8]!=day]
                if rest:
                    full = sum(rest)[2]
                    print('omit',day,(full[5]-full[6])/len(rest))
    if mode=='full':
        assert text.getvalue()==original('id-peakquality-counts.txt').decode()
    training = text.getvalue().splitlines()[0]
    print(mode,training)
    budget = io.StringIO()
    out = []
    with contextlib.redirect_stdout(budget):
        print(training)
        rows = list(rank.compare(tmp,root,model))
        print('sample budget hitL hitF onlyL onlyF recoveredL recoveredF mixed aucL aucF')
        for d in ('forward','reverse','screen'):
            v = [r for r in rows if r[0]==d]
            for day in [d]+sorted({r[1] for r in v}):
                use = [r for r in v if day==d or r[1]==day]
                rank.report(day,use)
                out.append(dict(mode=mode,direction=d,day='all' if day==d else day,
                                **dict(zip('budget level_hits full_hits only_level only_full level_recovered full_recovered'.split(),
                                           sum(r[2] for r in use),strict=True))))
    if mode=='full':
        assert budget.getvalue()==original('id-peakquality-rank.txt').decode()
    return data,out,training.split()[-2:]


def run(root,tmp):
    main, rank, listener = prepare(tmp)
    support, caches = inventory(tmp,root,listener)
    totals, changes, ranks = [], [], []
    for i,mode in enumerate(('full','days')):
        data, equal, counts = collect(tmp,root,main,rank,mode)
        ranks.extend(equal)
        support[i].update(peaks=counts[0],positive=counts[1])
        if mode=='full':
            old = data
        assert [r[:3] for r in data]==[r[:3] for r in old]
        for direction in ('forward','reverse','screen'):
            group = [k for k,r in enumerate(data) if r[0]==direction]
            for day in ['all','first'] + sorted({data[k][1][:8] for k in group}):
                use = [k for k in group if day=='all' or (day=='first' and data[k][2]) or data[k][1][:8]==day]
                for j,method in enumerate(main.METHODS):
                    x,y = [np.stack([v[k][-1][j] for k in use]) for v in [old,data]]
                    if method=='raw':
                        assert np.array_equal(x,y)
                    issued,picks,hits,other,total,rec,rev,shift = y.sum(0)
                    totals.append(dict(mode=mode,direction=direction,day=day,method=method,n=len(y),
                                       issued=issued,failed=issued-rec,picks=picks,hits=hits,other=other,
                                       unmatched=picks-hits-other,total=total,recovered=rec,reversed=rev,shifted=shift,
                                       lost_vs_raw=sum(int(data[k][-1][0,5] and not data[k][-1][j,5]) for k in use)))
                    if mode=='days':
                        changes.append(dict(direction=direction,day=day,method=method,
                                            new_issues=sum(y[:,0]>x[:,0]),lost_issues=sum(y[:,0]<x[:,0]),
                                            new_recovery=sum(y[:,5]>x[:,5]),lost_recovery=sum(y[:,5]<x[:,5])))
    for label,rows in [('coverage',support),('cache',caches),('counts',totals),('changes',changes),('budget',ranks)]:
        write('peaks-'+label,rows)


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]),Path(tmp))
