"""Hourly water at Cape Hatteras from three sources, put into two small tables. No whale is read here except for the days on which the model is asked.

    python3 fetch.py mooring adcp.zip            A6 and A5OE of PEACH (doi:10.5281/zenodo.6383219) -> mooring.csv.gz
    python3 fetch.py radar                       MARACOOS 5 MHz surface currents, Rutgers ERDDAP     -> radar.csv.gz
    python3 fetch.py model WORK                  Doppio reanalysis, Rutgers THREDDS                   -> WORK/model.csv (not in the repository: no licence stated)
    python3 fetch.py bottom P6.mat P5.mat        mean speed near the bottom (doi:10.5281/zenodo.4793504), printed only

A table that is there already is never replaced. Each table must have the SHA-256 below, or nothing is written.
Velocities in cm/s, to true east and true north. Needs numpy, scipy (mooring) and netCDF4 (radar, model)."""
import concurrent.futures
import csv
import datetime
import gzip
import hashlib
import http.client
import io
import os
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

HERE, EPOCH = Path(__file__).resolve().parent, datetime.datetime(1970, 1, 1)
SHA_ADCP = "md5:b9bf8d74a8f180b4f6776a4287326994"
MD5_BOTTOM = {"P5": "d70d3410794a43a0c3fa137bfedc75a6", "P6": "4680fc1e822dab5e2eb7785af6f14dea"}
SHA_TEXT = {"mooring.csv.gz": "4418ff9a1ead76d5fdae44d3dd71162278e1f01fc2351ea60afb40039407cb78",
            "radar.csv.gz": "7d6cd3f868395a43e17833dfe6e815eda1b4def403a25743c20d67812d345946",
            "model.csv": "896bf46773599c8785f55c54b734a0fce2d4ad6b6c030c0472692c2b555f1e02"}
FIRST, LAST = datetime.datetime(2017, 4, 22, 13), datetime.datetime(2020, 12, 31, 23)
RADAR = "https://hfr.marine.rutgers.edu/erddap/griddap/5MHz_6km_realtime-agg_archive_v00.nc?{}"
CELL = "[({}T00:00:00Z):1:({}T23:00:00Z)][(35.2):1:(35.2)][(-75.02):1:(-75.02)]"
MODEL, START = "https://tds.marine.rutgers.edu/thredds/dodsC/roms/doppio/DopAnV3R3-ini2007_da/his", datetime.datetime(2007, 1, 2, 1)
OFFSHORE, LEVELS = (34, 32), (200, 500, 800)                            # row and column of the cell 5 km from the recorder where the model sea is 907 m deep


def hour(t):
    return int(round((t - EPOCH).total_seconds() / 3600))


def write(path, names, columns):
    """columns: {hour: complex velocity in m/s}"""
    keys = sorted({t for c in columns for t, v in c.items() if np.isfinite(v) and hour(FIRST) <= t <= hour(LAST)})
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(["hour"] + [f"{n}_{d}" for n in names for d in ("east", "north")])
    for t in keys:
        row = [(EPOCH + datetime.timedelta(hours=t)).strftime("%Y-%m-%dT%H")]
        for c in columns:
            v = c.get(t, np.nan)
            row += [f"{100 * v.real:.0f}", f"{100 * v.imag:.0f}"] if np.isfinite(v) else ["", ""]
        out.writerow(row)
    save(path, text.getvalue().encode())
    print(path.name, len(keys), "hours")


def save(path, raw):
    """raw: the text of a table. Written beside its place first, then linked there, which fails if a table is there"""
    got, expected = hashlib.sha256(raw).hexdigest(), SHA_TEXT[path.name]
    if got != expected:
        sys.exit(f"{path.name}: SHA-256 of the text is {got}, expected {expected}. The source has changed or the download is not whole. Nothing written")
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".fetch-") as private:
        new = Path(private) / path.name
        new.write_bytes(gzip.compress(raw, 9, mtime=0) if path.suffix == ".gz" else raw)
        try:
            os.link(new, path)
        except FileExistsError:
            try:
                old = path.read_bytes()
                same = (gzip.decompress(old) if path.suffix == ".gz" else old) == raw
            except (OSError, EOFError):
                same = False
            if not same:
                sys.exit(f"{path.name} is there already and differs. Left as it is")
            print(path.name, "is there already and is the same. Left as it is")


