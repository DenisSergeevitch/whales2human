"""Optional preparation. Hash every object. Do not change the repository or replace files."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import HERE, check, inventory, upstream


def obtain(folder, name, url, digest, fetch, mask=False):
    dest = folder / name
    if dest.is_symlink():
        raise ValueError(name)
    if not dest.is_file() and fetch:
        with tempfile.TemporaryFile() as sink:
            subprocess.run(["curl", "--disable", "-fsSL", "--proto", "=https",
                            "--proto-redir", "=https", "--max-filesize", "100000000",
                            "--max-time", "300", "--retry", "2", url],
                           stdout=sink, check=True)
            sink.seek(0)
            content = sink.read()
        if mask:
            header, *rows = content.splitlines()
            if len(rows) != 802 or not header.startswith(b"recorder,recording,"):
                raise ValueError("Changed T-3198 file")
            keys = sorted({b",".join(r.split(b",",2)[:2]) for r in rows})
            if len(keys) != 335:
                raise ValueError("Changed reuse set")
            content = b"recorder,recording\n"+b"\n".join(keys)+b"\n"
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("Digest mismatch "+name)
        with dest.open("xb") as out:
            out.write(content)
    check(dest, digest)
    print(name, digest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo", type=Path)
    p.add_argument("heading", type=Path)
    p.add_argument("audio", type=Path)
    p.add_argument("--fetch", action="store_true")
    a = p.parse_args()
    for path in (a.heading, a.audio):
        if path.resolve().is_relative_to(a.repo.resolve()) or path.resolve().is_relative_to(HERE.parents[1]):
            raise ValueError("Please use a directory outside the source trees")
        if a.fetch:
            path.mkdir(exist_ok=True, parents=True)
    names = inventory(a.repo)
    sys.path.insert(0, str(upstream(a.repo)))
    from raw import PINS, RECS, ROOT

    for name, h in names.items():
        m = re.fullmatch(r"AMAR(384|705)\.20191[01]\d{2}T\d{6}Z\.flac", name)
        if not m:
            raise ValueError(name)
        url = f"{ROOT}/adeon_ble_amar{m[1]}.1-2-3-4.16/audio/{name}"
        obtain(a.audio, name, url, h, a.fetch)
    for site in (384,705):
        name = RECS[site]+".parquet"
        prefix = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
        obtain(a.heading, name, prefix+name, PINS[site], a.fetch)
    url = ("https://raw.githubusercontent.com/sergey-nechaev/whales2human/"
           "a7ecc1e81d772ec81523d00e0d119ab014491470/experiments/coda-answer/rows.csv")
    obtain(a.heading, "protected.csv", url,
           "9f2bcd1cda5ecc5fb98e94f3ae2ab385b417268ff4cdf096a2ad5e0e2e80bb92",
           a.fetch, mask=True)


if __name__ == "__main__":
    main()
