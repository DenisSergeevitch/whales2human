"""Fetch only checksummed public derived tables; retain cache outside checkout."""
import hashlib, json, sys
from pathlib import Path
from urllib.request import urlopen

def main(cache,manifest):
    m=json.loads(Path(manifest).read_text());cache=Path(cache)
    for pin in m['files']:
        rel=pin['path'].split('whale-minutes/')[1]
        p=cache/rel;p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():b=p.read_bytes()
        else:
            url=f"https://raw.githubusercontent.com/{m['repository']}/{m['ref']}/{pin['path']}"
            with urlopen(url,timeout=60) as response:b=response.read()
        if hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()!=pin['sha']:raise ValueError(f'input mismatch: {rel}')
        if not p.exists():p.write_bytes(b)
    print(f"{len(m['files'])} Git blob checks passed.")
if __name__=='__main__':main(*sys.argv[1:3])
