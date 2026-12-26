"""Fetch named files of an open Zenodo record and check SHA-256.

Usage: python3 -I fetch_zenodo.py OUTDIR RECORD NAME=SHA256 [NAME=SHA256 ...]
Each file is written to a unique .part name and renamed only after its
SHA-256 matches the expected value (from the Dryad file list).
"""
import hashlib, os, sys, urllib.parse, urllib.request

UA = {"User-Agent": "open-data-screen/0.1"}


def main(out, rec, pairs):
    os.makedirs(out, exist_ok=True)
    bad = 0
    for pair in pairs:
        name, want = pair.split("=")
        dst = os.path.join(out, name)
        if os.path.exists(dst) and hashlib.sha256(open(dst, "rb").read()).hexdigest() == want:
            print("ok (present)", name); continue
        url = f"https://zenodo.org/api/records/{rec}/files/{urllib.parse.quote(name)}/content"
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            b = r.read()
        got = hashlib.sha256(b).hexdigest()
        if got != want:
            print("MISMATCH", name, got); bad += 1; continue
        tmp = f"{dst}.{os.getpid()}.part"
        with open(tmp, "wb") as f:
            f.write(b)
        os.replace(tmp, dst)
        print("ok", name, len(b), got)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
