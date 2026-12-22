"""Recount tracks from saved pulses, recompute errors and remeasure native lags."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
import sys
import numpy as np
from scipy import signal
import soundfile as sf


def veto(a, b, fs):
    times = sorted(x-y for x in a for y in b)
    if min(map(abs, times))*100 < 3*fs or any((y-x)*1000 <= 12*fs for x,y in zip(times,times[2:])):
        return True
    for p in combinations(a, 3):
        for q in combinations(b, 3):
            limits = [(.98, 1.02)]
            for (x,y),(u,v) in zip(combinations(p, 2), combinations(q, 2)):
                limits.append(((1000*(v-u)-3*fs)/(1000*(y-x)), (1000*(v-u)+3*fs)/(1000*(y-x))))
            if max(l for l,h in limits) <= min(h for l,h in limits):
                return True
    return False


def rebuild(t, fs):
    gate = {44100: 5, 50000: 6, 96000: 16}[fs]
    ends, paths, regular = {}, {}, {}
    for z, row in t.items():
        matches = [k for k in ends if z-k <= fs*1.5 and abs(t[k][1]-row[1]) <= gate]
        if matches and z-max(matches) < fs/50:
            continue
        chain = ends[matches[0]] if len(matches)==1 else []
        for k in matches:
            del ends[k]
        h = (chain+[z])[-4:]
        ends[z] = paths[z] = h
        gaps = [u-v for u,v in zip(h[1:],h)]
        if (len(h) == 4 and 10*min(gaps)>=3*fs and 5*max(gaps)<=7*fs and 2*max(gaps)<=3*min(gaps)
                and all(t[k][-1]==0 and t[k][2]*row[2]>0 for k in h)):
            regular[z] = h
    for z,b in regular.items():
        if z < fs*{44100: 0, 50000: 20, 96000: 60}[fs]:
            continue
        recent = [h for i,h in regular.items() if fs <= (z-i)*20 <= 25*fs]
        for a in reversed(recent):
            if min(abs(t[x][1]-t[y][1]) for x in a for y in b)>=3*gate and not veto(a,b,fs):
                break
        else:
            continue
        hit = next((i for i in paths if z<i<=z+1.5*fs and abs(t[i][1]-t[z][1])<=gate), -1)
        if hit<0:
            label = 'missing'
        elif (hit-z)*20<=fs:
            label = 'underway'
        elif z not in paths[hit] or paths[hit][-2]!=z or t[z][2]*t[hit][2]<0:
            label = 'competing'
        else:
            label = 'clipped' if t[hit][5] else 'scored'
        yield a,b,hit,label


def native(f, fs, t, lag):
    rate = f.samplerate
    mid = round(.020*rate)
    f.seek(round(t*rate/fs)-mid)
    coeff = signal.butter(4, [6000,18000], fs=rate, btype='bandpass', output='sos')
    x,y = signal.sosfiltfilt(coeff, f.read(2*mid), axis=0).T
    h = round(.0005*rate)
    k = {44100: 150, 50000: 66, 256000: 1766}[rate]
    v = y[mid-h-k:mid+h+k]
    c = np.correlate(v, x[mid-h:mid+h])/np.maximum(np.sqrt(np.correlate(v*v, np.ones(2*h))), 1e-14)
    return abs((np.argmax(abs(c))-k)/rate - lag/fs) <= 25e-6


def verify(cache, folder, log):
    byfile, records, native_count = defaultdict(dict), Counter(), Counter()
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0]=='file':
            byfile[p[1]]
        elif p[0]=='trial':
            assert int(p[14]) not in byfile[p[1]]
            byfile[p[1]][int(p[14])] = p
    daily = defaultdict(list)
    for name, printed in byfile.items():
        with np.load(cache/(name+'.npz')) as dump:
            fs, stop = int(dump['fs']), int(dump['hi'])
            pulses, ac = dump['pulses'], dump['ac']
        t = {int(r[0]):r for r in pulses}
        assert len(t)==len(pulses)
        index = {x:i for i,x in enumerate(t)}
        def peak(q):
            lo = int(np.ceil(.003*fs))
            pool = sum(ac[index[i]] for i in q)
            return (lo+np.argmax(pool[:,lo:round(.010*fs)+1],axis=1))*1000/fs
        def rise(q):
            return int(all(t[q[-1]][k]>=6+median(t[i][k] for i in q[:-1]) for k in [3,4]))
        needed = {}
        for a,b,hit,label in rebuild(t,fs):
            z = b[-1]
            if 20*(stop*fs-z)<31*fs:
                continue
            row = printed.pop(z)
            assert [int(s) for s in row[7:16]] == a+b+[hit] and row[3]==label
            u,v = peak(a), peak(b)
            strong = int(max(abs(u[1]-u[0]),abs(v[1]-v[0]))<.20000001 and min(abs(u-v))>.49999999)
            alert, own, old = map(rise,[a,b,a[:-1]])
            assert list(map(int,row[4:7]))==[alert,own,old] and int(row[2])==strong
            last = (z-b[-2])*1000/fs
            trend = sum((h[2]-h[1])-(h[1]-h[0]) for h in [a,b])*125/fs
            base, step = last+trend,last/50
            pred = [last,median(np.diff(b))*1000/fs,base,base-step*alert,base+step*alert,
                    base-step*own,base-step*old,last-step*alert,base-step]
            assert np.allclose(pred,list(map(float,row[20:])),rtol=0,atol=1e-9)
            records[strong,label,alert] += 1
            if label == 'scored' and strong:
                day = name[10:18] if fs==96000 else name
                loss = abs(np.array(pred)-(hit-z)*1000/fs)
                daily[day].append(loss)
                needed[z] = (a+b+[hit],day,loss,alert)
        assert not printed
        if not needed:
            continue
        path = (folder/(name+'.flac') if fs==96000 else
                next(folder.glob('*MOESM'+name[-1]+'_ESM.wav')) if fs==50000 else folder/'bleik.wav')
        with sf.SoundFile(path) as f:
            good = {i:native(f,fs,i,t[i][1]) for i in sorted({i for q,*_ in needed.values() for i in q})}
        native_count.update(total=len(good),verified=sum(good.values()))
        for z,(q,day,loss,flag) in needed.items():
            ok = int(all(good[i] for i in q))
            native_count['all'] += ok
            native_count['warn'] += ok*flag
            print('wave',name,z,ok,flag,*loss)
    print('independent',log.stem,len(byfile),records,native_count)
    if daily:
        print('equal dates',len(daily),np.mean([np.mean(rows,axis=0) for rows in daily.values()],axis=0))


if __name__ == '__main__':
    verify(*map(Path,sys.argv[1:]))
