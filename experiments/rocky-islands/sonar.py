#!/usr/bin/env python3
"""The judge of rule 2: how strongly the ground answers a ship's sonar at each place.

    python3 sonar.py judge.csv recorders.csv FOLDER > sonar_files.csv        reads (and fetches, if they are not in FOLDER yet) the files that judge.csv lists. Nothing but Python's own library is needed
    python3 sonar.py places sonar_files.csv [250] > sonar.csv        one strength a place

A multibeam sonar sends a fan of sound across the ship's way and stores for each beam where it met the ground and how strong the answer was (here at 30 kHz: EM300 of the Hi'ialakai, EM302 of the Okeanos Explorer).
Most files are in the Generic Sensor Format (GSF, .mb121). Of each ping we take the position, the heading, and of each beam depth, distance across and along the ship's way and the strength (mean amplitude, in dB, as the sonar stored it).
The three of 2016 are raw files of the sonar (Kongsberg .all, .mb58), because the GSF files of these passes hold no strength. There the soundings stand in the datagrams X (XYZ 88) and the position, twice a second or so, in the datagrams P. A ping gets the place between the two positions around it.
1. Taken are beams that hit the ground within 250 m of a recorder of the place and are not marked as unusable.
2. A plane is laid through these soundings. The angle that counts is the one between the beam and the upright on that plane, 20 to 65 degrees. Straight down the answer is a mirror's, at the edge of the fan it is weak.
3. By Lambert's law a rough ground answers with the square of the cosine of this angle. Many sonars take that off by themselves as they record. So it is not assumed here but measured: the beams of a place in a file are put into steps of 5 degrees, each worth the middle of its beams (10 or more), and for each ship one line in 20 log10(cos angle) is laid through all of them, every place in every file at a level of its own (least squares). A slope of 1 is Lambert's law untouched, 0 says that the sonar has taken it off.
4. The strength of a place in one file is its level on that line at 45 degrees, from 50 beams or more. That of one ship is the middle of its files.
5. The raw files of 2016 and the GSF files of 2017 count as two sonars, because we do not know whether their strengths were treated alike. Each of them is set to the scale of the Hi'ialakai at the place that both passed, 2016 at Tinian and 2017 at Howland: the difference there is taken off. A place that two passed gets the mean of both.
The table of the files holds the same for beams within 100 m and within 500 m. They have no vote: rule 2 takes 250 m.
"""
import csv, datetime, gzip, itertools, math, os, struct, sys, urllib.request
from statistics import median

NEAR, LOW, HIGH, LEAST, STEP = (250, 100, 500), 20, 65, 50, 10
TIE = {"Tinian": [(15.04, 145.7563)]}                                               # recorder tinian_a_07. No sound of it is in the test, it only sets the two ships to one scale
FIELDS = {1: ("depth", "u"), 2: ("across", "i"), 3: ("along", "i"), 5: ("angle", "i"), 6: ("calibrated", "i"), 7: ("relative", "u"), 16: ("flags", "u"), 4: ("time", "u")}


def records(f):
    """Kind and content of each record."""
    while True:
        h = f.read(8)
        if len(h) < 8: return
        n, k = struct.unpack(">II", h)
        if k >> 31: f.read(4)
        yield k & 0xFFF, f.read(n)


def pings(f):
    """Longitude, latitude, heading and the arrays of each ping."""
    version, scale = 2., {}
    for kind, b in records(f):
        if kind == 1: version = float(b[:12].split(b"\0")[0].decode("ascii", "replace").split("v")[-1].strip() or 2)
        if kind != 2: continue
        lon, lat, n, _, bad = struct.unpack(">iiHHH", b[8:22]); heading = struct.unpack(">H", b[30:32])[0] / 100; p = 56 if version >= 3.01 else 42; A = {}
        while p + 4 <= len(b):
            h = struct.unpack(">I", b[p:p + 4])[0]; k, size = h >> 24, h & 0xFFFFFF; d = b[p + 4:p + 4 + size]; p += 4 + size
            if k == 100:
                for i in range(struct.unpack(">I", d[:4])[0]): c, m, o = struct.unpack(">Iii", d[4 + 12 * i:16 + 12 * i]); scale[c >> 24] = m, o
            elif k in FIELDS and n and size // n in (1, 2, 4):
                name, sign = FIELDS[k]; w = size // n; c = {1: "b", 2: "h", 4: "i"}[w]; v = struct.unpack(f">{n}{c if sign == 'i' else c.upper()}", d[:n * w]); m, o = scale.get(k, (1, 0)) if k != 16 else (1, 0); A[name] = [x / m - o for x in v]
        if not bad & 1 and n and "depth" in A and "across" in A: yield lon / 1e7, lat / 1e7, heading, A


