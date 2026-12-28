"""Fit one local north from the earlier AMAR384 file only. Output aggregates."""
from datetime import datetime
from hashlib import md5, sha256
from io import BytesIO
from pathlib import Path
import re
import sys
from types import ModuleType

import numpy as np
from pypdf import PdfReader
import soundfile as sf

ENGINE = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
FILES = {
    "152618": ("5065de2c1bce96de6c8266b832697e35",
               "f021f8b39aeadb297ef960f18bea521eb64d1ec06688661d9c75c412a1cd378c"),
    "154618": ("869f6f285c62781437c8191000c22ae4",
               "62696d84e70301a42d1d9cdb6d7a6c852d07de6ebecbbff670096373f4de9e12"),
}
ARMS = (.488, .490, .499)
ENDS = (1, 3, 0)
LEAN = (18.2, 170)
OLD = -132.8


def load_engine(path):
    # Run the reviewed bytes, without loading any sibling files or cached bytecode.
    source = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(source).hexdigest() != ENGINE:
        raise ValueError("unexpected T-3420 code")
    m = ModuleType("departure_bearing")
    exec(compile(source, str(path), "exec"), m.__dict__)
    return m


def centres(m, folder):
    pdf = m.checked((folder/"EN626.pdf").read_bytes(),
                    "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29")
    page = PdfReader(BytesIO(pdf)).pages[4].extract_text()
    row, = [s for s in page.splitlines() if s.startswith("BLE")]
    assert "2018-11-06" in row
    pairs = re.findall(r"(\d{2,3})[°\s]+(\d+\.\d+)[’\s]*([NW])", row)
    assert "".join(k for _, _, k in pairs) == "NWNW"
    a, b, c, d = [(int(g)+float(t)/60)*(1 if k == "N" else -1) for g, t, k in pairs]
    return (c, d), (a, b), m.centres(folder)[1]


def scenarios(m, folder):
    base, drop, other = centres(m, folder)
    yield "primary", base, -51, LEAN
    yield "EN626-drop", drop, -51, LEAN
    yield "AR040-bottom", other, -51, LEAN
    delta = np.degrees(300/6371000)
    for name, n, e in [("N", 1, 0), ("S", -1, 0), ("E", 0, 1), ("W", 0, -1)]:
        lat, lon = base
        offset = lat + delta*n, lon + delta*e/np.cos(np.radians(lat))
        yield name+"300", offset, -51, LEAN
    for dt in (0, -2, -111, 9):
        yield f"clock{dt:+}", base, dt, LEAN
    for lean in ((2.7, -171), (10.9, 172), (24.2, 178), (0, 0)):
        yield f"tilt{lean[0]}", base, -51, lean


def circular(a):
    if not len(a):
        return np.nan, np.nan
    z = np.exp(1j*np.radians(a)).mean()
    return (np.angle(z, deg=True)+180) % 360 - 180, abs(z)


def fit(beta, theta):
    north, rn = circular(beta-theta)
    constant, rc = circular(beta)
    return north, rn, constant, rc


def controls(m):
    # Physical channel order 1 through 4, independent of the indexing in steer().
    assert m.wrap(179-(-179)) == -2
    u = np.array([[.36, .48, .8], [-.8, .6, 0.], [0., -.6, -.8]])
    x, y, z = u.T
    times = np.column_stack((-.499*z, -.488*x, 0*x, -.490*y))/1500
    f = np.arange(26, 225)*16000/1024
    fft = np.exp(-2j*np.pi*times[:, :, None]*f)
    cs = fft[:, m.J]*fft[:, m.I].conj()
    found = np.array(list(m.steer(cs, f, ARMS, ENDS)))[:, :3]
    assert np.all((found*u).sum(axis=1) > np.cos(np.radians(.5)))
    beta, _ = m.angles(found, *LEAN)
    exact, _ = m.angles(u, *LEAN)
    target = m.wrap(exact-179.)
    north, r, _, _ = fit(beta[:2], target[:2])
    assert abs(m.wrap(north-179)) < 1 and r > .999
    assert abs(m.wrap(beta[2]-north-target[2])) < 1


def collect(m, audio, nav, stamp, cases):
    path = audio/f"AMAR384.20191028T{stamp}Z.flac"
    checksum, sha = FILES[stamp]
    if md5(path.read_bytes()).hexdigest() != checksum:
        raise ValueError("inventory digest mismatch")
    data = m.measure(path, sha, arms=ARMS, ends=ENDS)
    first = data[:, 0] < sf.info(path).duration/2
    start = datetime.strptime(stamp, "%H%M%S")
    elapsed = (start-datetime(1900, 1, 1)).total_seconds() + data[:, 0]
    out = {}
    for name, centre, dt, tilt in cases:
        distance, theta = m.expected(nav, centre, elapsed+dt)
        beta, elev = m.angles(data[:, 1:4], *tilt)
        nav_ok = np.isfinite(distance)
        site = nav_ok & (distance >= 500) & (distance <= 5000)
        keep = site & (data[:, 4] > .65)
        if name == "primary":
            frozen = keep.copy()
        counts = (len(data), sum(~nav_ok), sum(nav_ok & ~site), sum(site & ~keep), sum(keep))
        print(stamp, name, *counts)
        out[name] = beta[keep], theta[keep], elev[keep], first[keep]
        if name != "primary" and tilt == LEAN:
            same = frozen & nav_ok
            out[name+"*"] = beta[same], theta[same], elev[same], first[same]
    return out


def med(x):
    return np.median(x) if len(x) else np.nan


def evaluate(m, name, cal, params, test):
    north, rn, constant, rc = params
    beta, theta, elev, first = test
    err = abs(m.wrap(beta-theta-north))
    baseline = med(abs(m.wrap(beta-constant)))
    old = med(abs(m.wrap(beta-theta-OLD)))
    rotations = [med(abs(m.wrap(beta-theta-north-k))) for k in (90, -90, 180)]
    score = med(err)
    if min(len(cal[0]), len(beta)) < 8:
        verdict = "insufficient"
    elif min(rn, rc) < .8:
        verdict = "unstable"
    elif score <= 15 and min(rotations)-score >= 30 and baseline-score >= 10:
        verdict = "pass"
    else:
        verdict = "fail"
    values = (north, rn, rc, med(cal[2]), med(elev), med(abs(m.wrap(cal[0]-cal[1]-north))),
              score, *rotations, baseline, old, m.wrap(north-OLD), old-score,
              med(err[first]), med(err[~first]))
    fraction = f"{sum(err <= 15)}/{len(err)}" if np.isfinite(score) else "-"
    print(name, len(cal[0]), len(beta), *(f"{v:.3f}" for v in values),
          fraction, sum(first), sum(~first), verdict)


def main(audio, folder, engine):
    m = load_engine(engine)
    controls(m)
    cases = list(scenarios(m, folder))
    nav = m.navigation(folder)
    print("stamp variant full no_nav outside weak accepted")
    cal = collect(m, audio, nav, "152618", cases)
    params = {k: fit(v[0], v[1]) for k, v in cal.items()}
    test = collect(m, audio, nav, "154618", cases)
    print("* fixed primary blocks with available navigation")
    print("variant nCal nTest N Rn Rc elevCal elevTest errCal errTest +90 -90 180 static old "
          "N-old gain first last within15 nFirst nLast verdict")
    for name in cal:
        evaluate(m, name, cal[name], params[name], test[name])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
