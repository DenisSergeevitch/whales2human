"""Fetches single clips out of the 870 MB archive matfiles.zip of doi:10.5281/zenodo.14998950, without loading the rest.
  python3 -I clips.py FOLDER/clips 2015_01_26_2 2015_01_29      180 files, 252 MB
"""
import io, os, sys, time, urllib.request, zipfile

URL, SIZE = "https://zenodo.org/api/records/14998950/files/matfiles.zip/content", 869987464


class Remote(io.RawIOBase):
    p = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.p
    def seek(self, o, w=0):
        self.p = (0, self.p, SIZE)[w] + o
        return self.p
    def readinto(self, b):
        n = min(len(b), SIZE - self.p)
        if n <= 0:
            return 0
        for k in range(8):
            try:
                d = urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={self.p}-{self.p + n - 1}"}), timeout=120)
                assert d.status == 206
                d = d.read()
                break
            except OSError as e:
                print(e)
                time.sleep(5 * (k + 1))
        b[:len(d)] = d
        self.p += len(d)
        return len(d)


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
z = zipfile.ZipFile(io.BufferedReader(Remote(), 1 << 20))
for i in sorted(z.infolist(), key=lambda i: i.header_offset):
    name = os.path.basename(i.filename)
    if i.filename.startswith("matfiles/") and name.startswith(tuple(sys.argv[2:])) and name.endswith(".mat"):
        if not os.path.exists(f"{out}/{name}") or os.path.getsize(f"{out}/{name}") != i.file_size:
            open(f"{out}/{name}", "wb").write(z.read(i))
