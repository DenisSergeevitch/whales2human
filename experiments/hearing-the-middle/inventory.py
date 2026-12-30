"""Independent input checks and the retrospective #1058 locator mask."""

import argparse
import hashlib
from pathlib import Path
from collections import defaultdict

import xlrd

HERE = Path(__file__).resolve().parent
S01 = "sperm-whale-dialogues.csv"


def pins():
    wanted = {}
    for manifest, prefix, size in [
        ("inputs.sha256", "S04/", 27),
        ("may-audio.sha256", "S04/", 27),
        ("paired-opening.sha256", "Remote/", 66),
        ("inputs.sha256", "S01/" + S01, 1),
    ]:
        n = 0
        for line in (HERE.parent / manifest).read_text().splitlines():
            sha, name = line.split()
            if name.startswith(prefix):
                key = Path(name).name
                assert key not in wanted
                wanted[key] = sha
                n += 1
        assert n == size, (manifest, n)
    return wanted


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Input mismatch {path.name}")
    return path


def sources(s01, may, remote):
    wanted = pins()
    checked(s01, wanted.pop(S01))
    result = []
    for stem in sorted(k[:-4] for k in wanted if k.endswith(".xls")):
        rem = stem.startswith("CETI")
        root = remote if rem else may
        xls, audio = stem + ".xls", stem + (".WAV" if rem else ".flac")
        result.append((checked(root / xls, wanted[xls]), checked(root / audio, wanted[audio])))
    assert len(result) == 60
    return result


def repeat_lines(remote):
    # #1058's retrospective population definition, outside the forecast.
    kept = defaultdict(list)
    drops = ["file\tline\tprevious\tprevious_line"]
    total = 0
    for name, sha in sorted(pins().items()):
        if not (name.startswith("CETI") and name.endswith(".xls")):
            continue
        p = checked(remote / name, sha)
        sheet = xlrd.open_workbook(p).sheet_by_index(0)
        for i in range(sheet.nrows):
            total += 1
            r = [x for x in sheet.row_values(i) if x != ""]
            gaps = tuple(round(v - u, 6) for u, v in zip(r, r[1:]))
            if any(g <= 0 for g in gaps):
                continue
            for key, row, ref in kept[len(gaps)]:
                if all(abs(a - b) < 0.002 for a, b in zip(ref, gaps)):
                    drops.append(f"{p.stem}\t{i + 1}\t{key}\t{row}")
                    break
            else:
                kept[len(gaps)].append((p.stem, i + 1, gaps))
    assert (total, len(drops) - 1) == (1184, 85), (total, len(drops) - 1)
    return "\n".join(drops) + "\n"


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("remote", type=Path)
    a.add_argument("output", type=Path)
    opt = a.parse_args()
    opt.output.write_text(repeat_lines(opt.remote))
