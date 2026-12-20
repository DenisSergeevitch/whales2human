"""Optional partial download from the public S09 archive. Use an external directory."""
import argparse
import hashlib
import io
import subprocess
from pathlib import Path
from itertools import combinations

import h5py
import numpy as np

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
BLOCK = 262144


class Archive(io.RawIOBase):
    """Provide h5py with seekable HTTP range reads and prefetch adjacent chunks."""

    def __init__(self, filename):
        self.url = URL+filename
        self.pos = self.size = 0
        self.cache = {0: self.fetch(0, BLOCK)}
        self.audio = []

    def fetch(self, pos, size):
        end = pos+size-1
        raw = subprocess.check_output([
            "curl", "-fsSL", "--retry", "3", "--max-time", "180", "--max-filesize",
            str(size), "--range", f"{pos}-{end}", "--dump-header", "-", self.url])
        headers, data = raw[:-size].lower().splitlines(), raw[-size:]
        prefix = f"content-range: bytes {pos}-{end}/".encode()
        matches = [line for line in headers if line.startswith(prefix)]
        if len(matches) != 1 or len(data) != size:
            raise OSError("Archive does not support requested byte range")
        self.size = int(matches[0][len(prefix):])
        return data

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence]+offset
        return self.pos

    def readinto(self, buf):
        start, stop = self.pos, min(self.pos+len(buf), self.size)
        if start >= stop:
            return 0
        for offset, data in self.audio:
            if offset <= start and stop <= offset+len(data):
                buf[:stop-start] = data[start-offset:stop-offset]
                self.pos = stop
                return stop-start
        while self.pos < stop:
            base = self.pos//BLOCK*BLOCK
            if base not in self.cache:
                self.cache[base] = self.fetch(base, min(BLOCK, self.size-base))
            piece = self.cache[base][self.pos-base:stop-base]
            i = self.pos-start
            buf[i:i+len(piece)] = piece
            self.pos += len(piece)
        return stop-start

    def piece(self, channel, start, length):
        chunks = []
        for j in range(start, start+length):
            info = channel.id.get_chunk_info_by_coord((j*100000,))
            p = info.byte_offset
            chunks.append((p, p+info.size))
        spans = []
        for left, right in sorted(chunks):
            if spans and left-spans[-1][1] <= 100000 and right-spans[-1][0] <= 16000000:
                spans[-1][1] = right
            else:
                spans.append([left, right])
        self.audio = [(p, self.fetch(p, q-p)) for p, q in spans]
        samples = channel[start*100000:(start+length)*100000]
        self.audio.clear()
        return samples


FILES = [
    ("2023-12-19--21-55-13--01-42-19.hdf5", 1310, 1900),
    ("2023-11-30--04-00-37--00-40-15.hdf5", 0, 180),
    ("2023-12-03--02-12-21--01-19-42.hdf5", 0, 180),
    ("2023-12-11--22-17-30--02-03-33.hdf5", 0, 180),
    ("2023-12-14--01-07-10--00-45-50.hdf5", 0, 180),
    ("2023-12-28--17-08-10--01-16-10.hdf5", 0, 180),
    ("2024-01-08--16-57-00--00-51-16.hdf5", 0, 180),
    ("2023-12-15--23-43-30--01-15-56.hdf5", 0, 180),
    ("2024-01-01--19-25-53--01-14-21.hdf5", 0, 180),
    ("2024-01-11--08-00-48--04-35-27.hdf5", 7200, 7380),
]


def download(root, idx, hashes, local):
    name, start, end = FILES[idx]
    keys = [b for b in 'BCDA' if f'{idx}{b}.npy' in hashes]
    if not keys:
        print(name, 'incomplete primary array, skipped')
        return
    archive = root/name if local else Archive(name)
    pos = {}
    with h5py.File(archive, 'r') as f:
        for b in keys:
            g = f[f'recorders/Rec-{b}']
            pos[b] = np.column_stack([g['track'][s][start:end] for s in 'xyz'])
            dest = root/f'{idx}{b}.npy'
            if dest.exists():
                continue
            ch = g['channels/Tetra-Top']
            raw = (ch[start*100000:end*100000] if local else
                   archive.piece(ch, start, end-start))
            data = np.asarray(raw, dtype='<f4')
            if hashlib.sha256(data).hexdigest() != hashes[dest.name]:
                raise ValueError(f'Check version of {name} channel {b}')
            with dest.open('xb') as stream:
                np.save(stream, data, allow_pickle=False)
            print(name, b, 'verified', flush=True)
        if idx == 8:
            for b in keys:
                dest = root/f'local-{b}.npy'
                if dest.exists():
                    continue
                group = f[f'recorders/Rec-{b}/channels']
                channels = [group['Tetra-'+key] for key in ('A', 'B', 'C', 'Top')]
                data = np.array([ch[5200000:5900000] if local else archive.piece(ch, 52, 7)
                                 for ch in channels], dtype='<f4')
                if hashlib.sha256(data).hexdigest() != hashes[dest.name]:
                    raise ValueError(dest.name)
                with dest.open('xb') as stream:
                    np.save(stream, data, allow_pickle=False)
    for i, j in combinations(keys, 2):
        distance = np.max(np.linalg.norm(pos[i]-pos[j], axis=1))
        print(idx, i+j, 'allowance ms', int(np.ceil((distance+25)/1.4)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--transfer', action='store_true')
    parser.add_argument('--local', action='store_true', help='read full HDF5 files instead')
    opts = parser.parse_args()
    opts.folder.mkdir(exist_ok=True, parents=True)
    file = Path(__file__).with_name('close-lead.sha256')
    hashes = {k: v for v, k in (s.split() for s in file.read_text().splitlines())}
    for idx in (range(1, len(FILES)) if opts.transfer else [0]):
        download(opts.folder, idx, hashes, opts.local)
