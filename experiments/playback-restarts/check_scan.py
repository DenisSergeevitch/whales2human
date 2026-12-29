"""Optional post hoc count check for #3914. No OCR labels from the response columns."""
import hashlib
import io
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import label


def page_rows(pdf, page, lo, hi, expected):
    # Render only the two pages in memory. The crop avoids the table rules.
    raw = subprocess.check_output([
        'pdftoppm', '-f', str(page), '-l', str(page), '-singlefile',
        '-scale-to', '3100', '-gray', str(pdf.resolve())])
    gray = np.asarray(Image.open(io.BytesIO(raw)))
    if gray.shape != (3100, 2301):
        raise ValueError('Check pdftoppm and scale against README.md')
    ink = gray[lo:hi, 513:848] < 128   # Dates and times
    used = np.flatnonzero(ink.sum(axis=1) > 20) + lo
    lines = np.split(used, np.flatnonzero(np.diff(used) > 1)+1)
    if len(lines) != expected:
        raise ValueError(f'Check the row bands on PDF page {page}')
    return [gray[int(row.mean())-19:int(row.mean())+20] for row in lines]


def glyphs(patch):
    # Remove small specks, split at white columns and centre each character.
    ids, _ = label(patch)
    keep = np.bincount(ids.ravel()) >= 8
    keep[0] = False
    ink = keep[ids]
    used = np.flatnonzero(ink.any(axis=0))
    for x in np.split(used, np.flatnonzero(np.diff(used) > 1)+1):
        part = ink[:, x]
        y = np.flatnonzero(part.any(axis=1))
        part = part[y[0]:y[-1]+1]
        dest = np.zeros((40, 36), dtype=bool)
        h, w = part.shape
        top, left = (40-h)//2, (36-w)//2
        dest[top:top+h, left:left+w] = part
        yield dest


def read_counts(pages, threshold):
    rows = [line < threshold for line in pages]
    # 0 and 9 from day numbers. 1 through 8 from the number played.
    patches = [rows[0][:, 519:541]]
    patches += [rows[j-1][:, 1015:1080] for j in (6,16,2,5,1,9,33,25)]
    patches += [rows[6][:, 541:559]]
    atlas = np.array([next(glyphs(patch)) for patch in patches])

    def number(patch):
        digits = []
        for part in glyphs(patch):
            loss = np.min([
                np.count_nonzero(np.roll(part, (i,j), axis=(0,1)) != atlas, axis=(1,2))
                for i in (-1,0,1) for j in (-1,0,1)
            ], axis=0)
            if (loss == loss.min()).sum() != 1:
                raise ValueError('Tied glyph. Inspect the scan.')
            digits.append(str(loss.argmin()))
        return int(''.join(digits))

    return bytes(number(row[:, x-33:x+34]) for row in rows for x in (1712,1786,1860))


def check(path):
    expected = '1265a4c10789f8af32b17b5ab1107fa1e2a9a7c086ed8199927bcf8e1bf7ff9c'
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Expected Rendell 2003 NQ83715Redacted.pdf')
    rows = page_rows(path, 103, 692, 2603, 41) + page_rows(path, 104, 684, 1845, 25)
    values = [read_counts(rows, t) for t in (96,128,160,192)]
    if len(set(values)) != 1:
        raise ValueError('Thresholds disagree. Inspect the scan.')
    print('count cells',len(values[0]),'SHA256',hashlib.sha256(values[0]).hexdigest())


if __name__ == '__main__':
    check(Path(sys.argv[1]))
