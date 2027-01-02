"""Reconstruct the nominal geometry and both timing choices from S08."""
from datetime import datetime, timedelta
from hashlib import file_digest
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt
import soundfile as sf

BASE = 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/'
BOOK = 'metadata/DCLDE2020%20DetectionData.xlsx'
FLAC = '1706_FLAC/1706_20170719_004046_861.flac'
PINS = {
    BOOK: 'ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c',
    FLAC: 'd6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda',
}
# The two anchor columns (5 and 3) are inputs. Others check the replay of #4218.
SAMPLES = np.array([[29122864, 29122800, 29122742, 29120770, 29120717, 29120657],
                    [29140863, 29140725, 29140545, 29135796, 29135669, 29135585],
                    [29149295, 29149141, 29148991, 29143634, 29143493, 29143344]])


def fetch(folder, key):
    path = folder / key.split('/')[-1].replace('%20', '_')
    temp = path if path.exists() else path.with_suffix('.partial')
    if temp != path:
        with urlopen(BASE+key, timeout=120) as src, temp.open('wb') as out:
            while block := src.read(1048576):
                out.write(block)
    with temp.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PINS[key]:
            raise ValueError('Unexpected release of '+key)
    if temp != path:
        temp.replace(path)
    return path


def geometry(folder):
    with ZipFile(fetch(folder, BOOK)) as book:
        sheets = ET.fromstring(book.read('xl/workbook.xml')).findall('.//{*}sheet')
        assert sheets[2].get('name') == '1706_Array'
        xml = ET.fromstring(book.read('xl/worksheets/sheet3.xml'))
        cells = {c.get('r'): c.findtext('{*}v') for c in xml.findall('.//{*}c')}
    start, end = [datetime(1899, 12, 30)+timedelta(days=float(cells[k])) for k in ('C3','D3')]
    assert start <= datetime(2017, 7, 19, 0, 41, 45) < end
    gps = np.array([float(cells[k+'3']) for k in 'GIKMOQ'])
    s = np.round(gps[::-1]-gps[-1], 2)
    assert np.array_equal(s, [0, 1, 1.96, 38.52, 39.52, 40.50])
    print('phones 5 to 0, metres', s)
    return s


def measure(folder):
    rate = 500000
    start = 549*rate//10
    with sf.SoundFile(fetch(folder, FLAC)) as f:
        assert (f.channels, f.samplerate, f.subtype, len(f)) == (6, rate, 'PCM_16', 60*rate)
        f.seek(start)
        raw = f.read().T
    rms = np.sqrt(np.mean(raw**2, axis=1))
    print('RMS 0 to 5', rms, 'rail counts', (abs(raw) >= 32767/32768).sum(axis=1))
    assert np.all(rms > 0)
    signal = sosfiltfilt(butter(4, [2500, 15000], 'bandpass', fs=rate, output='sos'), raw)

    def peak(ref, i, child, j, span):
        a = signal[ref, i-400:i+400]
        b = signal[child, j-span-400:j+span+400]
        energy = np.r_[0., np.cumsum(b*b)]
        cos = correlate(b, a, 'valid', method='fft')/np.sqrt(
            (a@a)*np.maximum(energy[800:]-energy[:-800], 1e-30))
        m = int(cos.argmax())
        return j+m-span, cos[m]

    def check(row, scores):
        print('samples 0 to 5', row+start, 'cosines', np.round(scores, 5))
        assert min(scores) >= .5
        assert all(abs(raw[k, i-400:i+400]).max() < 32767/32768 for k, i in enumerate(row))

    primary, aligned = [], []
    for known in SAMPLES:
        row = np.zeros(6, int)
        scores = []
        for ref, children in [(5, (0, 1)), (3, (2, 4))]:
            i = row[ref] = known[ref]-start
            for k in children:
                row[k], score = peak(ref, i, k, i, 600 if k == 4 else 15500)
                scores.append(score)
        check(row, scores)
        assert np.array_equal(row+start, known)
        primary.append(2*(row-row[5])[::-1])
        sets = []
        for ref in range(6):
            other = row.copy()
            scores = []
            for k in range(6):
                if k == ref:
                    continue
                other[k], score = peak(ref, row[ref], k, row[k], 125)
                scores.append(score)
            if ref == 5:
                before = [peak(5, row[5], k, row[k], 0)[1] for k in range(5)]
                print('inherited cosine to 5', np.round(before, 5))
            print('ref', ref, 'shifts us', 2*(other-row), 'min cos', round(min(scores), 6))
            check(other, scores)
            sets.append(2*(other-other[5])[::-1])
        aligned.append(sets)
    return np.array(primary), np.array(aligned)
