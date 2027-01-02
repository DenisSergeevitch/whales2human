#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c input.sha256 group.sha256
for step in score:results finer:finer pairs:pairs check:check
do
    python3 -I -B -c '
from pathlib import Path
import subprocess, sys
run, saved = sys.argv[1].split(":")
data = subprocess.check_output([sys.executable, "-I", "-B", run + ".py"])
if data != Path(saved + ".txt").read_bytes():
    sys.exit(run + " differs from the saved transcript")
print(run, "OK")
' "$step"
done
