"""Predict one departure with fixed later-ship calibration. No track or audio export."""
import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
import re
import sys
import tarfile

import numpy as np
from pypdf import PdfReader
import soundfile as sf

PRIMARY = "153956"
FILES = {
    PRIMARY: "e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724",
    "151956": "eecfd36f355730c34c118135b0f8c4e6916ca791cebfc255b37c1ab88f7565ad",
}
I, J = np.array(list(combinations(range(4), 2))).T
RATE, STEP = 16000, 80000


def checked(data, digest):
    if sha256(data).hexdigest() != digest:
        raise ValueError("input digest mismatch")
    return data


def centres(folder):
    pdf = checked((folder / "AR040.pdf").read_bytes(),
                  "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87")
    lines = PdfReader(BytesIO(pdf)).pages[5].extract_text().splitlines()
    row, = (line for line in lines if line.startswith("BLE"))
    fields = re.findall(r"(\d+)°\s*(\d+\.\d+)’\s*([NW])", row)
    assert "".join(k for _, _, k in fields) == "NWNW"
    a, b, c, d = [(int(g)+float(m)/60) * (1 if k == "N" else -1) for g, m, k in fields]
    return (a, b), (c, d)


def navigation(folder):
    with tarfile.open(folder / "AR40_nav.tar.gz") as bag:
        raw = checked(bag.extractfile("AR40/611086/data/AR40_bestres.geoCSV").read(),
                      "30caf6ccb9e0b9d3dc6757b614d1da0faf120ba2bf461c13b587716dc7873528")
    fixes = {}
    midnight = datetime(2019, 10, 28)
    for row in csv.reader(s for s in StringIO(raw.decode()) if s.startswith("2019-10-28")):
        if row[3] in ("1", "2", "4", "5"):
            lat, lon = float(row[2] or "nan"), float(row[1] or "nan")
            if abs(lat) <= 90 and abs(lon) <= 180:
                second = (datetime.fromisoformat(row[0].removesuffix("Z"))-midnight).total_seconds()
                fixes.setdefault(second, (lat, lon))
    return np.array([(t, *fixes[t]) for t in sorted(fixes)]).T


def expected(nav, centre, t):
    times, lat, lon = nav
    dy = np.radians(lat-centre[0])
    dx = np.radians(lon-centre[1])*np.cos(np.radians(centre[0])+dy/2)
    east, north = [6371000 * np.interp(t, times, v) for v in (dx, dy)]
    j = np.searchsorted(times, t).clip(1, len(times)-1)
    valid = ((t >= times[0]) & (t <= times[-1]) &
             ((times[j]-times[j-1] <= 2) | (times[j] == t) | (times[j-1] == t)))
    return (np.where(valid, np.hypot(east, north), np.nan),
            np.where(valid, np.degrees(np.arctan2(east, north)) % 360, np.nan))


def wrap(x):
    return (x + 180) % 360 - 180


def axes(lean, toward):
    a, b = np.radians([lean, toward])
    up = np.array([np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)])
    x = np.array([1., 0., 0.]) - up[0]*up
    x /= np.linalg.norm(x)
    return np.column_stack((x, np.cross(up, x), up))


def angles(u, lean, toward):
    x, y, z = (u @ axes(lean, toward)).T
    return np.degrees(np.arctan2(y, x)), np.degrees(np.arcsin(np.clip(z, -1, 1)))


def grid(az, el):
    az, el = np.radians([az, el])
    return np.column_stack((np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)))


def local(u):
    a = np.cross(u, [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0])
    a /= np.linalg.norm(a)
    p, q = np.meshgrid(*[np.radians(np.arange(-5, 5.1, .5))]*2)
    v = u + p.reshape(-1, 1)*a + q.reshape(-1, 1)*np.cross(u, a)
    return v / np.linalg.norm(v, axis=1)[:, None]


# Following T-3158 ships.py, use all six baselines and no navigation in steering.
def steer(cross, freq, arms, ends):
    def phasors(u):
        delay = np.zeros((len(u), 4))
        delay[:, ends] = -u * arms / 1500.
        phase = (delay[:, J]-delay[:, I])[:, :, None] * (2j*np.pi*freq)
        return np.exp(phase).reshape(len(u), -1)

    az, el = np.meshgrid(np.arange(-180, 180, 4), np.arange(-88, 90, 4), indexing="ij")
    coarse = grid(az.ravel(), el.ravel())
    vec = cross.reshape(len(cross), -1)
    best = np.argmax((phasors(coarse) @ vec.T).real, axis=0)
    for i, spectrum in zip(best, vec):
        fine = local(coarse[i])
        agreement = (phasors(fine) @ spectrum).real / len(spectrum)
        k = np.argmax(agreement)
        yield (*fine[k], agreement[k])


