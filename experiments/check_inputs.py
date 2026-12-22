"""Verify original launch files against inputs.sha256 without parsing or downloading them."""
import argparse
import hashlib
import re
import sys
from functools import cache
from pathlib import Path


@cache
def manifest(filename="inputs.sha256"):
    entries = {}
    path = Path(__file__).resolve().with_name(filename)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ValueError(f"Cannot read {filename} ({exc.strerror})") from exc
    for number, line in enumerate(lines, 1):
        match = re.fullmatch(r"([0-9a-f]{64})  ([\w-][\w.-]*(?:/[\w-][\w.-]*)*)", line)
        if not match:
            raise ValueError(f"Invalid {filename} line {number}")
        digest, key = match.groups()
        if key in entries:
            raise ValueError(f"Duplicate entry for {key} in {filename}")
        entries[key] = digest
    if not entries:
        raise ValueError(f"Empty {filename}")
    return entries


def verify(key, path):
    """Use the release name even when the caller supplied a renamed CSV."""
    expected = manifest().get(key)
    if expected is None:
        raise ValueError(f"{key} is missing from inputs.sha256")
    try:
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
    except OSError as exc:
        raise ValueError(f"Cannot read {key} ({exc.strerror})") from exc
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {key}. Expected {expected}, got {actual}")


def launch_keys():
    """Keep launch membership fixed as later analyses add checksums."""
    entries = manifest()
    path = Path(__file__).resolve().with_name("launch-files.txt")
    try:
        keys = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ValueError(f"Cannot read {path.name} ({exc.strerror})") from exc
    if not keys:
        raise ValueError(f"Empty {path.name}")
    seen = set()
    for key in keys:
        if key in seen:
            raise ValueError(f"Duplicate entry for {key} in {path.name}")
        if key not in entries:
            raise ValueError(f"{key} from {path.name} is missing from inputs.sha256")
        seen.add(key)
    return keys


def study_manifest(supplement=None):
    """Select the fixed launch files and, optionally, one study's extra paths."""
    shared = manifest()
    selected = {key: shared[key] for key in launch_keys()}
    if supplement:
        for key, digest in manifest(supplement).items():
            if key in selected:
                raise ValueError(f"Duplicate launch entry for {key} in {supplement}")
            # Later studies may also need this path in the shared inventory.
            if key in shared and shared[key] != digest:
                raise ValueError(f"Conflicting hashes for {key} in {supplement} and inputs.sha256")
            selected[key] = digest
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing the S01, S02, ... folders")
    parser.add_argument("sources", nargs="*", help="source IDs or paths in launch-files.txt (default all launch files)")
    args = parser.parse_args()
    try:
        keys = launch_keys()
    except ValueError as exc:
        parser.error(str(exc))
    selected = set(args.sources)
    unknown = selected.difference(keys).difference(k.split("/")[0] for k in keys)
    if unknown:
        parser.error("Unknown input selection " + ", ".join(sorted(unknown)))
    passed = failed = 0
    for key in keys:
        if selected and key not in selected and key.split("/")[0] not in selected:
            continue
        try:
            verify(key, args.root / key)
            passed += 1
        except ValueError as exc:
            print(exc, file=sys.stderr)
            failed += 1
    print(f"{passed}/{passed + failed} launch inputs match inputs.sha256 (unlisted files ignored)")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
