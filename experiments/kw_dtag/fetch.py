"""Fetch named files from the Tennessen et al. (2024) killer-whale DTag records on Zenodo.

Usage:
    python3 -I experiments/kw_dtag/fetch.py DATA_DIR RECORD_ID FILE [FILE ...]

Each file is downloaded to a unique temporary name, checked against the MD5
that Zenodo publishes for it, and only then renamed into DATA_DIR/RECORD_ID/.
A file already present with the right MD5 is reused. The SHA-256 of every
verified file is printed, so it can be compared with experiments/orca-side/inputs.sha256
(the S1850K hashes recorded by #1850 for record 13308835).
Standard library only. Source credit: SOURCES.md, entry S1850K for record 13308835
and S-KW-DTAG for the audio records 13333019 and 13328931.
"""
import hashlib
import json
import os
import sys
import urllib.request

API = "https://zenodo.org/api/records/"


def digests(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            md5.update(chunk)
            sha.update(chunk)
    return md5.hexdigest(), sha.hexdigest()


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    data_dir, record, names = argv[1], argv[2], argv[3:]
    with urllib.request.urlopen(API + record) as resp:
        meta = json.load(resp)
    files = {f["key"]: f for f in meta["files"]}
    out_dir = os.path.join(data_dir, record)
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        if name not in files:
            sys.exit(f"{name}: not in record {record}")
        want = files[name]["checksum"].split(":", 1)[1]
        final = os.path.join(out_dir, name)
        if os.path.exists(final) and digests(final)[0] == want:
            print(name, "reused", digests(final)[1])
            continue
        tmp = f"{final}.{os.getpid()}.part"
        urllib.request.urlretrieve(files[name]["links"]["self"], tmp)
        md5, sha = digests(tmp)
        if md5 != want:
            os.remove(tmp)
            sys.exit(f"{name}: MD5 {md5} != published {want}")
        os.replace(tmp, final)
        print(name, "ok", sha)


if __name__ == "__main__":
    main(sys.argv)
