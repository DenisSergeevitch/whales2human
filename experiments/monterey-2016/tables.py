"""Tables of finds as Raven Pro writes them, from the files of scan.py, to put in the place of the authors' own

    python3 tables.py OUT FOLDER DAYS.txt

The settings are those of the authors' Table S3 for every day. The last column, the occupancy, stays empty: we have not kept it, and presence.R does not use it.
"""

import pathlib
import sys

import numpy as np

import detector as d

HEAD = "Selection\tView\tChannel\tBegin Time (s)\tEnd Time (s)\tLow Freq (Hz)\tHigh Freq (Hz)\tOccupancy\r\n"


def table(z):
    k = d.NEW
    begin = d.begin(z["NEW_start"], k)
    end = begin + z["NEW_length"].astype(int) * k["hop"] / d.RATE  # kept in one byte
    row = "{0}\t{1} 1\t1\t{2:.9f}\t{3:.9f}\t1400.000\t4000.000\t\r\n"
    return HEAD + "".join(row.format(i, view, a, b) for i, (a, b) in enumerate(zip(begin, end), 1) for view in ("Waveform", "Spectrogram"))


if __name__ == "__main__":
    out, folder = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    for day in pathlib.Path(sys.argv[3]).read_text().split():
        path = folder / day[:4] / f"MARS-{day.replace('-', '')}T000000Z-16kHz.wav.Table01.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(table(np.load(out / f"{day}.npz")), newline="")