def raw(f):
    """The same from a raw file. A ping waits until the next position is there."""
    P, wait = [], []

    def place(t, last=False):
        while wait and (last or wait[0][0] <= t): q, heading, A = wait.pop(0); (a, x, y), (b, u, v) = P[0], P[-1]; w = min(1., max(0., (q - a) / (b - a))) if b > a else 1.; yield x + w * (u - x), y + w * (v - y), heading, A
    while len(h := f.read(4)) == 4:
        d = f.read(struct.unpack("<I", h)[0])
        if len(d) < 16 or d[0] != 2: break
        day, ms = struct.unpack("<II", d[4:12]); t = datetime.date(day // 10000, day // 100 % 100, day % 100).toordinal() * 86400 + ms / 1e3
        if d[1] == 0x50 and d[32] & 0x80: lat, lon = struct.unpack("<ii", d[16:24]); P = P[-1:] + [(t, lon / 1e7, lat / 2e7)]; yield from place(t)                        # the position system in use
        if d[1] == 0x58: heading, n = struct.unpack("<H", d[16:18])[0] / 100, struct.unpack("<H", d[24:26])[0]; B = list(zip(*struct.iter_unpack("<fffHBbBbh", d[36:36 + 20 * n]))); wait.append((t, heading, dict(depth=B[0], across=B[1], along=B[2], flags=[int(i > 127 or c < 0) for i, c in zip(B[6], B[7])], relative=[v / 10 for v in B[8]])))
    if P: yield from place(0., True)


def plane(P):
    """Least squares: depth = a east + b north + c."""
    n = len(P); s = lambda f: sum(map(f, P)); M = [[s(lambda q: q[0] * q[0]), s(lambda q: q[0] * q[1]), s(lambda q: q[0])], [0, s(lambda q: q[1] * q[1]), s(lambda q: q[1])], [0, 0, n]]; M[1][0], M[2][0], M[2][1] = M[0][1], M[0][2], M[1][2]; y = [s(lambda q: q[0] * q[2]), s(lambda q: q[1] * q[2]), s(lambda q: q[2])]
    for i in range(3):
        j = max(range(i, 3), key=lambda r: abs(M[r][i])); M[i], M[j], y[i], y[j] = M[j], M[i], y[j], y[i]
        for r in range(i + 1, 3): f = M[r][i] / M[i][i]; M[r] = [a - f * b for a, b in zip(M[r], M[i])]; y[r] -= f * y[i]
    x = [0.] * 3
    for i in (2, 1, 0): x[i] = (y[i] - sum(M[i][k] * x[k] for k in range(i + 1, 3))) / M[i][i]
    return x


def one(path, spots):
    """All soundings of a file near each place: east, north, depth, beam as a direction, strengths, distance from the recorder."""
    out = {p: [] for p in spots}
    with (gzip.open if open(path, "rb").read(2) == b"\x1f\x8b" else open)(path, "rb") as f:
        for lon, lat, heading, A in (raw if ".all" in os.path.basename(path) else pings)(f):
            c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
            for place, S in spots.items():
                if min(abs(lat - y) for y, _ in S) > .06: continue
                for i, (z, y) in enumerate(zip(A["depth"], A["across"])):
                    if not z or int(A.get("flags", [0] * len(A["depth"]))[i]) & 1: continue
                    x = A["along"][i] if "along" in A else 0.; e, n = x * s + y * c, x * c - y * s; far = [math.hypot((((lon - b + 180) % 360) - 180) * 111320 * math.cos(math.radians(a)) + e, (lat - a) * 110574 + n) for a, b in S]
                    if min(far) <= max(NEAR): out[place].append(((((lon - S[0][1] + 180) % 360) - 180) * 111320 * math.cos(math.radians(S[0][0])) + e, (lat - S[0][0]) * 110574 + n, z, e, n, A["calibrated"][i] if "calibrated" in A else math.nan, A["relative"][i] if "relative" in A else math.nan, min(far)))
    return out


def fetch(url, folder):
    path = os.path.join(folder, url.rsplit("/", 1)[-1])
    if not os.path.exists(path): urllib.request.urlretrieve(url, path + ".part"); os.replace(path + ".part", path)
    return path


def files(judge, recorders, folder):
    spots = {}; [spots.setdefault(r["place"], []).append((float(r["lat"]), float(r["lon"]))) for r in csv.DictReader(open(recorders))]; spots |= TIE; o = csv.writer(sys.stdout, lineterminator="\n"); o.writerow("ship file near_m place beams depth_m slope beams_20_65 calibrated_or_relative".split() + [f"{q}_{a}" for a in range(0, 75, 5) for q in ("db", "beams")])
    for r in csv.DictReader(open(judge)):
        for (place, Q), near in itertools.product(one(fetch(r["link"], folder), {p: spots[p] for p in r["places"].split("; ")}).items(), NEAR):
            P = [q for q in Q if q[7] <= near]
            if len(P) < LEAST: o.writerow([r["ship"], r["file"], near, place, len(P)]); continue
            a, b, c = plane(P); up = (a, b, 1.); size = math.sqrt(a * a + b * b + 1); kind = 5 if sum(q[5] == q[5] for q in P) else 6; B = {}
            for q in P:
                d = math.sqrt(q[3] ** 2 + q[4] ** 2 + q[2] ** 2); t = math.degrees(math.acos(min(1., abs(-q[3] * up[0] - q[4] * up[1] + q[2]) / d / size))); v = q[kind]
                if v == v: B.setdefault(int(t // 5) * 5, []).append(v)
            o.writerow([r["ship"], r["file"], near, place, len(P), round(c), f"{math.degrees(math.atan(math.hypot(a, b))):.1f}", sum(len(v) for k, v in B.items() if LOW <= k < HIGH), ("calibrated", "relative")[kind - 5]] + [x for k in range(0, 75, 5) for x in ((f"{median(B[k]):.2f}", len(B[k])) if k in B else ("", ""))]); sys.stdout.flush()


def lines(R):
    """For each ship the slope of strength against 20 log10(cos angle), and for each place in each file its level at 45 degrees."""
    G, far = {}, lambda k: 20 * math.log10(math.cos(math.radians(k + 2.5)) / math.cos(math.radians(45)))
    for r in R:
        v = [(far(k), float(r[f"db_{k}"])) for k in range(LOW, HIGH, 5) if int(r[f"beams_{k}"] or 0) >= STEP]
        if v and int(r["beams_20_65"]) >= LEAST: G[r["ship"], r["place"], r["file"]] = v
    slope, mean = {}, lambda v: sum(v) / len(v)
    for ship in {k[0] for k in G}: d = [(x - mean([a for a, _ in v]), y - mean([b for _, b in v])) for k, v in G.items() if k[0] == ship for x, y in v]; slope[ship] = sum(x * y for x, y in d) / (sum(x * x for x, _ in d) or 1)
    return slope, {k: mean([y - slope[k[0]] * x for x, y in v]) for k, v in G.items()}


def places(table, near=NEAR[0]):
    slope, L = lines([r for r in csv.DictReader(open(table)) if r.get("beams_20_65") and int(r["near_m"]) == int(near)]); S = {}; [S.setdefault((p, s), []).append(v) for (s, p, _), v in L.items()]; S = {k: median(v) for k, v in S.items()}; P = sorted({p for p, _ in S}); first = "Hi'ialakai"; ships = [first] + sorted({s for _, s in S} - {first}); off = {}
    for s in ships: d = [S[p, s] - S[p, first] for p in P if (p, s) in S and (p, first) in S]; off[s] = sum(d) / len(d) if d else 0.
    o = csv.writer(sys.stdout, lineterminator="\n"); name = lambda s: s.lower().replace("'", "").replace(" explorer", "").replace(" ", "_"); o.writerow(["place", "strength_db"] + [name(s) + k for k in ("_db", "_more_db", "_slope") for s in ships])
    for p in P: v = [S[p, s] - off[s] for s in ships if (p, s) in S]; o.writerow([p, f"{sum(v) / len(v):.2f}"] + [f"{S[p, s]:.2f}" if (p, s) in S else "" for s in ships] + [f"{off[s]:.2f}" for s in ships] + [f"{slope[s]:.2f}" if s in slope else "" for s in ships])


if __name__ == "__main__": places(*sys.argv[2:4]) if sys.argv[1] == "places" else files(*sys.argv[1:4])
