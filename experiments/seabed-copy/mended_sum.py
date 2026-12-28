# Lines to add to the reader, so that the energy of the sound is added up in 64 bits and not in 32:
#     cat mended_sum.py >> ../gulf-fast-start/whale.py                                 for the Gulf, whose levels must be read with it as well
#     python3 region.py; cat exact_cut.py mended_sum.py >> $PACIFIC/whale.py           for the Pacific
# then keep_clicks.py, pairs.py, way.py and first_return.py as before. That gives steps_mended.csv, and without exact_cut.py steps_sum.csv.
# After a very loud moment an error of rounding stays in the short sum until the piece of sound ends. The noise is then read too low or too high, and with it the level of every click. @GusevV1987 found that in a second reading of T-2975.


@njit
def _energy(y, w):
    n = len(y); e = np.empty(n, np.float32); s = 0.; f = 1. / w
    for i in range(n + w // 2):
        if i < n: s += float(y[i]) * float(y[i])
        if i >= w: s -= float(y[i - w]) * float(y[i - w])
        if i >= w // 2: e[i - w // 2] = max(s * f, 1e-20)
    return e
