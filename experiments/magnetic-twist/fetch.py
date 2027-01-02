"""Optional S06 download after supplying S19A. Reuse the T-429 manifest and T-904 file IDs."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

repo = Path(__file__).resolve().parents[2]
directory = Path(sys.argv[1]).resolve()
if directory.is_relative_to(repo) or not (directory/"S06").resolve().is_relative_to(directory):
    raise SystemExit("Choose an external folder D with S06/ inside it.")
exp = repo/"experiments"
manifest = exp/"heard-call.sha256"
table = exp/"frame-qc"/"files.tsv"
if sha256(manifest.read_bytes()).hexdigest()!="04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3":
    raise SystemExit("changed manifest")
ids = {x[0]:x[-1].split("/")[-2] for x in
       (line.split("\t") for line in table.read_text().splitlines())}
for line in manifest.read_text().splitlines():
    checksum, name = line.split()
    if name.startswith("S19A"):
        dest = directory/"s.csv"
        if not dest.is_file():
            raise SystemExit("Place the S19A file in D as s.csv first. See README.md.")
    else:
        dest = directory/name
        file_id = ids[dest.name]
        if not re.fullmatch(r"[0-9a-f-]{36}",file_id):
            raise ValueError(file_id)
        url = f"https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/{file_id}/file_downloaded"
    if dest.exists():
        if sha256(dest.read_bytes()).hexdigest()!=checksum:
            raise ValueError(f"existing file differs: {dest.name}")
    else:
        raw = subprocess.check_output(["curl","-fsSL","--retry","2","--max-filesize","100000000",url])
        if sha256(raw).hexdigest()!=checksum:
            raise ValueError(f"download differs: {dest.name}")
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(raw)
    print("verified",dest.name)
