"""T-5018. Replay the two T-748 joins. Keep the original waveform after a split."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt
import soundfile as sf

from inputs import rows, CLIPS, LINES
from cases import keys

FS = 120000
FILTER = butter(4, [2000, 24000], btype='bandpass', fs=FS, output='sos')


def confirmed(signal, marks):
    """Channel-one gate only, before drawing the 15 original sample positions."""
    hits = 0
    for t in marks:
        left, right = round((t-.05)*FS), round((t+.05)*FS)
        if left < 0 or right > len(signal):
            continue
        env = np.abs(hilbert(sosfiltfilt(FILTER, signal[left:right])))
        p = 5760 + int(np.argmax(env[5760:6241]))
        hits += env[p] >= 6*max(np.median(env), 1e-12) and abs((left+p)/FS - t) <= .001
    return hits >= .8 * len(marks)


def marks(r, original):
    n = int(r['nClicks'])
    assert 1 <= n <= 40
    at = float(r['TsTo']) - float(original['TsTo'])
    gaps = [float(r[f'ICI{i}']) for i in range(1, n)]
    return .5 + at + np.cumsum([0.] + gaps)


def table_median(r):
    ipis = (float(r[f'IPI{i}'] or 0) for i in range(1, int(r['nClicks'])+1))
    good = [x for x in ipis if 0 < x < 100]
    return float(np.median(good)) if good else None


@dataclass(frozen=True)
class View:
    line: int
    part: int
    clip: int
    component: int
    focal: int
    n: int
    table: float | None
    audio: float | None
    flag: str
    clipped: int
    anchors: frozenset
    fits: bool

    @property
    def key(self):
        return f'S19A:{self.line}:clip{self.clip}'

    @property
    def paired(self):
        return self.focal in (0, 1) and None not in (self.table, self.audio)

    @property
    def discrepancy(self):
        return abs(self.audio - self.table)

    @property
    def group(self):
        if not self.paired:
            return 'absent'
        d = self.discrepancy
        return 'agree' if d <= .1 else 'small' if d <= .25 else 'large'


def measure(ipi, signal, clip, line, component, original, part, row):
    cues = marks(row, original)
    clicks, out = ipi.measure(signal, FS, cues, len(cues))
    anchors = set()
    for c, t in zip(clicks, cues, strict=True):
        if c is None:
            raise RuntimeError('Missing filter context')
        # Recover the discrete peak, correcting the floating mark origin.
        sample = round(t*FS) + round((c['time']-t)*FS)
        assert abs(c['time']*FS - sample) <= .500001
        anchors.add(int(sample))
    return View(line, part, clip, component, int(float(row['Focal'])),
                len(cues), table_median(row), out['ipi'], out['conf'], out['n_clipped'],
                frozenset(anchors), abs(len(signal)/FS-1-float(row['Duration'])) <= 2/FS)


def mapping(a):
    first = {}
    for i in LINES:
        first.setdefault(a.original[i-2]['REC'], i)
    ordered = sorted(LINES, key=lambda i: (first[a.original[i-2]['REC']],
                                           int(a.original[i-2]['Whale']), i))
    mapper = dict(zip((c for c in CLIPS if c != 1390), ordered, strict=True))
    assert a.ipi.sequence_map(a.s07, a.original) == [(c, mapper.get(c)) for c in CLIPS]
    spans, seen, small = [], set(), set()
    durations = np.array([float(r['Duration']) for r in a.original])
    multi = missing = 0
    for c in CLIPS:
        meta = sf.info(a.s07 / f'{c}.wav')
        assert (meta.samplerate, meta.channels) == (FS, 2)
        d = meta.frames / FS - 1
        options = np.where((durations >= d - 2/FS) & (durations <= d + 2/FS))[0] + 2
        multi += len(options) > 1
        missing += len(options) == 0
        if len(options) == 1 and options[0] not in seen:
            seen.add(int(options[0]))
            row = a.original[options[0]-2]
            if confirmed(sf.read(a.s07 / f'{c}.wav')[0][:, 0], marks(row, row)):
                assert mapper.get(c) == options[0]
                small.add(c)
        if c in mapper:
            original = a.original[mapper[c]-2]
            assert abs(d - float(original['Duration'])) <= 2/FS
            start = Fraction(original['TsTo']) - Fraction(1, 2)
            spans.append((start, start + Fraction(meta.frames, FS), c))
    component, last, groups = 0, None, {}
    for start, end, c in sorted(spans):
        if last is None or start >= last:
            component += 1
            last = end
        last = max(last, end)
        groups[c] = component
    print('Duration options none / several / unique rows / confirmed',
          missing, multi, len(seen), len(small))
    print('Mapped clips / components / largest component',
          len(mapper), component, max(Counter(groups.values()).values()))
    letters = rows(a.experiments / 'coda-two-listeners/letters.csv')
    overload = [int(r['clip']) for r in letters if int(r['overloaded'])]
    assert set(overload) <= mapper.keys()
    print('T-3608 overloaded clicks / affected clips / Focal 0 clips',
          len(overload), len(set(overload)),
          sum(float(a.original[mapper[c]-2]['Focal']) == 0 for c in set(overload)))
    return mapper, groups, small


def evaluate(a, mapper, groups, versions, channels=(0, 1)):
    data = defaultdict(list)
    for clip, line in mapper.items():
        x, rate = sf.read(a.s07 / f'{clip}.wav', always_2d=True)
        assert rate == FS
        original = a.original[line-2]
        for ch in channels:
            for part, r in enumerate(versions[line], 1):
                v = measure(a.ipi, x[:, ch], clip, line, groups[clip], original, part, r)
                data[ch].append(v)
    return data


def recover(a, original, small):
    def frame(subset):
        return [(v.key, v.focal, v.discrepancy) for v in subset if v.paired]
    sample = [v for v in original if v.clip in small]
    maps = keys(frame(sample), frame(original), {k for k in a.reads if k < 100})
    return maps
