"""Public DCLDE fixes and ETOPO 2022 tile. No precise positions printed."""
import csv
from hashlib import file_digest
import math
import urllib.request
from itertools import combinations

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt
import soundfile as sf

GPS = 'DCLDE_SetteGPS.csv'
TILE = ('https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/15s/'
        '15s_surface_elev_netcdf/ETOPO_2022_v1_15s_N30W165_surface.nc.ascii?z')
WAVE = '1706_20170719_004046_861.flac'
LOG = 'DCLDE_SetteArrayDepth.csv'
BASE = 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/'
PINS = {
    WAVE: 'd6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda',
    LOG: 'da68f6be018922bca7fb89643a2c19aff61c371fd1436429f4fbcc15d33f44df',
    GPS: '0c27a3c7333ede017bd360696229c64d2264fd8c2fb8bd138a30d6249b4a6f11',
    'box0.ascii': '43b73c577028e63ae9fc96aed703f92b2acc7a83bf034f8f1050bad360cb9b4d',
    'sid.ascii': 'e2a5525305fd7b003d04c15e2d9438c5038cf5d2fffa0ca711f8ee59a3bce85e',
}


def get(folder, name, url):
    f = folder/name
    path = f if f.exists() else f.with_suffix('.partial')
    if path != f:
        with urllib.request.urlopen(url, timeout=120) as source, path.open('wb') as out:
            while chunk := source.read(1024*1024):
                out.write(chunk)
    with path.open('rb') as data:
        if file_digest(data, 'sha256').hexdigest() != PINS[name]:
            raise ValueError(name)
    if path != f:
        path.replace(f)
    return f


def region(folder):
    files = get(folder, GPS, BASE+'metadata/'+GPS)
    times = ['7/19/2017 0:41:36', '7/19/2017 0:41:47']
    with files.open() as f:
        fixes = [r for r in csv.DictReader(f) if r['UTCTime'] in times]
    assert [r['UTCTime'] for r in fixes] == times
    (lat, lon), other = [[float(v[k]) for k in ('Latitude','Longitude')] for v in fixes]
    # Both bracketing positions are identical, including after interpolation.
    assert [lat, lon] == other
    i, j = math.floor((lat-15)*240), math.floor((lon+165)*240)
    url = TILE+''.join(f'%5B{v-128}:1:{v+128}%5D' for v in [i, j])
    sy = url.replace('_elev_netcdf', '_sid_netcdf').replace('_surface.nc', '_surface_sid.nc')

    def tile(name, url):
        lines = get(folder, name, url).read_text().splitlines()
        a = np.array([s.split(',')[1:] for s in lines if s.startswith('[')], float)
        x, y = [np.fromstring(lines[lines.index('z.'+k+'[257]')+1], sep=',') for k in ['lon', 'lat']]
        assert a.shape == (257, 257) and len(x) == len(y) == 257
        assert np.allclose(x, -165+(np.arange(j-128, j+129)+.5)/240, rtol=0, atol=1e-10)
        assert np.allclose(y, 15+(np.arange(i-128, i+129)+.5)/240, rtol=0, atol=1e-10)
        return a, x, y

    z, x, y = tile('box0.ascii', url)
    ids, _, _ = tile('sid.ascii', sy)
    assert np.all(z > -99999)
    mx = 6371000*np.radians(x-lon)*math.cos(math.radians(lat))
    my = 6371000*np.radians(y-lat)
    dist = np.hypot(my[:, None], mx)
    print('depth at ship cell m', -z[128, 128])
    minima = {}
    for radius in (2, 3, 5, 10, 20, 24):
        mask = dist <= 1000*radius
        d = -z[mask]
        assert np.all((d > 0) & (d < 12000))
        print(radius, 'km count', d.size, 'min/median/max', d.min(), np.median(d), d.max(),
              'source IDs', np.unique(ids[mask], return_counts=True))
        minima[radius] = d.min()
    return minima


def depths(folder):
    keys = [f'7/19/2017 0:41:{s}' for s in (44, 45, 46)]
    with get(folder, LOG, BASE+'metadata/'+LOG).open() as f:
        rows = [r for r in csv.DictReader(f) if r['UTCTime'] in keys]
    assert [r['UTCTime'] for r in rows] == keys
    log = np.array([[float(r[k]) for k in ('InlineDepth', 'EndDepth')] for r in rows])
    assert np.isfinite(log).all()
    low, high = log.min(axis=0)-1, log.max(axis=0)+1
    print('depth envelopes m (front, rear)', low, high)
    return low, high, region(folder)


RATE = 500000
# Inputs from #3908 on phones 5 and 3. Other centers come from audio.
ANCHORS = [(58.241314, 58.241540), (58.271170, 58.271592), (58.286688, 58.287268)]
# Same-phone gaps in ms from #4058. Used only as a check.
EXPECTED = [[35.998, 35.850, 35.606, 30.052, 29.904, 29.856],
            [52.862, 52.682, 52.498, 45.728, 45.552, 45.374],
            [16.864, 16.832, 16.892, 15.676, 15.648, 15.518]]


def timings(folder):
    origin = round(54.9*RATE)
    with sf.SoundFile(get(folder, WAVE, BASE+'1706_FLAC/'+WAVE)) as audio:
        assert (audio.channels, audio.samplerate, len(audio), audio.subtype) == (6, RATE, 60*RATE, 'PCM_16')
        audio.seek(origin)
        raw = audio.read().T
    rms = np.sqrt(np.mean(raw**2, axis=1))
    print('last 5.1 s RMS', rms, 'rail counts', (abs(raw) >= 32767/32768).sum(axis=1))
    assert np.all(rms > 0)
    y = sosfiltfilt(butter(4, [2500, 15000], 'bandpass', fs=RATE, output='sos'), raw)
    rows = []
    for t5, t3 in ANCHORS:
        centers = np.zeros(6, dtype=int)
        scores = []
        for near, t, others in [(5, t5, (0, 1)), (3, t3, (2, 4))]:
            p = centers[near] = round(t*RATE)-origin
            a = y[near, p-400:p+400]
            for k in others:
                span = 600 if k == 4 else 15500
                b = y[k, p-span-400:p+span+400]
                energy = np.r_[0., np.cumsum(b*b)]
                power = np.maximum(energy[800:]-energy[:-800], 1e-30)
                cos = correlate(b, a, mode='valid', method='fft')/np.sqrt((a@a)*power)
                best = int(cos.argmax())
                centers[k] = p+best-span
                scores.append(cos[best])
        assert min(scores) >= .5
        assert all(abs(raw[k, p-400:p+400]).max() < 32767/32768 for k, p in enumerate(centers))
        rows.append(centers+origin)
        print('centers (samples)', rows[-1], 'cosines', np.round(scores, 5))
    gaps = np.array([b-a for a, b in combinations(rows, 2)])
    assert np.max(abs(gaps-np.rint(np.array(EXPECTED)*500))) <= 1
    print('gaps ms', gaps/500)
    return np.array(rows)/RATE
