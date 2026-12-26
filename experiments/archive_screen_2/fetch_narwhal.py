"""Fetch the three narwhal call tables of figshare 10.6084/m9.figshare.15050277.

Usage: python3 -I experiments/archive_screen_2/fetch_narwhal.py DIR

Downloads to a temporary name, checks figshare's MD5, then renames, so a
partial file never carries the final name. Reuses a file already present if
its MD5 matches. Prints SHA-256 for experiments/inputs.sha256.
"""
import hashlib
import os
import sys
import urllib.request

FILES = [("Eistla_FS.txt", 28944786, "ec951ae1ce3140efc5ad1d38187b6d7d"),
         ("Freya_FS.txt", 28944789, "c4ec1434270ac27d2fe6efa604bafaf0"),
         ("Thora_FS.txt", 28944792, "efbc4771f21e1160c6892d20497de5f9")]
UA = {"User-Agent": "whales2human-archive-screen/1.0"}


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    for name, fid, md5 in FILES:
        dest = os.path.join(d, name)
        if not (os.path.exists(dest) and digest(dest, "md5") == md5):
            tmp = dest + f".part-{os.getpid()}"
            req = urllib.request.Request(f"https://ndownloader.figshare.com/files/{fid}", headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            got = digest(tmp, "md5")
            if got != md5:
                os.remove(tmp)
                sys.exit(f"MD5 mismatch for {name}: {got} != {md5}")
            os.replace(tmp, dest)
        print(digest(dest, "sha256"), " ", name, " md5 OK")


if __name__ == "__main__":
    main()
