"""Read only the WhaleSonic navigation metadata, leaving tracks outside Git."""

import csv, io, re, hashlib, sys, http.client, time
from decimal import Decimal
from pathlib import Path
from collections import defaultdict
import h5py, numpy as np

HOST = "libdrive.ethz.ch"
ROOT = "/public.php/dav/files/teraP2NGnZWWSAi/"
CHUNK = 131072


def names(repo):
    found = set()
    for p in ("", "zero-"):

        def data(kind):
            f = repo / "experiments" / ("s09-3of4-pace-" + p + kind + ".tsv")
            return list(csv.DictReader(io.StringIO(f.read_text()), delimiter="\t"))

        def key(d):
            return tuple(d[k] for k in ("wave", "date", "file", "seg_start", "ref"))

        buoys = {key(d) for d in data("buoys")}
        groups = defaultdict(list)
        for row in data("clicks"):
            k = key(row)
            if (
                k in buoys
                and row["is_3of4"] == "0"
                and all(row["tau_" + s + "_ms"] for s in "ABCD")
            ):
                groups[k].append(
                    round(
                        Decimal(row["t_rel_s"]) * 10**6
                        + Decimal(row["tau_" + k[-1] + "_ms"]) * 1000
                    )
                )
        for k, g in groups.items():
            a = sorted(set(g))
            if any(0 < b - x <= 40000 for x, b in zip(a, a[1:])):
                found.add(k[2])
    assert len(found) == 7, len(found)
    return sorted(found)


class ReadRange(io.RawIOBase):
    def __init__(self, name):
        self.pos = 0
        self.name = name
        self.page = {}
        self.total = 0
        self.conn = None
        self.size = None
        assert re.fullmatch(r"(Recordings/)?[-\w.]+\.hdf5", name) and ".." not in name
        self.block(0)

    def close(self):
        if self.conn:
            self.conn.close()
        super().close()

    def block(self, n):
        if n in self.page:
            return self.page[n]
        if self.total > 128 * 2**20:
            raise ValueError("Navigation byte budget exceeded")
        a = n * CHUNK
        b = a + CHUNK - 1
        for it in range(4):
            try:
                if self.conn is None:
                    self.conn = http.client.HTTPSConnection(HOST, timeout=35)
                self.conn.request(
                    "GET",
                    ROOT + self.name,
                    headers={"Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"},
                )
                res = self.conn.getresponse()
                if res.status != 206:
                    raise ValueError(res.status)
                end, size = map(
                    int,
                    re.fullmatch(
                        r"bytes " + str(a) + r"-(\d+)/(\d+)", res.getheader("Content-Range", "")
                    ).groups(),
                )
                assert self.size in (None, size) and end == min(b, size - 1)
                self.size = size
                data = res.read(CHUNK + 1)
                assert len(data) == end - a + 1
                self.total += len(data)
                self.page[n] = data
                return data
            except (OSError, http.client.HTTPException, ValueError):
                if self.conn:
                    self.conn.close()
                self.conn = None
                if it == 3:
                    raise
                time.sleep((it + 1) * 1.6)

    def seek(self, off, whence=0):
        self.pos = [0, self.pos, self.size][whence] + int(off)
        if self.pos < 0:
            raise ValueError(self.pos)
        return self.pos

    def tell(self):
        return self.pos

    def readable(self):
        return True

    def seekable(self):
        return True

    def readinto(self, b):
        need = min(self.size - self.pos, len(b))
        done = 0
        while done < need:
            n, k = divmod(self.pos, CHUNK)
            v = self.block(n)[k : k + need - done]
            assert v
            b[done : done + len(v)] = v
            done += len(v)
            self.pos += len(v)
        return done


def nav(repo, folder, pins):
    folder.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(names(repo), 1):
        out = folder / (name + ".f64")
        if out.exists():
            assert hashlib.sha256(out.read_bytes()).hexdigest() in pins
            print(i, "cache verified", flush=True)
            continue
        with ReadRange("Recordings/" + name) as stream, h5py.File(stream, "r") as f:
            cols = [f["recorders/Rec-" + s + "/track/" + a][:] for s in "ABCD" for a in "xyz"]
            n = min(map(len, cols))
            x = np.column_stack([v[:n] for v in cols]).astype("<f8").tobytes()
            sha = hashlib.sha256(x).hexdigest()
            print(
                i,
                "navigation bytes",
                len(x),
                "read bytes",
                stream.total,
                sha,
                sha in pins,
                "profiles",
                len(f.get("depth_profiles", [])),
                flush=True,
            )
            if sha not in pins:
                raise ValueError("Unexpected navigation revision")
            with out.open("xb") as file:
                file.write(x)
    assert {
        hashlib.sha256((folder / (n + ".f64")).read_bytes()).hexdigest() for n in names(repo)
    } == pins


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("nav.py REPO EXTERNAL PARENT_PLAN")
    repo, folder, plan = map(Path, sys.argv[1:])
    if folder.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise SystemExit("Choose an output outside the checkout")
    pins = set(re.findall(r"^[a-f0-9]{64}$", plan.read_text(), re.M))
    assert len(pins) == 7
    nav(repo, folder, pins)
