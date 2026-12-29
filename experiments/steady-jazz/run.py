"""Audit signed timing shifts on S04 tags and S62R pulse groups."""
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, groupby, pairwise
from math import exp, log
from pathlib import Path
from statistics import median, mean, NormalDist

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import may_join as may
import remote_shortage as remote
import w04_remote as w04


@dataclass(frozen=True)
class Mark:
    row: int
    role: int | None
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]


def flags(rows, invalid):
    freq = Counter(m.t for m in rows)
    ties = {m for m in rows if freq[m.t] > 1}
    bad = set(invalid) | ties
    for a, b in combinations(rows, 2):
        if a.role == b.role:
            continue
        if (any(abs(x-y) < .001 for x in a.clicks for y in b.clicks)
                or (abs(a.t-b.t) <= 1 and may.same_coda(a.clicks, b.clicks))):
            bad.update((a, b))
    return ties, bad


def tags(root):
    sheets = may.load_s04(root)
    all_sheets = sheets | may.load_s04(root, screen_only=True)
    views = may.screen_views(all_sheets)
    for name, sheet in sorted(sheets.items()):
        raw = sheet['rows']
        if any(r['focal'] not in (0, 1) for r in raw):
            print('unlabelled', name, len(raw))
            continue
        other = [r['times'] for v in views.values() if v['date'] == sheet['date']
                 and v['tag'] != sheet['tag'] for r in v['wearer']]
        rows, invalid = [], set()
        for r in raw:
            m = Mark(r['line'], int(r['focal']), tuple(sorted(r['times'])))
            rows.append(m)
            if (len(m.clicks) < 2 or len(m.clicks) != r['size'] or
                    (m.role and any(may.same_coda(m.clicks, ts) for ts in other))):
                invalid.add(m)
        yield name, sheet['date'], rows, invalid, name in may.DISPUTED


def filtered(path):
    """Same odd padding and two passes as #1056, in blocks to bound RAM."""
    import numpy as np
    import soundfile as sf
    from scipy.signal import butter, sosfilt, sosfilt_zi
    block = 262144
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        sos = butter(4, (2000, 24000), btype='bandpass', fs=rate, output='sos')
        pad = 3*(2*len(sos)+1)
        data = np.empty(len(f)+2*pad)
        start = pad
        for part in f.blocks(blocksize=block, always_2d=True):
            data[start:start+len(part)] = part.mean(axis=1)
            start += len(part)
    x = data[pad:-pad]
    data[:pad] = 2*x[0]-x[1:pad+1][::-1]
    data[-pad:] = 2*x[-1]-x[-pad-1:-1][::-1]
    for view in (data, data[::-1]):
        state = sosfilt_zi(sos)*view[0]
        for j in range(0, len(view), block):
            part = view[j:j+block]
            result, state = sosfilt(sos, part, zi=state)
            part[:] = result
    return x, rate


def hydrophones(root):
    valid, dup, unordered = w04.build(root/'Remote')
    keep = {(r['file'], r['row']) for r in valid}
    sheets = defaultdict(list)
    for name, row, clicks in w04.read_rows(root/'Remote'):
        sheets[name].append((row, clicks))
    print('remote kept, duplicate, reordered exclusions', len(keep), len(dup), len(unordered))
    manifest = remote.manifest('paired-opening.sha256')
    for name in sorted(p[7:-4] for p in manifest if p.endswith('.xls')):
        wave = 'Remote/'+name+'.WAV'
        y, rate = filtered(remote.checked(root/wave, manifest[wave]))
        raw = sheets[name]
        codas = [remote.coda(y, rate, times, row=r+1, times=times)
                 for r, times in raw if (name, r) in keep]
        del y
        centers = [x for x, _ in remote.listeners(codas)]
        rows = []
        for c in codas:
            labels = [r for r, x in enumerate(centers) if c['reliable'] and abs(c['ipi']-x) <= .05]
            rows.append(Mark(c['row'], labels[0] if len(labels) == 1 else None, tuple(c['times'])))
        print('remote', name, len(raw), len(rows), len(centers), sum(m.role is not None for m in rows))
        yield name, name[:6], rows, set(), False


def prior(history, bad):
    recent = history[-6:][::-1]
    gaps = []
    for a, b in pairwise(recent):
        if a.t-b.t > 30:
            break
        gaps.append(a.t-b.t)
    if len(gaps) < 2:
        return None
    p = median(gaps)
    if not 1.5 <= p <= 8:
        return None
    return (p, max(abs(x-p) for x in gaps) <= .5, len(gaps),
            not bad.intersection(recent[:len(gaps)+1]))


def eligible(seq, bad, flow):
    history = defaultdict(list)
    for i, a in enumerate(seq):
        b = seq[i-1] if i else None
        h = history[a.role]
        own = prior(h, bad)
        previous = h[-1] if h else None
        h.append(a)
        switch = b is not None and b.role != a.role and a.t-b.t <= 10
        flow['switch'] += int(switch)
        if not own:
            continue
        p, steady, n, clean = own
        e = a.t-previous.t-p
        off = a.t-previous.t <= 12 and .5 < abs(e) < p/2
        ok = a not in bad and clean
        if steady and ok:
            flow['steady A opportunities'] += 1
            if off:
                yield 'solo', i, float(e), float(p), float(p), 0
        if not switch:
            continue
        partner = prior(history[b.role], bad)
        if not partner:
            continue
        flow['two histories'] += 1
        flow['steady A'] += int(steady)
        if not off:
            continue
        flow['off'] += 1
        flow['steady off'] += int(steady)
        if not ok or not partner[3]:
            continue
        q = float(partner[0])
        args = i, float(e), float(p), q, float(a.t-b.t)
        yield 'any', *args
        if steady:
            yield 'steady', *args
            if partner[1]:
                yield 'both', *args
            if n >= 3:
                yield 'long', *args


