"""In OOI's broadband hydrophone files from 27 January to 10 February 2022 the header of each packet stands among the samples. This finds them and works out the samples that were lost

python3 mend.py FILE.mseed [FILE.mseed ...] OUT     mended copies in the folder OUT, in MiniSEED. Nothing is ever overwritten, and a file without the fault is not copied
python3 mend.py try GOOD.mseed [...]                how well it does: headers are put into good files as the fault did, and mended

    import mend; sound, places = mend.mend(samples)     samples: whole numbers of one trace, as they come from the file

A packet holds 476 samples, or 216 at the end of each second. The false samples are -2,358,909 and -2,621,309, as three bytes 83 01 DC and 83 00 D8, and 0x01DC is 476, 0x00D8 is 216. For each of them one true sample is missing, the last of its
packet, which belongs just where the next header stands. So nothing has to be moved: a false sample is replaced by what its 32 neighbours and the spectrum of the trace let us expect. For these files only, it is no general remover of spikes
"""

import pathlib
import sys

import numpy as np

PACKETS = {-2358909: 476, -2621309: 216}  # value of the false sample: samples in its packet
SECOND = 135  # packets, 134 of 476 samples and one of 216, together 64,000
REACH = 16  # neighbours on each side


def headers(x):
    """Places of the headers. Each says how far it is to the next, and only a chain of them that is unbroken for more than a second counts. A sample that has one of the two values by chance stays as it is"""
    at = np.flatnonzero(np.isin(x, list(PACKETS)))
    if len(at) <= SECOND:
        return at[:0]
    after = at + np.array([PACKETS[int(v)] for v in x[at]])
    follower = np.minimum(np.searchsorted(at, after), len(at) - 1)
    linked = np.flatnonzero(at[follower] == after)
    chain = np.ones(len(at), int)
    for i in linked:
        chain[follower[i]] = chain[i] + 1
    for i in linked[::-1]:
        chain[i] = chain[follower[i]]
    return at[chain > SECOND]


def expected(x, at):
    """What stands at these places in a sound with the spectrum of x, given 16 samples on each side (least squares)"""
    n, middle = 1 << 16, x.mean()
    y = x - middle
    power = sum(np.abs(np.fft.rfft(y[k : k + n], 2 * n)) ** 2 for k in range(0, max(len(y) - n, 0) + 1, n))
    r = np.fft.irfft(power)[: 2 * REACH + 1] / (n - np.arange(2 * REACH + 1))  # as many products as there are for each distance
    if r[0] <= 0:
        return x[at]
    o = np.r_[-REACH:0, 1 : REACH + 1]
    w = np.linalg.solve(r[np.abs(o[:, None] - o)] + 1e-9 * r[0] * np.eye(len(o)), r[np.abs(o)])
    return middle + w @ y[at + o[:, None]]


def mend(x):
    """The mended samples, and where the headers stood. The same array if there are none"""
    at = headers(x)
    if not len(at):
        return x, at
    y = x.astype("f8")
    left, right = np.where(at > 0, at - 1, at + 1), np.where(at < len(y) - 1, at + 1, at - 1)
    y[at] = (y[left] + y[right]) / 2  # stays so for the first and the last 16 samples
    inner = at[(at >= REACH) & (at < len(y) - REACH)]
    for _ in range(2):  # the second time with a truer spectrum
        y[inner] = expected(y, inner)
    return (np.rint(y) if np.issubdtype(x.dtype, np.integer) else y).astype(x.dtype), at


def files(paths, out):
    import obspy

    out.mkdir(parents=True, exist_ok=True)
    for path in paths:
        if (out / path.name).exists():
            raise SystemExit(f"{out / path.name} is there already, take an empty folder")
        s, many = obspy.read(str(path)), 0
        for q in s:  # each trace by itself, a gap may lie between two
            x = q.data
            q.data, at = mend(x)
            many += len(at)
            probe = at[(at > 0) & (at + 102 < len(x))]
            if len(probe):
                y = q.data.astype("f8")
                over, one, two = (np.mean((y[probe + a] - y[probe + b]) ** 2) for a, b in ((1, -1), (101, 100), (102, 100)))
                print(
                    f"{path.name}, trace from {q.stats.starttime}: {len(at)} headers in {len(x)} samples, each says how far it is to the next. Mean square of the step from the sample before a header to the one after it {over:.0f}, of a step of one sample elsewhere {one:.0f}, of two {two:.0f}. Level {20 * np.log10(np.std(x.astype('f8')) / np.std(y)):.0f} dB lower when mended"
                )
        if many:
            s.write(str(out / path.name), format="MSEED")
        else:
            print(f"{path.name}: no unbroken chain of headers, no copy")


def levels(x, fs=64000):
    """Mean level in four bands, dB of a count"""
    from scipy import signal

    f, p = signal.welch(x.astype("f8"), fs, nperseg=1 << 15)
    return np.array([10 * np.log10(p[(f >= a) & (f < b)].sum() * f[1]) for a, b in ((100, 1000), (1000, 5000), (5000, 15000), (15000, 30000))])


def tried(paths):
    import obspy

    print("file, headers put in, all found, RMS error of the samples worked out against the RMS of the good sound (dB), levels at 0.1 to 1, 1 to 5, 5 to 15 and 15 to 30 kHz with headers and mended, dB above those of the good sound")
    for path in paths:
        x = max(obspy.read(str(path)), key=len).data
        at = (np.arange(len(x) // 64000)[:, None] * 64000 + np.arange(0, 64000, 476)).ravel()
        y = x.copy()
        y[at] = np.where(at % 64000 == 134 * 476, -2621309, -2358909)
        z, found = mend(y)
        inner = at[(at >= REACH) & (at < len(x) - REACH)]
        under = 10 * np.log10(np.mean((z[inner].astype("f8") - x[inner]) ** 2) / np.var(x.astype("f8")))
        print(f"{path.name}, {len(at)}, {np.array_equal(found, at)}, {under:.1f}, {np.round(levels(y) - levels(x), 1).tolist()}, {np.abs(np.round(levels(z) - levels(x), 3)).tolist()}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "try":
        tried([pathlib.Path(a) for a in sys.argv[2:]])
    else:
        files([pathlib.Path(a) for a in sys.argv[1:-1]], pathlib.Path(sys.argv[-1]))
