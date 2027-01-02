"""Verify two pinned parent versions and regenerate ordinary marks from the recordings."""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def rows(path):
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def roster():
    return {r["window"] + r["device"]: r for r in rows(HERE / "views.csv")}


def stage(out):
    """Get exact parent files from local Git objects. Never execute a different revision."""
    assert not out.is_relative_to(ROOT)
    base = out / "sources" / "experiments"
    for line in (HERE / "versions.sha256").read_text().splitlines():
        digest, rev, name = line.split()
        p = base / name
        assert p.resolve().is_relative_to(base.resolve())
        if not p.exists():
            data = subprocess.check_output(["git", "-C", str(ROOT), "show",
                                            rev + ":experiments/" + name])
            if sha256(data).hexdigest() != digest:
                raise ValueError(name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(p)
    return base


def parents(base):
    sys.path.insert(0, str(base / "across-the-gap"))
    import audio
    import links
    assert audio.HERE == base / "across-the-gap"
    return audio, links


def verify_views(base):
    audio, _ = parents(base)
    ble = base / "across-the-gap"
    raw = audio.hashes(ble / "pcm.sha256")
    heads = audio.hashes(base / "ble-label-coverage" / "headers.sha256")
    manifest = roster()
    assert len(manifest) == 313 == len(set(r["raw"] for r in manifest.values()))
    for i, (x, y, delta, old) in enumerate(audio.panel(), 1):
        for dev, file in zip(("384", "705"), (x, y)):
            r = manifest[f"B{i:03}" + dev]
            assert r["file"] == file + ".flac" and r["source"] == "SADEON"
            assert r["prior"] == ("4624+3326" if old else "4624")
            assert r["header_or_file"] == heads[file+".flac.head"] and r["raw"] == raw[file+".pcm"]
            assert int(r["origin"]) == (0 if dev == "384" else (325-delta)*16000)
            assert (int(r["start"]), int(r["seconds"])) == ((0, 180) if dev == "384" else (325, 191))
    i = 0
    for group in ("", "supplement"):
        for item in rows(base / "third-buoy" / group / "slices.csv"):
            dev = item["device"]
            if dev == "D":
                continue
            i += int(dev == "A")
            r = manifest[f"N{i:02}" + dev]
            assert all(r[k] == item[k] for k in ("date", "file", "start", "raw", "converted"))
            assert r["header_or_file"] == item["source"] and r["source"] == "S09"
            assert r["origin"] == "0" and r["seconds"] == "240"
    assert i == 19
    starts = {}
    for key, r in manifest.items():
        if key.startswith("B"):
            t = datetime.strptime(r["file"][8:24], "%Y%m%dT%H%M%SZ")
            if r["device"] == "384":
                t -= timedelta(seconds=51)
        else:
            t = datetime.strptime(r["file"][:20], "%Y-%m-%d--%H-%M-%S")
        t += timedelta(seconds=int(r["start"]))
        end = t + timedelta(seconds=int(r["seconds"]))
        assert t.date().isoformat() == r["date"] == end.date().isoformat()
        starts[key] = (t, end)
    for site in "BN":
        apart = [(a, b) for a in manifest for b in manifest if a[0] == b[0] == site
                 and manifest[a]["device"] != manifest[b]["device"]
                 and manifest[a]["date"] != manifest[b]["date"]]
        clearance = min((starts[b][0]-starts[a][1]).total_seconds() for a, b in apart
                        if starts[b][0] > starts[a][0])
        assert clearance > 0
        print(site, len(apart), "different-date comparisons, minimum separation s", clearance)


def fetch(out, base):
    # Explicit network mode only. Never download D for this study.
    subprocess.run([sys.executable, "-I", str(base / "across-the-gap" / "audio.py"),
                    str(out / "blake")], check=True)
    import importlib.util
    folder = base / "third-buoy"
    spec = importlib.util.spec_from_file_location("buoys", folder / "audio.py")
    buoys = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(buoys)
    for r in roster().values():
        if r["source"] == "S09":
            j = r["prior"] == "4664+1469"
            buoys.main(out / ("extra" if j else "main"), folder / ("supplement" if j else ""),
                       (r["date"], r["device"]))


def options(argv):
    if len(argv) not in (2, 5):
        raise SystemExit("Supply OUT and optionally three existing caches BLAKE MAIN EXTRA")
    out = Path(argv[1]).resolve()
    caches = tuple(Path(f).resolve() for f in argv[2:]) or tuple(out/k for k in ("blake", "main", "extra"))
    return out, caches


def read(r, caches, audio):
    if r["source"] == "SADEON":
        return audio.read(r["file"][:-5], caches[0]).T.astype("f4") / 2147483648
    cache = caches[2 if r["prior"] == "4664+1469" else 1]
    x = np.load(cache / (r["date"] + "-" + r["device"] + ".npy"), allow_pickle=False)
    assert x.dtype == "<f4" and x.shape == (4, 3840000) and sha256(x).hexdigest() == r["converted"]
    return x


def extract(out, base, caches):
    audio, links = parents(base)
    marks = out / "marks"
    marks.mkdir(exist_ok=True)
    cals = {r["amar"][-3:]: links.calibration(r)
            for r in audio.rows(audio.INDEX / "recorders.csv") if r["recorder"] in audio.UNITS}
    ncal = {"T": np.eye(3) * (links.lander.EDGE * 1468) / (0.385 * links.lander.C)}
    expect = {}
    for r in rows(base / "across-the-gap" / "counts.csv"):
        w = "705" if r["target"] == "384" else "384"
        expect["B%03d" % int(r["pair"]) + w] = int(r["trains"])
    for group in ("", "supplement"):
        windows = {r["date"]:r["window"] for r in roster().values()
                   if r["source"] == "S09" and bool(group) == (r["prior"] == "4664+1469")}
        for r in rows(base / "third-buoy" / group / "pairs.csv"):
            expect[windows[r["date"]] + r["witness"]] = int(r["trains"])
    assert len(expect) == 313
    for i, (key, r) in enumerate(roster().items(), 1):
        path = marks / (key+".npz")
        if path.exists():
            with np.load(path, allow_pickle=False) as z:
                assert str(z["raw"]) == r["raw"] and len(z["w"]) == expect[key]
            continue
        x = read(r, caches, audio)
        links.STOP = (172 if key[0] == "B" else 232)*links.FS
        d = links.detect(x, cals.get(r["device"], ncal), int(r["origin"]))
        w = np.array(list(links.trains(d)), dtype=np.int64).reshape(-1, 5)
        assert len(w) == expect[key], (key, len(w), expect[key])
        np.savez(path, t=d.t, u=d.u, v=d.v, w=w, raw=r["raw"])
        if i%16 == 0 or i == len(expect):
            print("verified", i, "views", flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] == "fetch":
        out = Path(sys.argv[1]).resolve()
        fetch(out, stage(out))
    else:
        out, caches = options(sys.argv)
        base = stage(out)
        verify_views(base)
        extract(out, base, caches)
