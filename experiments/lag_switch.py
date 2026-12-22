"""Controlled two-delay test on disjoint pairs of S04 worksheet rows."""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
GAPS = np.array([150, 270])  # samples at 60 kHz
DATES = {'sw140': 20, 'sw143': 23}


class Row(NamedTuple):
    file: str
    line: int
    marks: tuple

    @property
    def day(self):
        return DATES[self.file[:5]]


def inputs(root):
    files = {}
    for name in ('inputs.sha256', 'may-audio.sha256'):
        for line in (HERE / name).read_text().splitlines():
            pin, rel = line.split()
            if rel.startswith('S04/'):
                path = root / rel
                with path.open('rb') as src:
                    if hashlib.file_digest(src, 'sha256').hexdigest() != pin:
                        raise ValueError(f'wrong input {path.name}')
                files[path.stem, path.suffix] = path
    if len(files) != 54:
        raise ValueError('need 27 pairs')
    return files


def pairs(root, day):
    files = inputs(root)
    stats, all_marks, rows = Counter(), defaultdict(list), []
    for (stem, ext), sheet in sorted(files.items()):
        if ext != '.xls':
            continue
        table = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
        for i in range(1, table.nrows):
            times = tuple(round(float(t)*60000) for t in table.row_values(i)[4:] if t != '')
            r = Row(stem, i+1, times)
            all_marks[stem].extend(times)
            if r.day == day:
                stats['rows'] += 1
            if len(times) < 4 or min(np.diff(times)) <= 0:
                stats['short/order'] += r.day == day
            else:
                rows.append(r)

    duplicate = set()
    for a, b in combinations(rows, 2):
        if a.day != b.day or a.file == b.file or len(a.marks) != len(b.marks):
            continue
        if np.max(abs(np.diff(a.marks)-np.diff(b.marks))) <= 120:
            duplicate.update((a, b))
    # The other date is used only to screen for reused source samples.
    owners, raw = defaultdict(set), {}
    for stem, marks in sorted(all_marks.items()):
        audio, hz = sf.read(files[stem, '.flac'], dtype='int16')
        if hz != 60000 or audio.ndim != 1:
            raise ValueError('expected mono 60 kHz')
        marks = np.asarray(marks)
        for r in rows:
            if r.file != stem:
                continue
            clicks = r.marks[:4]
            if r in duplicate:
                stats['same gaps'] += r.day == day
            elif clicks[0] < 120 or clicks[-1]+480 > len(audio):
                stats['edge'] += r.day == day
            elif any(np.sum(abs(marks-t) < 600) != 1 for t in clicks):
                stats['close'] += r.day == day
            else:
                windows = np.array([audio[t-120:t+480] for t in clicks], dtype=np.int32)
                centered = windows - windows.mean(1, keepdims=True)
                if not abs(centered[:, 90:151]).max(1).all():
                    stats['flat'] += r.day == day
                    continue
                for w in windows:
                    key = min(w.tobytes(), (-w).tobytes())
                    owners[key].add(r)
                if r.day == day:
                    raw[r] = windows
    copies = {r for group in owners.values() if len(group) > 1 for r in group}
    print('cross-date shared windows', sum(len({r.day for r in g}) > 1 for g in owners.values()))
    groups = defaultdict(list)
    for r in sorted(raw, key=lambda a: (a.file, a.marks[0], a.line)):
        if r in copies:
            stats['same PCM'] += 1
        else:
            groups[r.file].append(r)
    result = [(a,b,raw[a],raw[b]) for g in groups.values() for a,b in zip(g[::2], g[1::2])]
    stats['unpaired'] = sum(len(g) % 2 for g in groups.values())
    stats['paired rows'] = 2*len(result)
    print('day', day, 'input files', sum(DATES[f[:5]] == day for f in all_marks),
          'flow', sorted(stats.items()))
    if sum(stats.values()) != 2*stats['rows']:
        raise ValueError('incomplete flow')
    return result


def peaks(raw):
    x = raw - raw.mean(1, keepdims=True)
    k = abs(x[:, 90:151]).argmax(1) + 90
    return x / abs(x[np.arange(4), k])[:, None], k


def corr(w):
    return np.array([np.correlate(a, a, 'full')[len(a)-1:len(a)+300] for a in w])


def curves(r):
    if np.any(r[:, 0] <= 0):
        raise ValueError('no energy')
    return abs(r[:, 120:301])/r[:, :1]


def pick(c):
    return c.argmax(axis=-1) + 120


def readings(c, clean):
    # Four possible single-slot replacements, then four changed at once.
    one = clean.sum(0) - clean + c
    return {'single': pick(one), 'window': pick(c), 'four': pick(c.sum(0)),
            'odd': pick(c[::2].sum(0)), 'even': pick(c[1::2].sum(0))}