def mooring(archive):
    import scipy.io
    got = "md5:" + hashlib.md5(Path(archive).read_bytes()).hexdigest()
    if got != SHA_ADCP:
        sys.exit(f"{archive}: {got}, expected {SHA_ADCP}")

    def read(*names):
        parts = []
        for name in names:
            m = scipy.io.loadmat(io.BytesIO(zipfile.ZipFile(archive).read(name)), squeeze_me=True)
            parts.append((np.round((m["mtime"] - 719529) * 24).astype(int), m["z"], m["east_vel"] + 1j * m["north_vel"]))
        return parts

    def level(parts, depth):
        return {t: v for T, z, V in parts for t, v in zip(T.tolist(), V[np.argmin(abs(z + depth))])}

    a6 = read("adcp/a6/a6_adcp_deployall.mat")
    a5 = read("adcp/a5oe/a5oe_adcp_deploy5.mat", "adcp/a5oe/a5oe_adcp_deploy6a.mat")
    T, z, V = a6[0]
    V = V[(z <= -40) & (z >= -230)]
    n = np.isfinite(V).sum(0)
    mean = np.where(n > len(V) / 2, np.nansum(V, 0) / np.maximum(n, 1), np.nan)
    write(HERE / "mooring.csv.gz", ["a6_mean", "a6_50", "a6_200", "a5oe_50", "a5oe_200"],
          [dict(zip(T.tolist(), mean)), level(a6, 50), level(a6, 200), level(a5, 50), level(a5, 200)])


def radar_month(month):
    y, m = month
    last = (datetime.date(y + m // 12, m % 12 + 1, 1) - datetime.timedelta(1)).isoformat()
    cell = CELL.format(f"{y}-{m:02d}-01", last)
    for attempt in range(4):
        try:
            return urllib.request.urlopen(RADAR.format(f"u{cell},v{cell}").replace("[", "%5B").replace("]", "%5D"), timeout=120).read()
        except (OSError, http.client.HTTPException) as error:
            print(month, "attempt", attempt + 1, error)
    sys.exit(f"{month}: no answer")


def radar():
    import netCDF4
    months = [(y, m) for y in range(2017, 2021) for m in range(1, 13) if (y, m) >= (2017, 4)]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        parts = list(pool.map(radar_month, months))
    series = {}
    for data in parts:
        d = netCDF4.Dataset("month.nc", memory=data)
        u, v = (np.ma.filled(d[k][:].astype(float), np.nan).ravel() / 100 for k in ("u", "v"))
        series.update(zip(np.round(np.asarray(d["time"][:]) / 3600).astype(int).tolist(), u + 1j * v))
    write(HERE / "radar.csv.gz", ["radar"], [series])


def model_day(day):
    import netCDF4
    k, (j, i) = hour(datetime.datetime.strptime(day, "%Y%m%d")) - hour(START), OFFSHORE
    for attempt in range(4):
        try:
            d = netCDF4.Dataset(MODEL)
            h, turn, hc, cs, s = float(d["h"][j, i]), float(d["angle"][j, i]), float(d["hc"][...]), np.asarray(d["Cs_r"][:]), np.asarray(d["s_rho"][:])
            t = np.asarray(d["ocean_time"][k:k + 24]) / 3600 + hour(datetime.datetime(2006, 1, 1))
            u, v = np.ma.filled(d["u"][k:k + 24, :, j, i - 1:i + 1], np.nan).mean(2), np.ma.filled(d["v"][k:k + 24, :, j - 1:j + 1, i], np.nan).mean(2)
            z = h * (hc * s + h * cs) / (hc + h)
            V = [np.array([np.interp(-x, z, a) + 1j * np.interp(-x, z, b) for a, b in zip(u, v)]) * np.exp(1j * turn) for x in LEVELS]
            return [dict(zip(np.round(t).astype(int).tolist(), x)) for x in V]
        except (OSError, RuntimeError) as error:
            print(day, "attempt", attempt + 1, error)
    sys.exit(f"{day}: no answer")


def model(work):
    from water import whales
    Path(work).mkdir(parents=True, exist_ok=True)
    days = sorted({x["rec"][:8] for x in whales()})
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        parts = list(pool.map(model_day, days))
    write(Path(work) / "model.csv", [f"model_{x}" for x in LEVELS], [{t: v for p in parts for t, v in p[n].items()} for n in range(len(LEVELS))])


def bottom(*files):
    import scipy.io
    for path in map(Path, files):
        if hashlib.md5(path.read_bytes()).hexdigest() != MD5_BOTTOM.get(path.stem):
            sys.exit(f"{path.name}: not the file of the record")
        m = scipy.io.loadmat(path, squeeze_me=True, struct_as_record=False)[path.stem]
        speed = np.hypot(m.u, m.v)
        speed = speed[np.isfinite(speed) & (speed < 500)]
        print(f"{path.stem}: {len(speed)} hours, mean speed {speed.mean() / 100:.3f} m/s")


if __name__ == "__main__":
    {"mooring": mooring, "radar": radar, "model": model, "bottom": bottom}[sys.argv[1]](*sys.argv[2:])
