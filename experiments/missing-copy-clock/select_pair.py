"""Keep only 100a/b locally, after checking the original S429C byte stream."""
import hashlib
import sys
from pathlib import Path

digest = hashlib.sha256()
pair = bytearray()
for line in sys.stdin.buffer:
    digest.update(line)
    if b'"sw15_100a"' in line or b'"sw15_100b"' in line:
        pair.extend(line)
if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
    raise ValueError("Check clall.txt version")
print("Full input verified. Pair SHA-256:", hashlib.sha256(pair).hexdigest())
Path(sys.argv[1], "pair.txt").write_bytes(pair)
