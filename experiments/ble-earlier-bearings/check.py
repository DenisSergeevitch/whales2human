"""Select A files with AR40 GNSS, then evaluate frozen orientation assumptions."""
from base64 import b64decode
from datetime import datetime
from hashlib import md5, sha256
from io import BytesIO, TextIOWrapper
from itertools import combinations
import json
from pathlib import Path
import re
import runpy
from statistics import median
import subprocess
import sys
import tarfile
from typing import NamedTuple
from urllib.parse import urlencode

import numpy as np
from pypdf import PdfReader

ROOT = "adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384."
BUCKET = "noaa-passive-bioacoustic"
PINS = {
    "20191027": "c9b8c68c8e487e4de0e89f617f9e1d0ff32f65d84f393820d5c187f2e377d7ec",
    "20191028": "db2af342138c528d4caf1aac23a3a0d3d4c4f278c569112da4f9880284e47926",
}
TILTS = [(10.9, 172), (18.2, 170)]
EPOCH = datetime(2019, 10, 27)
R = 6371000
MID = 2.5 + np.arange(48)*5
NORTH = -132.8


class Candidate(NamedTuple):
    stamp: str
    second: int
    block: int
    bearing: float
    distance: float
    eligible: int
    size: int
    digest: str


def checked(raw, pin):
    if sha256(raw).hexdigest() != pin:
        raise ValueError("unexpected SHA-256")
    return raw


def source(path, url):
    if path.exists():
        return path.read_bytes()
    raw = subprocess.check_output(["curl", "-q", "-fsS", "--max-time", "120", "--retry", "2", url])
    path.write_bytes(raw)
    return raw


def inventory(cache, day):
    params = urlencode(dict(prefix=ROOT+day, maxResults=1000, fields="items(name,size,md5Hash),nextPageToken"))
    url = "https://storage.googleapis.com/storage/v1/b/"+BUCKET+"/o?"+params
    page = json.loads(source(cache/(day+".json"), url))
    checked(json.dumps(page, sort_keys=True, separators=(",", ":")).encode(), PINS[day])
    assert not page.get("nextPageToken")
    seen = set()
    for item in page["items"]:
        key = item["name"]
        assert re.fullmatch(re.escape(ROOT)+day+r"T\d{6}Z\.flac", key)
        stamp = key[len(ROOT):-5]
        assert stamp not in seen
        seen.add(stamp)
        yield stamp, int(item["size"]), b64decode(item["md5Hash"]).hex()


def inputs(nav):
    raw = checked((nav/"EN626.pdf").read_bytes(),
                  "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29")
    page = PdfReader(BytesIO(raw)).pages[4].extract_text()
    row, = [s for s in page.splitlines() if s.startswith("BLE")]
    fields = re.findall(r"(\d+)[° ]+\s*(\d+\.\d+)[’ ]*([NW])", row)
    assert "".join(k for _, _, k in fields) == "NWNW"
    a, b, c, d = [(int(g)+float(m)/60) * (1 if k == "N" else -1) for g, m, k in fields]
    with tarfile.open(nav/"AR40_nav.tar.gz") as ar:
        raw = checked(ar.extractfile("AR40/611086/data/AR40_bestres.geoCSV").read(),
                      "30caf6ccb9e0b9d3dc6757b614d1da0faf120ba2bf461c13b587716dc7873528")
    fixes = {}
    for line in TextIOWrapper(BytesIO(raw), encoding="utf-8"):
        if not line.startswith(("2019-10-27T", "2019-10-28T")):
            continue
        t, x, y, q = line.split(",")[:4]
        lon, lat = float(x or "nan"), float(y or "nan")
        if q in {"1", "2", "4", "5"} and abs(lat) <= 90 and abs(lon) <= 180:
            second = (datetime.fromisoformat(t.removesuffix("Z"))-EPOCH).total_seconds()
            fixes.setdefault(second, (lat, lon))
    return (a, b), (c, d), np.array([(t, *fixes[t]) for t in sorted(fixes)]).T


