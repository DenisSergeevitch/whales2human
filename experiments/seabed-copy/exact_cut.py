# Lines to add to the reader, so that each piece of sound begins exactly at the second asked for and the minutes count from there:
#     python3 region.py; cat exact_cut.py >> $PACIFIC/whale.py        then keep_clicks.py, pairs.py, way.py and first_return.py as before, for the Pacific
# steps_exact.csv holds the rows of the islands from this run and those of the Gulf from steps.csv. Without these lines a piece begins up to half a second earlier, mostly a quarter.
_sound = sound


def sound(name, size, a, b):
    x, t0 = _sound(name, size, a, b); i, j = int(round((a - t0) * FS)), int(round((b - t0) * FS)); return x[max(0, i):j].copy(), t0 + max(0, i) / FS