def endpoint(seq, i, role, bad):
    j = next((k for k in range(i+1, len(seq)) if seq[k].role == role), None)
    if j is None or seq[j].t-seq[i].t > 10:
        return 'missing'
    return 'flagged' if seq[j] in bad else j


def scored(seq, bad, flow):
    for panel, i, e, p, q, age in eligible(seq, bad, flow):
        a = seq[i]
        solo = panel == 'solo'
        b = a if solo else seq[i-1]
        j = endpoint(seq, i, b.role, bad)
        sign = 'early' if e < 0 else 'late'
        if isinstance(j, str):
            flow[panel, sign, j] += 1
            continue
        wait = float(seq[j].t-a.t)
        yield panel, a, seq[j], e, q, (p+q)/2, age, wait
        if panel == 'steady':
            for key, base, who, period in [('A1', i, a.role, p), ('B2', j, b.role, q)]:
                k = endpoint(seq, base, who, bad)
                if isinstance(k, str):
                    flow[key, sign, k] += 1
                else:
                    yield key, a, seq[k], e, period, (p+q)/2, 0, float(seq[k].t-seq[base].t)


def forecast(m, u):
    z = NormalDist()
    lo = z.cdf(log(u/m)/.35) if u else 0
    hi = z.cdf(log((u+10)/m)/.35)
    return m*exp(.35*z.inv_cdf((lo+hi)/2))-u


def adjust(x, e):
    return min(10, max(0, x+e/2))


def summarize(label, rows):
    groups = defaultdict(list)
    wins = 0
    for day, losses in rows:
        groups[day].append(losses)
        wins += losses[1] < losses[0]
    means = [list(map(mean, zip(*v))) for v in groups.values()]
    if means:
        avg = list(map(mean, zip(*means)))
        print('loss', label, len(rows), wins, *(round(x, 6) for x in avg), 'gain', round(avg[0]-avg[1], 6))


def deletion(seq, bad, name, stats):
    def cases(s):
        return {a.row: b.row for panel, a, b, *_ in scored(s, bad, Counter()) if panel == 'steady'}
    before = cases(seq)
    created = set()
    for i, m in enumerate(seq):
        after = cases(seq[:i]+seq[i+1:])
        new, lost = after.keys()-before.keys(), before.keys()-after.keys()
        changed = {x for x in before.keys() & after.keys() if before[x] != after[x]}
        if new or lost or changed:
            print('delete', name, m.row, sorted(new), sorted(lost), sorted(changed))
        stats.update(trials=1, creates=bool(new), destroys=bool(lost), replaces=bool(changed))
        created.update(new)
    stats['distinct new'] += len(created)


def audit(source, files, mode):
    print('audit', source, mode)
    counts, trials, panels = defaultdict(Counter), Counter(), defaultdict(list)
    shifts = defaultdict(list)
    for name, day, raw, invalid, disputed in files:
        if disputed and mode != 'inclusive':
            continue
        seq = sorted(raw, key=lambda a: (a.t, a.row))
        ties, bad = flags(seq, invalid)
        if mode == 'ties':
            bad = ties
        counts[day].update(files=1, rows=len(raw), flagged=len(bad))
        for known, run in groupby(seq, key=lambda a: a.role is not None):
            if not known:
                continue
            segment = list(run)
            counts[day]['assigned'] += len(segment)
            if mode == 'main':
                deletion(segment, bad, name, trials)
            for panel, a, b, e, p, shared, age, y in scored(segment, bad, counts[day]):
                own = forecast(p, age)
                pred = [own, adjust(own, e), adjust(own, -e), forecast(shared, age), forecast(4.2865875, age)]
                if mode == 'main' and panel != 'any':
                    print('case', panel, name, a.role, a.row, b.row, e, y, *pred)
                key = (name, panel, a.role, b.role)
                shifts[key].append(e)
                panels[panel].append((day, key, e, y, pred))
    for day, flow in counts.items():
        print('flow', day, dict(flow))
    print('deletions', dict(trials))
    for panel, values in panels.items():
        rows = []
        for day, key, e, y, pred in values:
            losses = [abs(x-y) for x in pred]
            losses.append(mean(abs(adjust(pred[0], s)-y) for s in shifts[key]))
            rows.append((day, losses))
        summarize(panel, rows)
        if mode == 'main' and panel in ('steady', 'solo'):
            for d in counts:
                summarize(panel+' '+d, [v for v in rows if v[0] == d])
                summarize(panel+' omit '+d, [v for v in rows if v[0] != d])
            for s in (-1, 1):
                summarize(panel+' sign '+str(s), [v for v, c in zip(rows, values) if s*c[2] > 0])
            if panel == 'steady':
                summarize('later', [v for v, c in zip(rows, values) if c[3] > .15])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for name, loader in [('S04', tags), ('S62R', hydrophones)]:
        files = list(loader(root))
        for mode in (['main', 'ties', 'inclusive'] if name == 'S04' else ['main', 'ties']):
            audit(name, files, mode)
