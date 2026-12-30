"""Run #3908 on the same FLACs in two bands. Keep data outside Git."""
from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime, timedelta
from hashlib import file_digest
from pathlib import Path
import sys
import urllib.request
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from scipy.signal import butter

HERE = Path(__file__).resolve().parent
PINS = {n: h for h, n in (s.split() for s in (HERE/'audio.sha256').read_text().splitlines())}
CODE = {'detect.py': '36c1d24e839032fc0be06eec9ed984a67785f33a659e1c38fe73b84bf3c9adc6',
        'paths.py': '776079a3c0f01604ea46d37f7cfc2a54bb64c093843f191d5c8d8d99c35ac5eb'}
BASE = 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/'
TARGET = '1706_20170719_004046_861'
HIGH = butter(4, [18000, 45000], 'bandpass', fs=500000, output='sos')


def verify(path, digest):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(path.name)


def parent(folder):
    for name, digest in CODE.items():
        verify(folder/'parent'/name, digest)
    sys.path.insert(0, str(folder/'parent'))
    import detect
    import paths
    return detect, paths


def download(folder, name):
    path = folder/name
    if not path.exists():
        url = 'metadata/DCLDE2020%20DetectionData.xlsx' if name == 'NOAA.xlsx' else '1706_FLAC/'+name
        urllib.request.urlretrieve(BASE+url, path)
    verify(path, PINS[name])
    return path


def labels(folder):
    def dt(s):
        return datetime(1899, 12, 30) + timedelta(seconds=round(86400*float(s)))

    def sheet(index):
        data = ET.fromstring(f.read(f'xl/worksheets/sheet{index}.xml'))
        for row in data.findall('.//{*}row'):
            d = {}
            for c in row.findall('{*}c'):
                val = c.findtext('{*}v')
                if val is not None:
                    d[c.get('r').rstrip('0123456789')] = shared[int(val)] if c.get('t') == 's' else val
            yield d

    with ZipFile(download(folder, 'NOAA.xlsx')) as f:
        shared = [''.join(t.text or '' for t in s.iterfind('.//{*}t'))
                  for s in ET.fromstring(f.read('xl/sharedStrings.xml'))]
        wire = list(sheet(3))[2]
        events = [r for r in list(sheet(5))[1:] if r.get('D', '').isdigit()]
        species = {r['A']: r.get('C') for r in sheet(9) if 'A' in r}
    assert [species[k] for k in ('15', '46')] == ['Steno bredanensis', 'Physeter macrocephalus']
    assert [wire[k] for k in 'HJLNPR'] == ['0']*3+['12']*3
    table = {}
    for audio in PINS:
        if not audio.endswith('.flac'):
            continue
        name = Path(audio).stem
        start = datetime.strptime(name[5:20], '%Y%m%d_%H%M%S') - timedelta(seconds=1)
        end = start+timedelta(seconds=63)
        assert dt(wire['C']) < start < end < dt(wire['D'])
        hits = [r for r in events if dt(r['B']) < end and start < dt(r['C'])]
        ids = tuple(sorted(int(r['D']) for r in hits))
        for r in hits:
            assert dt(r['B']) <= start and end <= dt(r['C'])
            assert r['M'] == ('15' if int(r['D']) in (59, 76) else '46')
            assert r['N'] == r['O'] == 'NA'
        assert ids == ((59, 60) if name == TARGET else ((59,), (60,), (76,), (121,))[len(table)//3])
        table[name] = 0 if name == TARGET else ids[0]
    return table


def one(args):
    folder, name = args
    det, _ = parent(folder)
    path = download(folder, name+'.flac')
    det.FILES[name] = PINS[path.name]
    det.check(path)
    for label, band in [('low', det.BAND), ('high', HIGH)]:
        print(name, label, flush=True)
        dst = folder/label/(name+'.csv')
        with dst.with_suffix('.partial').open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(('set', 't', 'l1', 'l2', 'd', 'margin'))
            writer.writerows(det.measure(path, band))
        dst.with_suffix('.partial').replace(dst)


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve()
    for band in ['low', 'high']:
        (folder/band).mkdir(exist_ok=True)
    names = labels(folder)
    print(names, flush=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(one, [(folder, n) for n in [TARGET, *list(names)[:-1]]]))