def trial(u, v, level, crop, native=False, marks=False, isolate=False):
    target, kt = peaks(u)
    donor, kd = peaks(v)
    if native:
        target, donor = (a - a.mean(1, keepdims=True) for a in (u, v))
    if marks:
        kd = kt
    clean = curves(corr(target))
    x = np.pad(target, ((0, 0), (0, 0 if crop else 330)))
    rx = corr(x)
    out = defaultdict(list)
    for gap in GAPS:
        y = np.zeros_like(x)
        for j, shift in enumerate(gap+kt-kd):
            part = donor[j, :len(x[j])-shift]
            y[j, shift:shift+len(part)] = level*part
        if crop:
            y -= y.mean(1, keepdims=True)
        separate = rx + corr(y)
        plus, minus = corr(x+y), corr(x-y)
        err = np.max(abs((plus+minus)/2-separate)/separate[:, :1])
        if not err < 1e-10:
            raise ValueError('signed correlation identity')
        terms = [('added', plus), ('inverted', minus), ('separate', separate)]
        if isolate:
            for label, r in terms[:2]:
                # Replace only zero lag, leaving all numerator products untouched.
                terms.extend([('numerator '+label, np.c_[separate[:, 0], r[:, 1:]]),
                              ('energy '+label, np.c_[r[:, 0], separate[:, 1:]])])
        for name, r in terms:
            for test, lags in readings(curves(r), clean).items():
                out[name, test].append(lags)
        out['base', 'clean'].append(pick(clean.sum(0)))
        out['base', 'fixed'].append(192)
    out = {key: np.stack(v, axis=-1) for key,v in out.items()}
    if not crop and any(np.any(v[..., 0] != v[..., 1]) for (k,_),v in out.items() if k=='separate'):
        raise ValueError('shifting changed an isolated curve')
    return out


def calibration():
    # Two equal bipolar pulses, no within-window peak in the test band.
    w = np.zeros((4,600))
    w[:, 120:122] = [1., -1.]
    for sign in (1, -1):
        result = trial(w, sign*w, 1., False)
        for key in ('added', 'inverted'):
            if not np.all(result[key, 'four'] == GAPS):
                raise ValueError('synthetic delay failed')
    print('synthetic two gaps both signs pass')


def score(a, b, u, v, level, crop, details):
    per_pair = defaultdict(list)
    for left, right, x, y in ((a,b,u,v), (b,a,v,u)):
        out = trial(x, y, level, crop)
        for key in ('added', 'inverted', 'separate'):
            name = 'control' if key == 'separate' else 'mix'
            for test in ('single','window','four'):
                values = out[key,test].reshape(-1,2)
                per_pair[name+' '+test].extend(abs(values-GAPS) <= 6)
            odd, even = (out[key,t] for t in ('odd','even'))
            agree = (abs(odd-GAPS) <= 6) & (abs(even-GAPS) <= 6) & (abs(odd-even) <= 6)
            per_pair[name+' repeat'].append(agree)
            if details:
                print('case', a.file, left.line, right.line, key,
                      *(int(t) for test in ('single','window','four','odd','even')
                        for t in out[key,test].ravel()))
        for test in ('clean','fixed'):
            per_pair[test].append(abs(out['base',test]-GAPS) <= 6)
    return {name: np.array(tests) for name, tests in per_pair.items()}


def report(name, records):
    files = sorted({f for f,_ in records})
    print(name, 'pairs', len(records), 'files', len(files))
    if not records:
        return
    for k in records[0][1]:
        a = np.stack([scores[k] for _,scores in records])
        both = a.all(2)
        print(k, 'hit150 hit270 both neither trials pair-any', *a.sum((0,1)), both.sum(),
              (~a.any(2)).sum(), both.size, both.any(1).sum())
    effect = np.array([s['mix single'].all(1).mean()-s['control single'].all(1).mean()
                       for _,s in records])
    for file in files:
        block = [s for f,s in records if f == file]
        print('file', file, len(block), *(sum(s[k].all(1).sum() for s in block)
              for k in ('mix single','control single','mix four','mix repeat')))
    if len(files) < 2:
        print('insufficient files')
        return
    omit = [effect[[f != file for f,_ in records]].mean() for file in files]
    print('single excess, omit range', *np.round([effect.mean(), min(omit), max(omit)], 8))
    if name == 'primary':
        print('date gate', 'inconclusive' if len(records)<25 or len(files)<3 else
              'pass' if effect.mean() >= .10 and min(omit) > 0 else 'fail')


def timing(original):
    # For a single translation, the range of the four required shifts is invariant.
    fixed = [(a,b) for a,b,_,_ in original]
    groups, times = defaultdict(list), {}
    for a,b,u,v in original:
        for r,w in ((a,u),(b,v)):
            groups[r.file].append(r)
            marks = np.array(r.marks[:4])
            times[r] = (marks, marks + peaks(w)[1] - 120)
    all_pairs = [pair for rows in groups.values() for pair in combinations(rows, 2)]
    for label, choices in [('paired', fixed), ('all', all_pairs)]:
        for i, event in enumerate(('marks', 'peaks')):
            errors, compatible = [], set()
            for a,b in choices:
                error = (np.ptp(times[a][i]-times[b][i])+1)//2
                errors.append(error)
                if error <= 6:
                    compatible.update((a,b))
            if errors:
                a,b = choices[np.argmin(errors)]
                print('translations', label, event, 'pairs', len(errors), 'pass',
                      sum(e<=6 for e in errors), 'rows with match', len(compatible), 'of',
                      len(times), 'min median samples', min(errors), np.median(errors),
                      'closest', a.file, a.line, b.line)


