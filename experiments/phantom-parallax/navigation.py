"""Read two UTC GGA feeds without logging coordinates."""
from functools import reduce
from hashlib import sha256
from operator import xor
from urllib.request import urlopen

import numpy as np

BASE = ('https://www.ncei.noaa.gov/data/oceans/archive/arc0111/0165987/3.3/'
        'data/0-data/OS-0_2017-09-05-202036/NAV/')
FEEDS = {
    'Furuno-GP170-GPGGA': (5396, '134a287ad881e7e3c40f699ec211ebd3a20e0d81a58b82f421d9de9af4ffa468'),
    'GP150-DEGGA': (5388, '63decf5f449200571a7878ea59c3270d990426d322b04617bf821711eed71c24'),
}


def degrees(v):
    whole, minutes = divmod(float(v), 100)
    return whole+minutes/60


def gps(folder, name):
    n, digest = FEEDS[name]
    path = folder / (name+'-RAW_20170719-000001.Raw')
    if not path.exists():
        with urlopen(BASE+path.name, timeout=120) as r:
            b = r.read()
        if sha256(b).hexdigest() != digest:
            raise ValueError(name)
        path.write_bytes(b)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(name)
    rows = []
    for line in raw.splitlines():
        line = line.replace(b'\x00', b'')
        if not b'07/19/2017,00:29:' <= line < b'07/19/2017,02:02:':
            continue
        packet = line.split(b',', 2)[2]
        body, checksum = packet[1:].split(b'*')
        tag, utc, lat, ns, lon, ew, fix, sats, hdop, *_ = body.split(b',')
        sec = int(utc[:2])*3600+int(utc[2:4])*60+float(utc[4:])
        if not 1800 <= sec <= 7200:
            continue
        assert packet.startswith(b'$') and reduce(xor, body, 0) == int(checksum, 16)
        assert ns == b'N' and ew == b'W' and fix == b'1' and tag == name.split('-')[-1].encode()
        rows.append((sec, degrees(lat), -degrees(lon), float(hdop)))
    t, y, x, hdop = np.array(rows).T
    assert len(t) == n and t[0] == 1800 and t[-1] == 7200 and set(np.diff(t)) == {1, 2}
    print(name, 'fixes / gaps', n, 5401-n, 'HDOP range', hdop.min(), hdop.max())
    # Local tangent approximation on WGS84
    phi = np.deg2rad(y.mean())
    e2, a = .00669437999014, 6378137.
    d = 1-e2*np.sin(phi)**2
    east = a/np.sqrt(d)*np.cos(phi)*np.deg2rad(x-x[0])
    north = a*(1-e2)/d**1.5*np.deg2rad(y-y[0])
    return t, np.column_stack([east, north])


def interp(t, xy, query):
    assert np.min(query) >= t[0] and np.max(query) <= t[-1]
    return np.column_stack([np.interp(query, t, v) for v in xy.T])


def tow(fixes, drift=(-.36, .04)):
    t, ground = fixes
    water = ground-(t-t[0])[:, None]*drift
    arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(water, axis=0), axis=1))]
    keep = np.r_[True, np.diff(arc) > 0]

    def at(sec):
        distance = np.interp(sec, t, arc)
        front, rear = [interp(arc[keep], water[keep], distance-d) for d in (350.31, 386.87)]
        heading = np.degrees(np.arctan2(*(front-rear).T)) % 360
        return (front+rear)/2, heading

    return at
