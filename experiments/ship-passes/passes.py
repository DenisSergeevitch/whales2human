#!/usr/bin/env python3
"""Closest approaches of ships to four recorders in 2015 and 2016, from the public ship tracks. Reads no click data. Needs numpy, pyogrio.

  python3 -I passes.py YEAR GulfOfMexico.gdb OUT.csv

GulfOfMexico.gdb comes out of AISVesselTracks2015.zip or AISVesselTracks2016.zip (NOAA and BOEM, MarineCadastre). A track is a line with a start and an
end time. The time at a point of the line is taken from the way covered, as if the ship kept its speed.
"""
import csv, math, struct, sys
import numpy as np, pyogrio, pyogrio.raw as raw

PLACES = {2015: {'MC-2015': (28.9789, -88.4681), 'N-2015': (28.629584, -88.523804), 'S-2015': (28.40758, -88.620502), 'W-2015': (28.391069, -88.996274)},
          2016: {'MC-2016': (28.9788, -88.4681), 'S-2016': (28.461833, -88.605)}}      # as printed in the two data sets
JOIN = 3 * 3600                          # a hole in the reception up to this long is bridged by a straight line
NEAR = 10.                               # km


def line(g):
    """vertices of a WKB multi line string"""
    n, o, out = struct.unpack_from('<I', g, 5)[0], 9, []
    for _ in range(n):
        k = struct.unpack_from('<I', g, o + 5)[0]; out.append(np.frombuffer(g, '<f8', 2 * k, o + 9).reshape(-1, 2)); o += 9 + 16 * k
    return np.concatenate(out)


def closest(p, t):
    """closest approach on straight pieces: km, time"""
    a, b = p[:-1], p[1:] - p[:-1]; q = (b ** 2).sum(1); u = np.where(q > 0, np.clip(-(a * b).sum(1) / np.where(q > 0, q, 1), 0, 1), 0)
    d = np.hypot(*(a + u[:, None] * b).T); i = int(np.argmin(d)); return float(d[i]), float(t[i] + u[i] * (t[i + 1] - t[i]))


def main():
    out = []; places = PLACES[int(sys.argv[1])]; path = sys.argv[2]
    for s, (la, lo) in places.items():
        w = math.cos(math.radians(la)); box = (lo - 1.1, la - 1., lo + 1.1, la + 1.); V = {}
        for layer in sorted(pyogrio.list_layers(path)[:, 0]):
            meta, _, geo, f = raw.read(path, layer=layer, bbox=box, columns=['MMSI', 'TrackStartTime', 'TrackEndTime', 'VesselType', 'Length'])
            F = dict(zip(meta['fields'], f)); a, b = (F[k].astype('datetime64[s]').astype('int64') for k in ('TrackStartTime', 'TrackEndTime'))
            for i in range(len(geo)):
                p = line(geo[i]); p = np.c_[(p[:, 0] - lo) * 111.32 * w, (p[:, 1] - la) * 111.2]
                way = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
                V.setdefault(int(F['MMSI'][i]), []).append((int(a[i]), int(b[i]), p, a[i] + (b[i] - a[i]) * (way / way[-1] if way[-1] > 0 else np.linspace(0, 1, len(p))), way[-1], int(np.nan_to_num(F['VesselType'][i])), float(np.nan_to_num(F['Length'][i]))))
        for m, q in V.items():
            q.sort(key=lambda x: x[0]); got = []
            for j, (a, b, p, t, way, typ, L) in enumerate(q):
                if len(p) > 1: d, x = closest(p, t); got.append((x, d, way / max(b - a, 60) * 3600 / 1.852, 'track', L, typ))
                if j and 0 < a - q[j - 1][1] <= JOIN:
                    e = np.array([q[j - 1][2][-1], p[0]]); kn = float(np.hypot(*(e[1] - e[0]))) / (a - q[j - 1][1]) * 3600 / 1.852
                    if 3 <= kn <= 40: d, x = closest(e, np.array([q[j - 1][1], a], float)); got.append((x, d, kn, 'bridge', L, typ))
            got = sorted(g for g in got if g[1] <= NEAR); last = -1e18
            groups = []
            for g in got:                                   # pieces of one passage: less than an hour apart
                if g[0] - last < 3600: groups[-1].append(g)
                else: groups.append([g])
                last = g[0]
            for g in groups: x = min(g, key=lambda z: z[1]); out.append((s, int(x[0]), m, round(x[1], 2), round(x[2], 1), x[3], x[4], x[5]))
    out.sort()
    with open(sys.argv[3], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['place', 'time', 'km', 'knots', 'from', 'length', 'type'])
        w.writerows(r[:2] + r[3:] for r in out if r[3] <= 6 and r[4] >= 5)          # vessel numbers are not kept
    for s in places: q = [r for r in out if r[0] == s]; print(s, len(q), 'approaches within 10 km,', sum(r[4] >= 5 for r in q), 'at 5 knots or more, of these', sum(r[4] >= 5 and r[3] <= 6 for r in q), 'within 6 km and', sum(r[4] >= 5 and r[3] <= 6 and r[5] == 'bridge' for r in q), 'over a hole in the reception')


if __name__ == '__main__': main()
