"""seabed_map.py LAT LON [FAR_M] > seabed.txt: seabed depth around a place, for `track` and `ship`.
Rows: distance m, then depth m every 5 degrees from north. From NOAA's DEM_all mosaic, by points; needs the network and numpy.
The last comment line gives the depth at the place itself: if it differs from your recorder's by more than about 20 m, the place is wrong or the map is coarse there."""
import json, sys, urllib.parse, urllib.request
import numpy as np
URL = "https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer/getSamples"


def depth(lat, lon):
    out = []
    for i in range(0, len(lat), 400):
        a, o = lat[i:i + 400], lon[i:i + 400]
        g = json.dumps(dict(points=[[float(x), float(y)] for x, y in zip(o, a)], spatialReference=dict(wkid=4326)))
        q = urllib.parse.urlencode(dict(geometry=g, geometryType="esriGeometryMultipoint", returnFirstValueOnly="true", interpolation="RSP_BilinearInterpolation", f="json")).encode()
        r = json.load(urllib.request.urlopen(urllib.request.Request(URL, q), timeout=60))
        if "samples" not in r:
            raise SystemExit(f"no answer from the map: {str(r)[:200]}")
        v = np.full(len(a), np.nan)
        for s in r["samples"]:
            if s["value"] not in ("NoData", ""):
                v[s["locationId"]] = -float(s["value"])
        out.append(v)
    return np.concatenate(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    la, lo = float(sys.argv[1]), float(sys.argv[2])
    far = float(sys.argv[3]) if len(sys.argv) > 3 else 10000.
    r = np.unique(np.r_[0:min(far, 2000) + 1:100, 2000:far + 1:200, far]) if far > 2000 else np.arange(0, far + 1, 100.)
    az = np.radians(np.arange(0, 360, 5.))
    y, x = np.outer(r, np.cos(az)).ravel(), np.outer(r, np.sin(az)).ravel()
    d = depth(la + y / 111000, lo + x / (111320 * np.cos(np.radians(la)))).reshape(len(r), len(az))
    if np.isnan(d).any():
        raise SystemExit(f"the map has no depth at {int(np.isnan(d).sum())} of {d.size} points")
    if (d <= 0).any():
        print(f"careful: {int((d <= 0).sum())} points are land; set to 1 m", file=sys.stderr)
    print("# distance m, then depth m every 5 degrees from north. NOAA DEM_all")
    for a, b in zip(r, d):
        print(f"{a:.0f}", *(f"{max(v, 1):.0f}" for v in b))
    print(f"# depth at the place itself: {d[0, 0]:.0f} m")