def checks(original):
    timing(original)
    def counts(out, key):
        def hit(k):
            return abs(out[key, k] - GAPS) <= 6
        repeat = hit('odd') & hit('even') & (abs(out[key,'odd']-out[key,'even']) <= 6)
        return np.array([hit('single').all(1).sum(), hit('four').all(), repeat.all(),
                         hit('four').all() and repeat.all()], int)

    results = defaultdict(list)
    ratios = []
    for a,b,u,v in original:
        clean = max(abs(u).max(),abs(v).max()) < .999*32768
        for left, right in ((u,v),(v,u)):
            x,y = (abs(w-w.mean(1, keepdims=True))[:, 90:151].max(1) for w in (left,right))
            ratios.extend((r,clean) for r in y/x)
            for name in ('equal','native','marks','crop','combined'):
                out = trial(left, right, 1., name in ('crop','combined'),
                            native=name in ('native','combined'),
                            marks=name in ('marks','combined'), isolate=name=='equal')
                for label in ('added','separate'):
                    results[name+' '+label].append((counts(out,label), clean))
                if name == 'equal':
                    results['equal both signs'].extend((counts(out, k), clean)
                                                       for k in ('added','inverted'))
                    for term in ('numerator','energy'):
                        for label in ('added','inverted'):
                            results[term].append((counts(out, term+' '+label), clean))

    for exclude in (False, True):
        scale = [r for r,ok in ratios if ok or not exclude]
        print('clean only', exclude, 'outside half to double',
              sum(not .5 <= r <= 2 for r in scale), 'of', len(scale))
        for k, values in results.items():
            z = [v for v,ok in values if ok or not exclude]
            print(k, 'directions', len(z), 'single four repeat joint', *sum(z, np.zeros(4,int)))


def rigid(a, b, u, v, slot):
    """Move a four-snippet donor by one offset. Times index the start of each window."""
    x, donor = (w-w.mean(1, keepdims=True) for w in (u,v))
    rx = corr(x)
    offset = np.subtract.outer(b.marks[:4], a.marks[:4])
    offset -= offset[slot, slot]
    hits = np.ones(4, bool)
    touch = False
    for gap in GAPS:
        y = np.zeros_like(x)
        for (j,k), shift in np.ndenumerate(offset+gap):
            if abs(shift) < 600:
                y[k, max(0,shift):min(600,600+shift)] += donor[j, max(0,-shift):min(600,600-shift)]
                touch |= (j,k) != (slot,slot)
        y -= y.mean(1, keepdims=True)
        anchor = np.zeros_like(x)
        anchor[slot,gap:] = donor[slot,:-gap]
        anchor[slot] -= anchor[slot].mean()
        mix = curves(corr(x+y))
        odd, even = (pick(c.sum(0)) for c in (mix[::2], mix[1::2]))
        pooled = pick(mix.sum(0))
        alone = pick(curves(corr(x+anchor)).sum(0))
        control = pick(curves(rx+corr(y)).sum(0))
        agree = max(abs(odd-gap), abs(even-gap), abs(even-odd)) <= 6
        hits &= [abs(pooled-gap) <= 6, abs(alone-gap) <= 6,
                 abs(control-gap) <= 6, abs(pooled-gap) <= 6 and agree]
    both, one, base, joint = hits
    return [touch, both, one, base, joint, both and not one, one and not both]


def train(original):
    print('train: extra contact, rigid, anchor only, control, joint, gained, lost')
    groups = defaultdict(list)
    for a,b,u,v in original:
        clean = max(abs(u).max(),abs(v).max()) < .999*32768
        for left,right,x,y in ((a,b,u,v), (b,a,v,u)):
            for slot in range(4):
                result = rigid(left, right, x, y, slot)
                groups[a.file].append((result, clean))
    for file, group in groups.items():
        print('file', file, len(group), *np.sum([z for z,_ in group], axis=0))
    for exclude in (False, True):
        all_rows = [z for g in groups.values() for z,ok in g if ok or not exclude]
        print('train clean only', exclude, len(all_rows), *np.sum(all_rows, axis=0))


def run(root, day, details, extra, use_train):
    calibration()
    original = pairs(root, day)
    if use_train:
        return train(original)
    if extra:
        return checks(original)
    for name,level,crop in [('primary',1.,False),('half',.5,False),
                            ('double',2.,False),('crop',1.,True)]:
        rows, clean = [], []
        for a,b,u,v in original:
            entry = (a.file, score(a,b,u,v,level,crop,details and name=='primary'))
            rows.append(entry)
            if max(abs(u).max(),abs(v).max()) < .999*32768:
                clean.append(entry)
        report(name, rows)
        if name == 'primary':
            report('unclipped', clean)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('day', type=int, choices=(20,23))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--details', action='store_true')
    mode.add_argument('--checks', action='store_true')
    mode.add_argument('--train', action='store_true')
    args = parser.parse_args()
    run(args.data, args.day, args.details, args.checks, args.train)
