"""Reconstruct the detector-disagreement screen from #1600 and the hourly ZIP."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv
import datetime as dt
import hashlib
import io
import sys
import zipfile


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def verify(source, archive, manifest):
    # alitsvin/whales2human c14b613eaa10c27ad0e2dc7a7128647687c0b849
    for name, sha in [
        ('id_twoarrays_fetch.py', '281215afaf47ad0f4fb4653933e6dd65329ab6c1ceda7848f793fa6c8bc502f2'),
        ('id_twoarrays_hours.py', '435c61a2f06081a7373c1ab2cebe1d5bbd9c9721444178271cbb1fef2e91237e'),
        ('id-twoarrays.csv', 'c3cb5dac4a2608fefb151a50a1d8bd1658ab129385b212fe4bfbf4a278315dca'),
        ('adeon-onsets/metadata.csv', 'd72ead1f64412f0f57cc184269cc9eda6ebd449d3bd46c4a2795e5f9303459d3'),
    ]:
        assert digest((source/name).read_bytes()) == sha
    sys.path.insert(0, str(source.resolve()))
    from id_twoarrays_hours import FIG, HOUR, VETO, fetch

    with fetch.manifest.open() as f:
        spent = {fetch.stamp(r['first']).date() for r in csv.DictReader(f)}
    with (source/'adeon-onsets/metadata.csv').open() as f:
        pins = {r['path']: r['sha256'] for r in csv.DictReader(f)}
    assert digest(archive.read_bytes()) == pins[FIG]
    hours = []
    with zipfile.ZipFile(archive) as z:
        for dep in ('3', '4'):
            name, = [k for k in pins if 'ADEON'+dep in k and k.endswith('_BLE.csv')]
            data = z.read(name)
            assert digest(data) == pins[name]
            series = []
            for line, row in enumerate(csv.DictReader(io.StringIO(data.decode('latin1'))), 2):
                start = dt.datetime.strptime(row['Time(UTC)'], '%Y-%m-%d %H:%M')
                if start.date() in spent or not dt.date(2019, 10, 26) <= start.date() <= dt.date(2019, 11, 16):
                    continue
                labels = {k.split('(')[0]: v for k, v in row.items()}
                flag = labels['AutomatedSpermWhale']
                if flag in ('0', '1') and all(labels[k] == '0' for k in VETO):
                    series.append((start, line, flag))
            hours.append(series)

    files = [{k: fetch.stamp(k) for k in fetch.listing(u)} for u in ('384', '705')]
    bound = dt.timedelta(seconds=540)  # #1600 duty cycle
    candidates = []
    for t, i, x in hours[0]:
        for u, j, y in hours[1]:
            lo, hi = max(t, u), min(t, u)+HOUR
            if x == y or (hi-lo).total_seconds() < 150:
                continue
            left, right = [[k for k, v in group.items() if lo-bound < v < hi] for group in files]
            for a in left:
                for b in right:
                    ta, tb = files[0][a], files[1][b]
                    start = max(ta, tb)
                    if start.date() not in spent and start >= lo and abs(ta-tb) < bound:
                        candidates.append((a, b, hi, i, j, x, y))
    names = sorted({k for pair in candidates for k in pair[:2]})
    with ThreadPoolExecutor(4) as pool:
        duration = dict(zip(names, pool.map(fetch.duration, names)))
    assert max(duration.values()) < 540
    selected = []
    for a, b, hi, i, j, x, y in candidates:
        ta, tb = files[0][a], files[1][b]
        end = min(ta+dt.timedelta(seconds=duration[a]), tb+dt.timedelta(seconds=duration[b]))
        seconds = (end-max(ta, tb)).total_seconds()
        if end <= hi and seconds >= 150:
            selected.append((a, b, int((ta-tb).total_seconds()), seconds, i, j, x, y))
    with manifest.open() as f:
        expected = [(r['first'], r['second'], int(r['offset']), float(r['seconds']),
                     int(r['line3']), int(r['line4']), r['auto3'], r['auto4']) for r in csv.DictReader(f)]
    assert len(selected) == 30 and sorted(selected) == expected
    print('Verified 30 ordered intervals, worksheet lines and detector flags.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).with_name('id-asymmetric.csv'))
