"""T-2268. Compare recovery of the same entries under two fixed grids."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
import soundfile as sf
import xlrd

here = Path(__file__).parent.resolve()
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if name.startswith(('S04/','Remote/')):
                manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-gridphase-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def parts(rows,key):
    d = defaultdict(list)
    for r in rows:
        d[r[key]].append(r)
    return sorted(d.items())


def search(f,start,sos):
    fs = f.samplerate
    pad = fs//50
    f.seek(start-pad)
    x = f.read(fs+2*pad,always_2d=True)[:,0]
    assert len(x)==fs+2*pad
    z = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=pad)&(peaks<fs+pad)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[np.array(picks,int)]
    gaps = np.zeros(12)
    ix = np.flatnonzero(h[1:]>0)
    gaps[ix] = np.log(h[ix]/h[ix+1])
    return int(gaps.argmax()+1),[int(p)-pad+start for p in picks]


def entries(path,remote,fs):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    lines = {}
    for i in range(0 if remote else 1,sheet.nrows):
        stamps = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:] if isinstance(v,(int,float)))
        lines.setdefault(stamps,i+1)
    return sorted((t,line,j) for stamps,line in lines.items() for j,t in enumerate(stamps,1))


def grid(rows,fs,offset):
    out = defaultdict(list)
    for mark in rows:
        t = mark[0]
        out[(t-offset)//fs*fs+offset].append(mark)
    return out


def locate(picks,marks,tol):
    found = {}
    for p in picks:
        best = min(marks,key=lambda r:(abs(r[0]-p),r))
        if abs(p-best[0])<=tol:
            assert best not in found
            found[best] = p
    return found


def process(root,table):
    with checked(table,'31ad58ae20c3e3bc0dee35c00caa2697a3740bc2677747f2e2e8036bd5682057').open() as f:
        old = {(r['panel'],r['file'],int(r['second'])):r for r in csv.DictReader(f)}
    decisions,coverage,windows = [],[],[]
    for name in sorted(manifest):
        if not name.endswith('.xls'):
            continue
        panel = name.split('/')[0]
        stem = Path(name).stem
        remote = panel=='Remote'
        fs = 96000 if remote else 60000
        margin = fs//50
        events = entries(checked(root/name,manifest[name]),remote,fs)
        original,shifted = [grid(events,fs,offset) for offset in (0,fs//2)]
        audio, = [k for k in manifest if k.lower() in (name[:-3].lower()+'wav',name[:-3].lower()+'flac')]
        with sf.SoundFile(checked(root/audio,manifest[audio])) as f:
            assert fs==f.samplerate and f.subtype=='PCM_16'
            days = {r['day'] for (p,s,i),r in old.items() if (p,s)==(panel,stem)}
            day, = days
            tag = dict(panel=panel,file=stem,day=day)
            retained = []
            reasons = Counter()
            for i,(t,line,j) in enumerate(events):
                a = t//fs*fs
                b = (t-fs//2)//fs*fs+fs//2
                if a+fs>len(f) or len(original[a])>12:
                    continue
                assert (panel,stem,a//fs) in old
                if b<0 or b+fs>len(f):
                    reasons['edge'] += 1
                elif len(shifted[b])>12:
                    reasons['dense'] += 1
                elif min(a,b)<margin or max(a,b)+fs+margin>len(f):
                    reasons['context'] += 1
                else:
                    close = any(abs(events[q][0]-t)<=fs//100 for q in (i-1,i+1) if 0<=q<len(events))
                    retained.append((a,b,(t,line,j),int(close)))
            coverage.append(dict(**tag,total=len(retained)+sum(reasons.values()),kept=len(retained),
                                 edge=reasons['edge'],dense=reasons['dense'],context=reasons['context']))
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            lookup = {}
            for side,source in enumerate((original,shifted)):
                for start in sorted({v[side] for v in retained}):
                    marks = source[start]
                    k,picks = search(f,start,sos)
                    found = locate(picks[:k],marks,fs//500)
                    full = int(k==len(marks)==len(found))
                    if side==0:
                        r = old[panel,stem,start//fs]
                        assert [p-start for p in picks]==list(map(int,r['picks'].split()))
                        assert [t-start for t,_,_ in marks]==list(map(int,r['targets'].split()))
                        assert k==int(r['gap']) and full==int(r['gap_full'])
                    lookup[start] = found,full
                    windows.append(dict(**tag,start=start,k=k,picks=' '.join(map(str,picks[:k])),
                                        marks=' '.join(str(t) for t,_,_ in marks),full=full))
            for a,b,mark,close in retained:
                u,v = lookup[a],lookup[b]
                decisions.append(dict(**tag,sample=mark[0],row=mark[1],position=mark[2],close=close,
                                      before=u[0].get(mark,''),after=v[0].get(mark,''),
                                      full_before=u[1],full_after=v[1]))
    return decisions,coverage,windows


def counts(rows):
    n = len(rows)
    b = np.array([r['before']!='' for r in rows])
    a = np.array([r['after']!='' for r in rows])
    u = np.array([bool(r['full_before']) for r in rows])
    v = np.array([bool(r['full_after']) for r in rows])
    return dict(n=n,both=sum(b&a),loss=sum(b&~a),gain=sum(a&~b),neither=sum(~a&~b),
                same=sum(r['before']!='' and r['before']==r['after'] for r in rows),
                retention=(a&b).sum()/b.sum() if b.any() else '',flip=np.mean(a!=b),
                full_both=sum(u&v),full_loss=sum(u&~v),full_gain=sum(v&~u),full_neither=sum(~u&~v))


def summary(rows):
    for panel,batch in parts(rows,'panel'):
        sets = {'all':batch}
        for field in ('close','day','file'):
            for value,group in parts(batch,field):
                sets[f'{field}_{value}'] = group
                if field!='close':
                    sets[f'drop_{field}_{value}'] = [r for r in batch if r[field]!=value]
        for k,sub in sets.items():
            out = dict(panel=panel,subset=k,**counts(sub))
            if k=='all' or k.startswith('close_'):
                print(*out.values())
            yield out
        by_file = [counts(part) for _,part in parts(batch,'file')]
        for metric in ('retention','flip'):
            vals = [r[metric] for r in by_file if r[metric]!='']
            print(panel,'equal file',metric,len(vals),np.mean(vals))


if __name__=='__main__':
    data,coverage,windows = process(*map(Path,sys.argv[1:]))
    assert len(data)==9458
    for panel,batch in parts(coverage,'panel'):
        print(panel,'total kept edge dense context',*(sum(r[k] for r in batch) for k in ('total','kept','edge','dense','context')))
    print('panel subset',*counts(data))
    write('coverage',coverage)
    write('decisions',data)
    write('windows',windows)
    write('summary',list(summary(data)))
