"""Offline exercise with synthetic MAT annotations and range-served HDF5."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

import h5py
import numpy as np
from scipy.io import savemat


def example(p, count, conflicts):
    # Three clicks on each day. Only as1 can retain the first conflicting runs.
    t = 738000 + np.repeat(np.arange(count), 3) + np.tile([0, 0.3, 0.7], count)/86400
    labels = np.column_stack([t, np.where(np.arange(len(t)) < 3*(count-20), 1, 3)])
    labels = np.vstack([labels, [[t[3*i], 3] for i in range(conflicts)]]) if conflicts else labels
    annotation, tpws = io.BytesIO(), io.BytesIO()
    savemat(annotation, {f"ADRIA_JD_{p:02}_annot": labels})
    raw = t[::-1].astype("<f8")  # Every original column is congruent to 2 mod 3.
    with h5py.File(tpws, "w") as f:
        f.create_dataset("MTT", data=raw[None, :], chunks=True)
        f.create_dataset("padding", data=np.zeros(100000, "u1"))
    return annotation.getvalue(), tpws.getvalue(), raw.tobytes()


def exercise(script, root):
    check = runpy.run_path(str(Path(__file__).with_name("check.py")))
    helper = check["library"](script)
    case = unittest.TestCase()
    sha = check["digest"]
    annotations, tpws, hashes = {}, {}, []
    for p, n, conflicts in [(1, 25, 1), (2, 35, 2), (3, 21, 0)]:
        a, b, raw = example(p, n, conflicts)
        if p < 3:
            aid, _, fid, _, _ = helper["FILES"][p]
            helper["FILES"][p] = aid, sha(a), fid, len(b), sha(raw)
        else:
            aid, _, fid, _ = check["PERIOD3"]
        annotations[aid], tpws[fid] = a, b
        hashes.append(sha(a))
        check["MTT_COUNTS"][p] = 3*n

    def serve(request, timeout):
        if isinstance(request, str):
            return io.BytesIO(annotations[int(request.split("/")[-1])])
        blob = tpws[int(request.full_url.split("/")[-1])]
        start, end = map(int, request.get_header("Range").removeprefix("bytes=").split("-"))
        case.assertTrue(0 <= start <= end < len(blob) and end-start+1 < len(blob))
        response = io.BytesIO(blob[start:end+1])
        response.status = 206
        response.headers = {"Content-Range": f"bytes {start}-{end}/{len(blob)}"}
        return response

    main = check["main"]
    reference = root / "columns.jsonl"

    def generate(*flags):
        with redirect_stdout(io.StringIO()) as out:
            main([str(root), str(script), "manifest", *flags])
        return out.getvalue()

    config = dict(library=lambda _: helper, PERIOD3=(aid, len(a), fid, len(b)),
                  ANNOT3_MD5=hashlib.md5(a, usedforsecurity=False).hexdigest(),
                  ANNOT3_SHA256=sha(a), MTT3_SHA=sha(raw))
    with patch.dict(main.__globals__, config), patch("urllib.request.urlopen", side_effect=serve) as url:
        text = generate()
        url.side_effect = AssertionError("unexpected network read on warm cache")
        records = list(map(json.loads, text.splitlines()))
        case.assertEqual([r["annotation_sha256"] for r in records], hashes)
        case.assertEqual([r["stable_code1_groups"] for r in records], [4, 13, 1])
        for obj, count in zip(records, [25, 35, 21]):
            case.assertEqual(obj["columns_zero_based"], list(range(2, 3*count, 3)))

        flags = ["--verify-manifest", str(reference)]
        reference.write_text(text)
        case.assertEqual(generate(*flags), text)
        with patch.dict(main.__globals__, ANNOT3_SHA256="0"*64):
            with case.assertRaisesRegex(ValueError, "206694 SHA-256"):
                generate()
        reference.write_text(text.replace(hashes[-1], "0"*64))
        with case.assertRaisesRegex(ValueError, "206694 SHA-256"):
            generate(*flags)
        for record in records:
            record["columns_zero_based"][0] = 1
            reference.write_text("\n".join(json.dumps(r, sort_keys=True) for r in records))
            with case.assertRaisesRegex(ValueError, "selection manifest mismatch"):
                generate(*flags)
            record["columns_zero_based"][0] = 2

        for path, message in [("annot03.mat", "deposit checksum"),
                              *((f"raw{p:02}.f64", "Digest mismatch") for p in (1, 2, 3))]:
            original = (root/path).read_bytes()
            (root/path).write_bytes(bytes([original[0] ^ 1]) + original[1:])
            with case.assertRaisesRegex(ValueError, message):
                generate()
            (root/path).write_bytes(original)
    print("Synthetic MAT/HDF5 manifest, offline replay and tamper checks passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as cache:
        exercise(Path(sys.argv[1]), Path(cache))
