"""Fetch verified inputs into a local cache. No uploads or overwrites."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

dest=Path(sys.argv[1])
dest.mkdir(parents=True,exist_ok=True)
release='https://github.com/lemonleks/whales2human/releases/download/whale-minutes/'
items=[
    ('BLE2018-384.parquet','25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4',release),
    ('BLE2019-705.parquet','52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8',release)]
manifest=Path(__file__).with_name('audio.sha256').read_bytes()
if hashlib.sha256(manifest).hexdigest()!='38284b236db83a50775980af5161b3d1865e6bc3a4775e64305c68085a722d35':
    raise ValueError("manifest changed")
for row in manifest.decode().splitlines():
    pin,name=row.split()
    n=name[4:7]
    base=f'https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar{n}.1-2-3-4.16/audio/'
    items.append((name,pin,base))

def validate(path,pin):
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("unexpected bytes for "+path.name)

for name,pin,base in items:
    path=dest/name
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=dest) as work:
            tmp=Path(work)/name
            subprocess.run(["curl","--proto","=https","-fsSL","--retry","2",
                            "--max-filesize","150000000",base+name,"-o",str(tmp)],check=True)
            validate(tmp,pin)
            path.hardlink_to(tmp)
    validate(path,pin)
print("verified input files",len(items))
