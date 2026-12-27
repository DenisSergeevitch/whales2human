"""Paired substitutions on #2166 singles with the opposite #2167 gate."""
import csv
from collections import Counter, defaultdict
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
params = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}
splits = np.array([(True,)+bits for bits in product((False,True),repeat=6) if not all(bits)])
keys = ('spectrum','distance','gap','agree')


def read(file,digest):
    assert sha256(file.read_bytes()).hexdigest()==digest
    with file.open() as f:
        return list(csv.DictReader(f))


def models():
    ref = read(Path(sys.argv[2]),'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    result = {}
    for panel,(cut,b) in params.items():
        train = [r for r in ref if r['panel']==panel]
        test = [r for r in ref if r['panel']!=panel]
        x = np.array([[float(r[k]) for k in keys] for r in train])
        mu,sd = x.mean(0),x.std(0)
        sd[sd==0] = 1
        def predict(values,mu=mu,sd=sd,b=b):
            return expit(b[0]+((values-mu)/sd)@b[1:])
        pred = predict(np.array([[float(r[k]) for k in keys] for r in test]))
        assert np.allclose(pred,[float(r['full']) for r in test],rtol=0,atol=1e-12)
        assert np.array_equal(pred>=cut,[int(r['issued']) for r in test])
        assert all(float(r['full_cut'])==cut for r in test)
        assert len({r['panel'] for r in test}) == 1
        print(test[0]['panel'],'verified',len(test),'original probabilities and decisions')
        result[panel] = predict
    return result


def partition(x):
    total = np.sum((x-x.mean(0))**2)
    costs = np.zeros(63)
    for g in (splits,~splits):
        centers = (g@x)/g.sum(1,keepdims=True)
        costs += np.sum(((x-centers[:,None])*g[:,:,None])**2,axis=(1,2))
    winners = splits[costs<=costs.min()+1e-10]
    return (1-costs.min()/total if total else 0.),winners,np.diff(np.sort(costs)[:2])[0]


def acoustic(cuts):
    z = cuts-cuts.mean(axis=1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    spec /= np.maximum(1e-30,np.linalg.norm(spec,axis=1,keepdims=True))
    score,winners,gap = partition(spec)
    level,lw,_ = partition(np.log(np.sqrt((z*z).mean(axis=1,keepdims=True))))
    g = winners[0]
    distance = np.linalg.norm(spec[g].mean(0)-spec[~g].mean(0)) if len(winners)==1 else 0.
    agree = int(len(winners)==len(lw)==1 and np.array_equal(g,lw[0]))
    return np.array([score,distance,gap,agree,level]),winners,lw


def evaluate(cuts,training):
    features,g,_ = acoustic(cuts.astype(float))
    prob = predictors[training](features[:4])
    assert len(g)==1
    small = g[0] if g[0].sum()<=3 else ~g[0]
    return dict(prob=prob,issue=int(prob>=params[training][0]),
                singleton=int(np.argmax(small)+1) if small.sum()==1 else 0,
                mask=''.join('1' if v else '0' for v in g[0]))


def verify(remote):
    panel = 'Remote' if remote else 'S04'
    training = 'S04' if remote else 'Remote'
    files = runpy.run_path(str(here/'id_bootstrap.py'))['paths'](root,remote)
    windows = []
    hashes = set()
    for name,file in sorted(files.items()):
        x,fs = sf.read(file['.wav' if remote else '.flac'],always_2d=True,dtype='int16')
        x = x[:,0]
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
            if t:
                rows.setdefault(t,j+1)
        raw = sorted((t,j) for row,j in rows.items() for t in row)
        marks = [(v,j) for k,(v,j) in enumerate(raw)
                 if (k==0 or v-raw[k-1][0]>fs//100)
                 and (k==len(raw)-1 or raw[k+1][0]-v>fs//100)]
        offsets = np.arange(-fs//500,fs//125)
        for ref in grouped[panel,name]:
            start = int(ref['start'])
            t,labels = map(np.array,zip(*marks[start:start+7]))
            n = len(set(labels))
            assert t[-1]-t[0]==int(ref['span_samples']) and n==int(ref['tracks'])
            cuts = x[t[:,None]+offsets]
            hashes.update(sha256(c).digest() for c in cuts)
            orig = evaluate(cuts,training)
            credit = int(n==2 and orig['mask']==''.join('1' if v==labels[0] else '0' for v in labels))
            assert abs(float(ref['full'])-orig['prob'])<1e-12
            assert orig['issue']==int(ref['issued']) and credit==float(ref['credit'])
            meta = dict(panel=panel,stem=name,block=ref['block'],start=start,tracks=n,
                        minor=int(ref['minor']),credit=credit,**orig)
            windows.append((meta,t,cuts,[v for v,_ in raw]))
    assert len(windows)==(391 if remote else 146)
    return training,files,windows,hashes


def replacements(windows,files,training,hashes):
    previous = None
    for meta,t,cuts,raw in windows:
        if meta['tracks']!=1:
            continue
        name = meta['stem']
        if previous!=name:
            previous = name
            file = files[name]
            x,fs = sf.read(file.get('.wav',file.get('.flac')),always_2d=True,dtype='int16')
            x = x[:,0]
            offsets = np.arange(-fs//500,fs//125)
            z = abs(sosfiltfilt(butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos'),x.astype(float)))
            p = find_peaks(z)[0]
            p = p[(p>=fs//500)&(p+fs//125<=len(z))]
            p = p[np.searchsorted(raw,p-fs//100)==np.searchsorted(raw,p+fs//100,side='right')]
        within = p[(p>t[0])&(p<t[-1])]
        eligible = []
        for batch in np.array_split(within,max(1,len(within)//1024)):
            values = x[batch[:,None]+offsets].astype(float)
            ok = (abs(values).max(1)<.999*32768)&(np.ptp(values,axis=1)>0)
            for q in batch[ok]:
                if sha256(x[q+offsets]).digest() not in hashes:
                    eligible.append(q)
        chosen = []
        for q in sorted(eligible,key=lambda v:-z[v]):
            if all(abs(q-other)>fs//100 for other in chosen):
                chosen.append(q)
                if len(chosen)==10:
                    break
        meta.update(eligible=len(eligible),options=len(chosen))
        def rms_db(x):
            return 10*np.log10(np.var(x.astype(float)))
        for rank,q in enumerate(chosen,1):
            assert all(abs(q-v)>fs//100 for v in raw)
            replacement = x[q+offsets]
            for j in range(7) if rank==1 else [3]:
                trial = cuts.copy()
                trial[j] = replacement
                answer = evaluate(trial,training)
                yield dict(panel=meta['panel'],stem=name,block=meta['block'],start=meta['start'],
                           eligible=len(eligible),options=len(chosen),rank=rank,position=j+1,peak=q,
                           delta_db=rms_db(replacement)-rms_db(cuts[j]),
                           original=meta['issue'],original_isolate=int(meta['singleton']==j+1),
                           isolate=int(answer['singleton']==j+1),**answer)


def save(name,rows):
    with (here/f'id-intruder-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n',restval='')
        out.writeheader()
        out.writerows(rows)


def metrics(rows):
    a = np.array([[r['original'],r['issue'],(1-r['original'])*r['issue'],r['original']*(1-r['issue']),
                   r['original_isolate'],r['isolate'],r['original']*r['original_isolate'],
                   r['issue']*r['isolate']] for r in rows])
    return a.mean(0)


def summary(label,groups):
    if groups:
        a = np.array([metrics(g) for g in groups])
        print(label,len(a),*np.round(a.sum(0),5),'gain',round((a[:,7]-a[:,6]).mean(),6))
    else:
        print(label,0)


def report(panel,original,data):
    one = [r for r in original if r['tracks']==1]
    two = [r for r in original if r['tracks']==2]
    print(panel,'single support',len(one),Counter(r['options'] for r in one),
          'eligible quantiles',np.quantile([r['eligible'] for r in one],[0,.5,1]))
    for tag,subset in [('all',two),('actual1+6',[r for r in two if r['minor']==1])]:
        issued = [r for r in subset if r['issue']]
        veto = [r for r in issued if r['singleton']]
        print(tag,'cases issued correct veto veto_correct',len(subset),len(issued),
              sum(r['credit'] for r in issued),len(veto),sum(r['credit'] for r in veto))
    groups = defaultdict(list)
    for r in data:
        groups[r['stem'],r['start']].append(r)
    fourth = [[r for r in g if r['position']==4] for g in groups.values()]
    primary = [[g[0]] for g in fourth]
    ten = [g for g in fourth if len(g)==10]
    paired = [(g[0],min(g,key=lambda r:(abs(r['delta_db']),r['peak']))) for g in fourth]
    paired = [(x,y) for x,y in paired if abs(y['delta_db'])<=3]
    counts = Counter((g[0]['stem'],g[0]['peak']) for g in fourth)
    print('primary repeated peak occurrences',sum(n for n in counts.values() if n>1))
    print('subset n original_issue issue new lost original_isolate isolate original_issued_isolate issued_isolate')
    summary('primary',primary)
    summary('all_positions',[[r for r in g if r['rank']==1] for g in groups.values()])
    summary('ten_strongest',[[g[0]] for g in ten])
    summary('ten_uniform',ten)
    summary('match_strongest',[[x] for x,y in paired])
    summary('match_level',[[y] for x,y in paired])
    first = {}
    for g in primary:
        first.setdefault(g[0]['stem'],g)
    summary('first',list(first.values()))
    for key in ('stem','block'):
        for name in sorted({g[0][key] for g in primary}):
            summary(key+' '+name,[g for g in primary if g[0][key]==name])
            if key=='block':
                summary('omit '+name,[g for g in primary if g[0][key]!=name])


predictors = models()
grouped = defaultdict(list)
for row in read(Path(sys.argv[2]),'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53'):
    grouped[row['panel'],row['stem']].append(row)
if __name__=='__main__':
    panels = [verify(True),verify(False)]
    results,all_original = [],[]
    for training,files,windows,hashes in panels:
        data = list(replacements(windows,files,training,hashes))
        original = [row for row,*_ in windows]
        report(original[0]['panel'],original,data)
        results.extend(data)
        all_original.extend(original)
    save('decisions',results)
    for r in all_original:
        r.setdefault('eligible','')
        r.setdefault('options','')
    save('original',all_original)