def wrap(x):
    return (x+180) % 360 - 180


def choose(candidates):
    remaining = list(candidates)
    selected = []
    for _ in range(min(5, len(remaining))):
        def key(f):
            sep = min((abs(wrap(f.bearing-g.bearing)) for g in selected), default=0)
            return -sep, abs(f.distance-1000), f.stamp
        f = min(remaining, key=key)
        remaining.remove(f)
        selected.append(f)
    return selected


def select(cache, nav, centre, engine):
    manifest = {}
    for index, day in enumerate(PINS):
        available = list(inventory(cache, day))
        candidates = []
        searched = 0
        for stamp, size, digest in available:
            start = int((datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")-EPOCH).total_seconds())
            if start-2 < 86400*index or start-2+240 > 86400+index*(14*3600+58*60):
                continue
            searched += 1
            distance, bearing = engine["expected"](nav, centre, start-2+MID)
            eligible = np.flatnonzero((distance >= 500) & (distance <= 5000))
            if len(eligible) >= 24:
                j = eligible[np.argmin(abs(MID[eligible]-120))]
                candidates.append(Candidate(stamp, start, j, bearing[j], distance[j],
                                            len(eligible), size, digest))
        manifest[day] = choose(candidates)
        print(day, "listed searched eligible selected", len(available), searched,
              len(candidates), len(manifest[day]))
    return manifest


def record(cache, manifest, select_only):
    lines = ["stamp offset_s bearing_deg range_m in_range bytes md5"]
    for files in manifest.values():
        for f in files:
            lines.append(f"{f.stamp} {MID[f.block]} {f.bearing:.4f} {f.distance:.2f} "
                         f"{f.eligible} {f.size} {f.digest}")
    data = ("\n".join(lines)+"\n").encode()
    checked(data, "ecce6ef3d6afbb9af91ffe7440dbc9c6d98711462ad6693d1ddfe1c5f8b613b0")
    target = cache/"manifest.txt"
    if select_only:
        target.write_bytes(data)
    elif target.read_bytes() != data:
        raise ValueError("selection changed")
    print(data.decode(), end="")
    print("manifest SHA-256", sha256(data).hexdigest())


def observe(cache, file, engine):
    key = ROOT+file.stamp+".flac"
    raw = source(cache/Path(key).name, f"https://storage.googleapis.com/{BUCKET}/{key}")
    if len(raw) != file.size or md5(raw).hexdigest() != file.digest:
        raise ValueError("recording size or MD5 mismatch")
    print(file.stamp, sha256(raw).hexdigest())
    with engine["sf"].SoundFile(BytesIO(raw)) as stream:
        assert stream.format == "FLAC" and (stream.samplerate, stream.channels) == (16000, 4)
        assert len(stream) >= 240*16000
        # The same 155 Hann frames and normalized pair spectra as in T-3420.
        n = 1024
        f = np.fft.rfftfreq(n, 1/16000)
        keep = (f >= 400) & (f <= 3500)
        frames = np.arange(0, 80000-n, n//2)[:, None]+np.arange(n)
        spectra = []
        for _ in MID:
            x = stream.read(80000, dtype="float64").T
            ft = np.fft.rfft(x[:, frames]*np.hanning(n), axis=2)[:, :, keep]
            v = (ft[engine["J"]]*ft[engine["I"]].conj()).mean(axis=1)
            spectra.append(v/(abs(v)+1e-20))
    return np.array(list(engine["steer"](np.array(spectra), f[keep], [.488, .490, .499], [1, 3, 0])))


def summarize(label, rows):
    span = max((abs(wrap(a.bearing-b.bearing)) for a, b in combinations(rows, 2)), default=0)
    if not rows:
        print(label, "no eligible files")
        return None
    values = np.array(list(rows.values()))
    scores = np.median(values, axis=0)
    err = scores[0]
    covered = span >= 60
    verdict = "insufficient" if not covered else ("pass" if err <= 15 and min(scores[1:])-err >= 30 else "fail")
    leave = [median(np.delete(values[:, 0], i)) for i in range(len(values))] if len(values) > 1 else []
    bounds = f"{min(leave):.3f}-{max(leave):.3f}" if leave else "-"
    print(label, "eligible", len(rows), f"span {span:.3f}", "errors N +90 -90 180",
          *(f"{s:.3f}" for s in scores), "leave-one range", bounds, verdict)
    return err, covered


def evaluate(cache, nav, centre, release, manifest, engine):
    lat, lon = centre
    dy = np.degrees(300/R)
    dx = dy/np.cos(np.radians(lat))
    changes = {"later-N": (centre, -2, -131.927), "raw": (centre, 0, NORTH),
               "alignment": (centre, -51, NORTH), "release": (release, -2, NORTH)}
    for k, c in zip("NSEW", [(lat+dy, lon), (lat-dy, lon), (lat, lon+dx), (lat, lon-dx)]):
        changes[k+"300"] = (c, -2, NORTH)
    for index, (day, files) in enumerate(manifest.items()):
        measured = {}
        for file in files:
            measured[file] = observe(cache, file, engine)
        print(day, "stamp missing outside weak kept | dated other level early")
        tilts = [TILTS[index], TILTS[1-index], (0, 0), (2.7, -171)]

        def score(f, mask, tilt, ref, clock, north):
            _, theta = engine["expected"](nav, ref, f.second+clock+MID)
            beta, _ = engine["angles"](measured[f][:, :3], *tilt)
            delta = (beta-north-theta)[mask]
            return [np.median(abs(wrap(delta-r))) for r in (0, 90, -90, 180)]

        original = {}
        for f, sound in measured.items():
            dist, _ = engine["expected"](nav, centre, f.second-2+MID)
            valid = np.isfinite(dist)
            near = (dist >= 500) & (dist <= 5000)
            mask = near & (sound[:, 3] > .65)
            print(f.stamp, sum(~valid), sum(valid & ~near), sum(near & ~mask), sum(mask), end=" | ")
            if sum(mask) < 8:
                print("insufficient")
                continue
            original[f] = mask
            print(*[f"{score(f, mask, tilt, centre, -2, NORTH)[0]:.3f}" for tilt in tilts])

        def compare(label, tilt, ref=centre, clock=-2, north=NORTH):
            rows = {}
            lost = 0
            for f, mask in original.items():
                dist, _ = engine["expected"](nav, ref, f.second+clock+MID)
                usable = mask & np.isfinite(dist)
                lost += sum(mask & ~usable)
                if sum(usable) >= 8:
                    rows[f] = score(f, usable, tilt, ref, clock, north)
            return summarize(f"{label} lost {lost}", rows)

        dated = compare("dated", tilts[0])
        other = compare("other", tilts[1])
        if dated:
            gain = other[0]-dated[0]
            verdict = "insufficient" if not dated[1] else ("pass" if gain >= 3 else "fail")
            print("other minus dated", f"{gain:.3f}", verdict)
        for label, tilt in zip(("level", "early"), tilts[2:]):
            compare(label, tilt)
        for label, params in changes.items():
            compare(label, tilts[0], *params)


def controls(engine):
    assert wrap(359.-1.) == -2.
    def fake(k, angle):
        return Candidate(k, 0, 0, angle, 1000, 48, 0, "")
    files = [fake("c", 1), fake("b", 180), fake("a", 359)]
    assert [f.stamp for f in choose(files)] == ["a", "b", "c"]
    engine["controls"]()


def main(cache, folder, module, select_only=False):
    checked(module.read_bytes().replace(b"\r\n", b"\n"),
            "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77")
    engine = runpy.run_path(str(module))
    controls(engine)
    release, centre, nav = inputs(folder)
    manifest = select(cache, nav, centre, engine)
    record(cache, manifest, select_only)
    if select_only:
        return
    evaluate(cache, nav, centre, release, manifest, engine)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input validation needs assertions")
    main(*map(Path, sys.argv[1:4]), select_only=sys.argv[4:] == ["--select"])
