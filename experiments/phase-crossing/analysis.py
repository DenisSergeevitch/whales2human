"""Coherent sampling phase changes on the four known S04 overlap clips."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import cos, fsum, pi, sin
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
import xlrd

PIN = Path(__file__).resolve().parents[1] / 'sensor-shape.sha256'
DIGEST = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
TAGS = ('a15', 'a16', 'b19', 'b21')
PHASE = np.arange(-16, 16) / 32
ORIGIN = 16*32+16
METHOD = ['sheet', 'peak', 'cross30', 'cross15', 'cross50']


def load(folder):
    assert sha256(PIN.read_bytes()).hexdigest() == DIGEST
    pins = {s: h for h, s in map(str.split, PIN.read_text().splitlines())}
    calls, audio = {}, {}
    for t in TAGS:
        path = folder / ('sw140' + t[0] + '_Coda_' + t[1:])
        wav, sheet = [path.with_suffix(ext) for ext in ('.flac', '.xls')]
        for f in (wav, sheet):
            assert sha256(f.read_bytes()).hexdigest() == pins[f.name]
        raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i',
                                       str(wav), '-f', 's16le', '-'])
        audio[t] = np.frombuffer(raw, '<i2')
        book = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
        for i in range(1, book.nrows):
            marks = [round(float(x)*60000) for x in book.row_values(i)[4:] if x != '']
            assert marks and min(np.diff(marks), default=1) > 0
            calls[t, i+1] = np.array(marks)
    return calls, audio


def join(calls):
    rows = {k: np.diff(np.delete(v, 2)) for k, v in calls.items() if len(v) >= 4}
    degree, groups = Counter(), defaultdict(list)
    for a, b in product(rows, repeat=2):
        if not a[0].startswith('a') or not b[0].startswith('b'):
            continue
        if len(rows[a]) == len(rows[b]) and np.max(np.abs(rows[a]-rows[b])) <= 120:
            groups[a[0], b[0]].append((a, b, int(calls[b][0] - calls[a][0])))
            degree.update((a, b))
    print('rows, length >=4, candidates', len(calls), len(rows), sum(map(len, groups.values())))
    out = {}
    for tag, pool in sorted(groups.items()):
        uniq = [(a, b, d) for a, b, d in pool if degree[a] == degree[b] == 1]
        pairs = [(a, b) for a, b, d in uniq
                 if len(uniq) >= 4 and abs(d-median(x for k, _, x in uniq if k != a)) <= 900]
        print('pair, candidates, unique, kept', *tag, len(pool), len(uniq), len(pairs))
        if pairs:
            out[tag] = pairs
    assert list(out) == [('a15','b19'), ('a16','b21')] and min(map(len, out.values())) >= 4
    return out


def resample(x, half):
    windows = np.lib.stride_tricks.sliding_window_view(x, 2*half+1)
    assert windows.shape[0] == 241
    k = np.arange(-half, half+1)
    weight = np.sinc(k[None,:] - PHASE[:,None]) * (0.5 + 0.5*np.cos(np.pi*k/half))
    weight /= weight.sum(axis=1, keepdims=True)
    output = np.einsum('ij,kj->ki', windows, weight)
    output[16] = x[half:-half]
    return output


def direct(x, phase, half):
    def weight(k):
        u = pi*(k-phase)
        return (sin(u)/u if u else 1) * (1+cos(pi*k/half))
    w = [weight(k) for k in range(-half, half+1)]
    return fsum(a*float(b) for a, b in zip(w, x))/fsum(w)


def features(audio, marks, all_marks, half, verify):
    output = []
    clean = True
    for m in marks[1:4]:
        assert m >= 1200 and m+120+half < audio.size
        x = audio[m-120-half:m+121+half].astype(float)
        y = resample(x, half)
        if verify:
            for i, j in product([0, 8, 21, 31], [0, 120, 240]):
                val = direct(x[j:j+2*half+1], PHASE[i], half)
                assert abs(val-y[i, j]) < 1e-7
        dev = np.abs(y-y.mean(axis=1, keepdims=True))
        h = dev.max(axis=1)
        assert np.min(h) > 0
        peak = dev.argmax(axis=1)
        positions = [np.full(32, 120), peak]
        for threshold in (.30, .15, .50):
            positions.append((dev >= threshold*h[:, None]).argmax(axis=1))
        output.append(np.stack(positions, axis=1)+m-120)
        clean &= (np.count_nonzero(np.abs(all_marks-m) <= 360) == 1
                  and h[16] >= 5*audio[m-1200:m-300].std()
                  and np.max(np.abs(audio[m-180:m+181].astype(float))) < .999*32768)
    return np.stack(output, axis=2), clean


def errors(a, b):
    x = a[:,None,:,:]
    y = b[None,:,:,:]
    dx = x[:,:,:,1:]-x[:,:,:,0:1]
    dy = y[:,:,:,1:]-y[:,:,:,0:1]
    assert np.all(dx > 0) and np.all(dy > 0)
    # Integer determinant of the three paired times.
    cross = dy[:,:,:,0]*dx[:,:,:,1] - dy[:,:,:,1]*dx[:,:,:,0]
    answer = cross/dx[:,:,:,1]
    # Direct B vs A interpolation including phase coordinates.
    X, Y = x+PHASE[:,None,None,None], y+PHASE[None,:,None,None]
    assert np.all(X[:,:,:,2]-X[:,:,:,0] == dx[:,:,:,1])
    fit = Y[:,:,:,0] + (Y[:,:,:,2]-Y[:,:,:,0]) * (
        (X[:,:,:,1]-X[:,:,:,0]) / (X[:,:,:,2]-X[:,:,:,0]))
    assert np.max(np.abs(Y[:,:,:,1] - fit - answer)) < 1e-7
    return np.abs(answer.reshape(1024, len(METHOD))) / 60


def median_rows(a):
    return np.median(a, axis=-1)


def describe(label, med):
    # med[phase combination, method]
    margins = med[:,[1,0]] - med[:,2:3]
    i, j = np.argmin(margins, axis=0)
    def witness(k):
        values = []
        if len(med) > 1024:
            values.extend(divmod(k//1024, 32))
        values.extend(divmod(k % 1024, 32))
        return ','.join(str(int(n)-16) for n in values)
    wins = int(np.all(margins > 0, axis=1).sum())
    print(label, 'wins', wins, '/', len(med))
    for col, m, k in zip(margins.T, ('peak', 'sheet'), (i, j)):
        print(m, 'margin range ms', f'{col.min():.8f}', f'{col.max():.8f}',
              'min phases /32', witness(k), 'cross, rival',
              f'{med[k,2]:.8f}', f'{med[k,1 if m == "peak" else 0]:.8f}')
    for idx in [3, 4]:
        v = med[:,1]-med[:,idx]
        print(METHOD[idx], 'peak margin range', f'{v.min():.8f}', f'{v.max():.8f}')
    return wins == len(med)


def pooled(a, b, verify=False):
    output = np.empty((1024,1024,len(METHOD)))
    n = a.shape[-1]+b.shape[-1]
    for j in range(len(METHOD)):
        for offset in range(0, 1024, 32):
            buf = np.empty((32,1024,n))
            buf[:, :, :a.shape[-1]] = a[offset:offset+32,None,j,:]
            buf[:, :, a.shape[-1]:] = b[None,:,j,:]
            med = np.median(buf, axis=-1)
            if verify and j in (0, 1, 2):
                ordered = np.sort(buf, axis=-1)
                direct_med = (ordered[:,:,(n-1)//2]+ordered[:,:,n//2])/2
                assert np.array_equal(med, direct_med)
            output[offset:offset+32,:,j] = med
    return output.reshape(-1, len(METHOD))


def test(half):
    k = np.arange(-120-half,121+half)
    y = resample(np.sin(2*np.pi*k/10), half)
    truth = np.sin(2*np.pi*(np.arange(-120,121)+PHASE[:,None])/10)
    err = np.max(np.abs(y-truth))
    assert err < .001
    print('Taps, max sine error', 2*half+1, f'{err:.8f}')


def run(calls, audio, pairs, half):
    test(half)
    panels = []
    subset = []
    for tag, group in pairs.items():
        results, good = [], []
        for i, (a, b) in enumerate(group):
            views = []
            clean = True
            for key in (a,b):
                all_marks = np.concatenate([v for k, v in calls.items() if k[0] == key[0]])
                z, ok = features(audio[key[0]], calls[key], all_marks, half, i == 0)
                views.append(z)
                clean &= ok
            results.append(errors(*views))
            good.append(clean)
        arr = np.stack(results, axis=2)
        panels.append(arr)
        subset.append(arr[:,:,good])
        print('Zero phase', *tag, len(group), 'clean', sum(good),
              *(f'{m:.5f}' for m in median_rows(arr[ORIGIN])))
        describe('/'.join(tag), median_rows(arr))
        if half == 32:
            for i, (a, b) in enumerate(group):
                med = median_rows(np.delete(arr, i, axis=2))
                wins = np.count_nonzero(med[:,2] < np.minimum(med[:,1], med[:,0]))
                print('omit rows', a[1], b[1], 'wins', wins)
    med = pooled(*panels, verify=half == 32)
    original = med[ORIGIN*1024+ORIGIN]
    print('Pooled zero phase', *(f'{m:.5f}' for m in original))
    print('Compare to #731', np.array_equal(np.round(original, 5),
          [.04228, .04359, .00942, .01447, .01176]))
    describe('pooled', med)
    tied = med[::1025]
    describe('posthoc_same_phase_per_tag', tied)
    common = tied[::33]
    print('Post hoc one common grid wins', int(np.sum(
          common[:,2] < np.minimum(common[:,0],common[:,1]))), '/ 32')
    print('Pooled ties with peak', int(np.sum(med[:,2] == med[:,1])))
    if half == 32:
        for tag, a in zip(pairs, subset):
            if a.shape[-1]:
                describe('clean_'+'/'.join(tag), median_rows(a))
        if all(a.shape[-1] for a in subset):
            describe('clean_pooled', pooled(*subset))


def main():
    calls, audio = load(Path(sys.argv[1]))
    pairs = join(calls)
    print('Zero-phase columns ms', *METHOD)
    for h in (32,64):
        run(calls, audio, pairs, h)


if __name__ == '__main__':
    main()