def measure(path, sha, arms=(.487, .488, .504), ends=(1, 3, 0), band=(400, 3500)):
    checked(path.read_bytes(), sha)
    n = 1024
    f = np.fft.rfftfreq(n, 1/RATE)
    select = (f >= band[0]) & (f <= band[1])
    frames = np.arange(0, STEP-n, n//2)[:, None] + np.arange(n)
    cross = []
    with sf.SoundFile(path) as stream:
        if (stream.format, stream.channels, stream.samplerate) != ("FLAC", 4, RATE):
            raise ValueError("unexpected audio format")
        for _ in range(len(stream)//STEP):
            x = stream.read(STEP, dtype="float64").T
            spectra = np.fft.rfft(x[:, frames] * np.hanning(n), axis=2)[:, :, select]
            v = (spectra[J]*spectra[I].conj()).mean(axis=1)
            cross.append(v / (abs(v)+1e-20))
    times = 5*np.arange(len(cross)) + 2.5
    return np.column_stack((times, list(steer(np.array(cross), f[select], arms, ends))))


def controls():
    assert wrap(1.-359.) == 2.
    basis = axes(1.7, 125)
    assert np.allclose(basis.T @ basis, np.eye(3))
    # Construct channel times separately, in physical channel order.
    truth = np.array([[1., 0., 0.], [0., -1., 0.], [.36, .48, .8]])
    x, y, z = truth.T
    times = np.column_stack((-.504*z, -.487*x, x*0, -.488*y)) / 1500
    freq = np.arange(30, 220)*RATE/1024
    spectrum = np.exp(-2j*np.pi*times[:, :, None]*freq)
    cs = spectrum[:, J]*spectrum[:, I].conj()
    result = np.array(list(steer(cs, freq, [.487, .488, .504], [1, 3, 0])))
    assert np.all(np.sum(result[:, :3]*truth, axis=1) > np.cos(np.radians(.5)))
    beta, el = angles(grid(np.array([110.6, 112.6]), [20, 30]) @ basis.T, 1.7, 125)
    assert np.allclose(wrap(beta-111.6), [-1, 1]) and np.allclose(el, [20, 30])
    t = np.array([0, 1, 4, 5])
    r, _ = expected((t, t*0., t*.001), (0., 0.), np.array([.5, 2., 4.]))
    assert abs(r[0]-55.59746) < .001 and np.isnan(r[1]) and np.isfinite(r[2])


def evaluate(label, data, nav, centre, start, clock=7, lean=1.7):
    second, x, y, z, score = data.T
    beta, el = angles(data[:, 1:4], lean, 125)
    distance, track = expected(nav, centre, start + second - clock)
    eligible = (distance >= 500) & (distance <= 5000)
    keep = eligible & (score > .65)
    print(label, "blocks nav eligible accepted", len(data), np.isfinite(distance).sum(),
          eligible.sum(), keep.sum())
    if not keep.any():
        print("  no test")
        return
    heard = beta[keep] - 111.6
    target = track[keep]
    def error(reference):
        return np.median(abs(wrap(heard-reference)))
    span = np.max(abs(wrap(target[:, None]-target)))
    med = error(target)
    rotated = [error(target-r) for r in (90, -90, 180)]
    reverse = error(target[::-1])
    constant = error(target[len(target)//2])
    print("  median abs deg %.3f within 15 %d/%d median elevation %.3f span %.3f" %
          (med, sum(abs(wrap(heard-target)) <= 15), len(heard), np.median(el[keep]), span))
    ok = med <= 15 and min(rotated)-med >= 30
    dynamic = span >= 20 and min(reverse, constant)-med >= 5
    print("  rotated +90 -90 180 %.3f %.3f %.3f reverse %.3f constant %.3f" %
          (*rotated, reverse, constant))
    print("  fixed", bool(ok) if len(heard) >= 8 else "untested",
          "variation", bool(dynamic) if len(heard) >= 8 else "untested")


def main(audio, folder):
    controls()
    release, bottom = centres(folder)
    nav = navigation(folder)
    def run(stamp, band=(400, 3500)):
        path = audio / f"AMAR705.20191028T{stamp}Z.flac"
        return measure(path, FILES[stamp], band=band), sf.info(path).duration
    start = 15*3600+39*60+56
    a, duration = run(PRIMARY)
    evaluate("primary", a, nav, bottom, start)
    evaluate("context", run("151956")[0], nav, bottom, start-1200)
    evaluate("release", a, nav, release, start)
    for clock in (0, -3, 17):
        evaluate(f"clock{clock:+}", a, nav, bottom, start, clock=clock)
    evaluate("no tilt", a, nav, bottom, start, lean=0)
    for band in [(400, 1500), (1500, 3500)]:
        evaluate(f"{band[0]}-{band[1]}", run(PRIMARY, band)[0], nav, bottom, start)
    first = a[:, 0] < duration/2
    evaluate("first half", a[first], nav, bottom, start)
    evaluate("second half", a[~first], nav, bottom, start)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
