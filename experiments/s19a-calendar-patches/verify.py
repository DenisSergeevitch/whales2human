"""Verify patches offline against sample<PR> directories. Requires Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
FILES = ("check.py", "score.py")
# SHA-256 of the concatenated binary file digests in FILES order.
PINS = {
    4168: ("86a35a745a05a79898929547b4407cbc3856eeb7",
           "41a42c515c2504c7a3c7627b972852612eabd61170e8e6dd113942a2343a3250"),
    4169: ("3bb0ca19d13ae2d774b01a499611ca6b382bc79b",
           "12d40570306c93ce9fbeb3b06c4ecc143cb0e8fa6a62e19be860127fc0a09a2a"),
    4170: ("3dc6f9a217fe268fa4e0b62018301c3dc7e9f0af",
           "6b9618d46542986c75e537e2f9bdaa3e8371ad779568633068ea7c4b70c84304"),
    4171: ("06eaf6378f69510db47f444e72b0b5355dfe4372",
           "f17698582dc55a8e734f0812cdb7fc63f72d0572267d8066ba37867aeb91ac14"),
    4173: ("f7f038cf97b450ecb2eae6dc7fbe21c6ec466ccf",
           "23ea81c0c40d3af4a6725b09507e3582134f43999b629fa9a369855f42ed233f"),
    4195: ("485451ac984dd751af2be30545f56cbe3cd05c38",
           "bc43e1e151be864a59e344d9d4efbe15302c3b39d065cac8ea8ae8fce04635b0"),
    4197: ("7fd9fa7515f6dcd00a4cf44e6e8415c24e22f2ef",
           "d58ffc689b0c0e052e490e13ddc118db148ac6e1e1bb07545fbd7e61d41eed87"),
    4198: ("9eb1363e8cb4604a8b8fb204159a187e02a59696",
           "0712ecba5e4edeeb7c6a97aa265deabaaec191cf7ff443f77697fcc0e1086a96"),
    4199: ("83a0a670810d9696201096d23e1c58fb4be128ec",
           "6a8e34c586c9378d0e914d2203bcfc31ed3708e5ccfd4f4c9cb1508da5d595de"),
    4200: ("ac5eae75a85f99a75667fbf237bae15d893d0178",
           "4dfd9444125dcb7f3ee8a6e26711cd62bc72db377168c5d1402ed33677761d58"),
}
READ = '            dt, tag = (r.get("Date") or "").strip(), (r.get("Tag") or "").strip()\n'
INSERT = '''            # S19A uses two month formats on four days (T-2793).
            dt = dt.replace("-מרץ-", "-03-").replace("-מאי-", "-05-")
'''
COUNT = '''            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
'''


def verify(root, number, head, work):
    oid, digest = PINS[number]
    if head["number"] != number or head["headRefOid"] != oid:
        raise ValueError(f"expected head {oid}")
    branch = head["headRefName"]
    if not re.fullmatch(r"research/s19a-[a-z0-9-]+", branch):
        raise ValueError(f"unexpected branch {branch!r}")
    folder = Path("experiments") / branch.split("/")[1]
    patch = (BASE / "patches" / f"{number}.patch").read_bytes()
    paths = [folder / name for name in FILES]
    headers = [line for line in patch.decode().splitlines() if line.startswith(("--- ", "+++ "))]
    if headers != [line for p in paths for line in (f"--- a/{p}", f"+++ b/{p}")]:
        raise ValueError(f"expected only check.py and score.py under {folder}")

    originals = {}
    checksum = hashlib.sha256()
    (work / folder).mkdir(parents=True)
    for path in paths:
        source = root / f"sample{number}" / path
        if source.resolve() != source or not source.is_file():
            raise ValueError(f"missing or unsafe source {source}")
        data = source.read_bytes()
        checksum.update(hashlib.sha256(data).digest())
        originals[path] = data.decode()
        (work / path).write_bytes(data)
    if checksum.hexdigest() != digest:
        raise ValueError(f"check.py or score.py differs from supplied snapshot for {oid}")

    env = dict(PATH=os.environ["PATH"], GIT_CEILING_DIRECTORIES=str(work.parent),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    for flags in (["--check"], []):
        cmd = ["git", "apply", *flags, "-"]
        result = subprocess.run(cmd, cwd=work, env=env, input=patch, stderr=subprocess.PIPE)
        if result.returncode:
            raise ValueError(f"{' '.join(cmd)} failed: {result.stderr.decode(errors='replace').strip()}")
    for path, before in originals.items():
        after = (work / path).read_bytes().decode()
        expected = before.replace(READ + COUNT, READ + INSERT + COUNT)
        if number in (4195, 4197, 4198, 4199, 4200) and path.name == "check.py":
            old = '        if m is not None and s["mean_stat"] is not None:'
            strict = '        if (m is None) != (s["mean_stat"] is None):\n            raise ValueError(f"{spec} mean availability mismatch")\n        if m is not None:'
            if expected.count(old) != 1:
                raise ValueError(f"{path}: unexpected mean comparison")
            expected = expected.replace(old, strict)
        if after.count(READ + INSERT + COUNT) != 1 or after != expected:
            raise ValueError(f"{path}: unexpected change in patched script")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="parent of sample4168, sample4169, etc.")
    root = parser.parse_args().root.resolve()
    try:
        heads = json.loads((BASE / "heads.json").read_bytes())["data"]["repository"]
        if set(heads) != {f"p{n}" for n in PINS}:
            raise ValueError("heads.json does not match the ten pinned PRs")
        if {p.name for p in (BASE / "patches").glob("*.patch")} != {f"{n}.patch" for n in PINS}:
            raise ValueError("patches/ does not match the ten pinned PRs")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    passed = 0
    for number in PINS:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                verify(root, number, heads[f"p{number}"], Path(tmp).resolve())
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"FAIL {number}: {error}", file=sys.stderr)
        else:
            passed += 1
    print(f"{passed}/{len(PINS)} patches verified for both check.py and score.py")
    return int(passed != len(PINS))


if __name__ == "__main__":
    sys.exit(main())
