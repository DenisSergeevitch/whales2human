"""Check the local track table directly against the companion receiver and simulator."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import soundfile as sf

sys.path[:0] = [str(Path(x).resolve()) for x in sys.argv[1:3]]
import scene  # noqa: E402
import bodies  # noqa: E402
import separate  # noqa: E402

files = scene.inputs(sys.argv[3])
ref = pd.read_csv(Path(__file__).with_name("arrivals.csv"))
seen = set()


def check(key, raw):
    x = separate.arrivals31(raw, True)
    groups = separate.resolve33(x)
    if len(groups) < 3:
        return
    site, f, b = key
    exp = ref[(ref.site == site) & (ref.file == f) & (ref.block == b)]
    got = np.array([[j, x[i, 0]] for j, ids in enumerate(groups) for i in ids])
    expected = exp[["track", "ms"]].values
    np.testing.assert_allclose(
        got,
        expected[np.argsort(expected[:, 0], kind="stable")],
        rtol=0,
        atol=1e-8,
        err_msg=str(key),
    )
    seen.add(key)


for run in range(4):
    total = 0
    for index, n, active, y, truth, scatter, owners in bodies.school(files, run):
        assert len(scatter) == len(owners) == len(truth) // 3 * (n - 1) * 9
        check(("control", index, n), y)
        total += active
    print(run, total, flush=True)
for f, path in files.items():
    with sf.SoundFile(path) as a:
        for b in range((len(a) + 2879999) // 2880000):
            if (f, b) in [(17, 5), (18, 0)]:
                continue
            first = b * 2880000 - 72000
            a.seek(max(first, 0))
            x = a.read(3024000 + min(first, 0), dtype="float32")[:, [2, 0, 3, 4]].T
            x = np.pad(
                x, ((0, 0), (max(0, -first), 3024000 - len(x[0]) - max(0, -first)))
            )
            check(("DM", f, b), x)
assert seen == set(zip(ref.site, ref.file, ref.block))
print(len(seen), "windows matched")
