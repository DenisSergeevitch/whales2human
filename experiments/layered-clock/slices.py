"""Read only 1 s HDF5 chunks covering the frozen microphones and controls."""

from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys
from collections import defaultdict
import re

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from study import load
from nav import ReadRange, HOST, ROOT

CHANNELS = ("Tetra-Top", "Tetra-A", "Tetra-B", "Tetra-C")
RATE = 100000
SHIFTS = (-13700, 0, 13700)


class AudioReader(ReadRange):
    """Let HDF5 handle filters and the Fletcher checksum. Cache metadata only."""

    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        if n < 65536:
            return super().readinto(b)
        import http.client
        import time

        start = self.pos
        end = start + n - 1
        for attempt in range(5):
            try:
                if self.conn is None:
                    self.conn = http.client.HTTPSConnection(HOST, timeout=45)
                self.conn.request(
                    "GET",
                    ROOT + self.name,
                    headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"},
                )
                r = self.conn.getresponse()
                if (
                    r.status != 206
                    or r.getheader("Content-Range") != f"bytes {start}-{end}/{self.size}"
                ):
                    raise OSError(f"Unexpected range or status {r.status}")
                data = r.read(n + 1)
                if len(data) != n:
                    raise OSError("Unexpected length")
                b[:n] = data
                self.pos += n
                return n
            except (OSError, http.client.HTTPException):
                if self.conn:
                    self.conn.close()
                self.conn = None
                if attempt == 4:
                    raise
                time.sleep(2**attempt)


def centres(row):
    name = row.group[0][3]
    segment = int(row.group[0][4])
    assert re.fullmatch(r"[0-9-]+\.hdf5", name)
    for j in range(4):
        for line in row.times:
            assert line[j] % 10 == 0
            yield (name, "ABCD"[j], segment * RATE + line[j] // 10 + 25)


def segments(rows):
    pieces = defaultdict(set)
    for row in rows:
        if row.parent:
            for name, letter, n in centres(row):
                for delta in SHIFTS:
                    for sign in (-4000, 3999):
                        pieces[name, letter].add((n + delta + sign) // RATE)
    if len(pieces) != 16 or sum(map(len, pieces.values())) != 306:
        raise ValueError("Check the set of requested chunks")
    return pieces


def path(root, name, letter, channel, second):
    key = sha256(f"{name}/{letter}/{channel}/{second}".encode()).hexdigest()
    return root / (key + ".f32")


def fetch(pieces, root):
    root.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(sorted(set(n for n, _ in pieces)), 1):
        start = datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S")
        with AudioReader("Recordings/" + name) as stream, h5py.File(stream, "r") as f:
            for letter in "ABCD":
                serials = set()
                got = 0
                for channel in CHANNELS:
                    group = f["recorders/Rec-" + letter + "/channels"]
                    if channel not in group:
                        print("Missing sensor", index, letter, channel, flush=True)
                        continue
                    ds = group[channel]
                    assert ds.attrs["sample_rate"] == RATE
                    assert ds.attrs["signal_unit"] == "Pa"
                    assert datetime.fromisoformat(ds.attrs["start_time"]) == start
                    serial = ds.attrs["hydrophone_serial_number"]
                    assert serial not in serials
                    serials.add(serial)
                    for sec in sorted(pieces[name, letter]):
                        if sec < 0 or (sec + 1) * RATE > len(ds):
                            raise ValueError("Segment outside source coverage")
                        dest = path(root, name, letter, channel, sec)
                        if dest.exists():
                            assert dest.stat().st_size == 4 * RATE
                            continue
                        signal = np.asarray(ds[sec * RATE : (sec + 1) * RATE], dtype="<f4")
                        assert signal.shape == (RATE,)
                        with dest.open("xb") as f_out:
                            f_out.write(signal.tobytes())
                        got += 1
                print("file", index, "receiver", letter, "new seconds", got, flush=True)


def digest(pieces, root):
    state = sha256()
    n = 0
    for (name, letter), seconds in sorted(pieces.items()):
        for channel in CHANNELS:
            for sec in sorted(seconds):
                dest = path(root, name, letter, channel, sec)
                if not dest.is_file():
                    raise ValueError("Missing chunk in release with all sensors present")
                raw = dest.read_bytes()
                assert len(raw) == 4 * RATE
                state.update(bytes.fromhex(dest.stem))
                state.update(raw)
                n += 1
    return n, state.hexdigest()


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (4, 5):
        raise SystemExit("slices.py PARENT NAVIGATION EXTERNAL_AUDIO [--fetch]")
    parent, data, audio = map(Path, sys.argv[1:4])
    if audio.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Select an external audio directory")
    req = segments(load(parent, data))
    if sys.argv[4:] == ["--fetch"]:
        fetch(req, audio)
    print(*digest(req, audio))
