"""Two openings and two third clicks. No use of coda labels in scoring."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys
import numpy as np
import xlrd


def waveform(x,t):
    a = x[t-60:t+61]
    p = t-60+np.argmax(abs(a-a.mean()))
    u = x[p-60:p+60]
    tapered = (u-u.mean())*np.hanning(120)
    return np.fft.rfft(tapered)[10:41], tapered @ tapered


def pairs(sheet,x,marks,counts,whole):
    table = {}
    times = np.sort(marks)
    for i in range(1,sheet.nrows):
        row = sheet.row_values(i)
        q = np.array([round(t*60000) for t in row[4:] if t!=''][:3],int)
        if len(q)!=3 or np.min(np.diff(q))<=0:
            counts['short'] += 1
        elif q[0]<120 or q[2]+120>=len(x):
            counts['edge'] += 1
        elif np.any(np.searchsorted(times,q+300)-np.searchsorted(times,q-299)!=1):
            counts['overlap'] += 1
        elif any(abs(x[t-120:t+121]).max()>=32735 for t in q):
            counts['rail'] += 1
        else:
            spectra, energies = zip(*(waveform(x,t) for t in q))
            z = np.array(spectra)
            if abs(z).min()==0:
                counts['flat'] += 1
                continue
            amp = abs(z)
            energy = energies[2] if whole else np.sum(amp[2]**2)
            table[i+1] = (q,row[1],10*np.log10(energy),
                          z/amp,amp/np.linalg.norm(amp,axis=1,keepdims=True))
    while table:
        i = next(iter(table))
        a = table.pop(i)
        options = []
        for j,b in table.items():
            if a[0][0]<=b[0][-1] and b[0][0]<=a[0][-1]:
                continue
            r,s = np.diff(a[0])[0],np.diff(b[0])[0]
            if max(r,s)*2<=min(r,s)*3 and abs(a[2]-b[2])<=6:
                options.append((abs(a[2]-b[2]),j))
        if not options:
            counts['unmatched'] += 1
        else:
            counts['paired'] += 2
            gap,j = min(options)
            yield i,j,gap,a,table.pop(j)


def score(a,b,rng):
    def credit(x):
        return int(x>1e-10)+.5*(abs(x)<=1e-10)
    d = a[3]-b[3]
    v = a[4]-b[4]
    # Own sum minus crossed sum equals dot product of differences.
    avg = np.mean(d[:2],axis=0)
    joint = credit(np.vdot(avg,d[2]).real/31)
    last = credit(np.vdot(d[1],d[2]).real/31)
    amplitude = credit(v[:2].mean(axis=0)@v[2])
    draws = [rng.permutation(a[3][2])-rng.permutation(b[3][2]) for _ in range(199)]
    null = sum(credit(np.vdot(avg,row).real/31) for row in draws)
    return joint,last,amplitude,null


def report(label,rows):
    if rows:
        m = np.array(rows).mean(axis=0)
        m[-1] /= 199
        print('summary',label,len(rows),*np.round(m,7))
    else:
        print('summary',label,0)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    base = Path(sys.argv[2])
    if sys.argv[3:] not in ([], ['--whole']):
        raise ValueError('Optional flag: --whole')
    whole = bool(sys.argv[3:])
    loader = runpy.run_path(str(base/'coda_1220.py'))
    rng = np.random.default_rng(1397)
    daily = defaultdict(list)
    totals = defaultdict(Counter)
    for name,x,times in loader['source'](folder,base):
        sheet = xlrd.open_workbook(str(folder/(name+'.xls'))).sheet_by_index(0)
        counts = Counter()
        day = name[:5]
        for i,j,gap,a,b in pairs(sheet,x,times,counts,whole):
            result = score(a,b,rng)
            same = int(a[1]==b[1])
            close = int(gap<=3)
            print('pair',name,i,j,same,close,*[int(2*x) for x in result])
            daily[day].append((name,same,close,result))
        assert sum(counts.values())==sheet.nrows-1
        print('file',name,dict(counts))
        totals[day].update(counts)
    for d,items in daily.items():
        names = sorted(set(i[0] for i in items))
        print('counts',d,len(names),dict(totals[d]))
        report(d,[i[3] for i in items])
        report(d+'-same',[i[3] for i in items if i[1]])
        report(d+'-close',[i[3] for i in items if i[2]])
        for name in names:
            report('omit-'+name,[i[3] for i in items if i[0]!=name])
